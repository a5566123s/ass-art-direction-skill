"""Conservative ASS v4+ vector rewriting. Every result still needs whole-track verification."""
import re
from _ass_render import EMPTY

DRAW = re.compile(r"(\{[^{}]*\})(m[-+0-9 .mlb]+)")
CLIP = re.compile(r"\\i?clip\((?:\d+,)?m[-+0-9 .mlb]+\)")
POS0 = re.compile(r"\\pos\(0(?:\.0+)?,0(?:\.0+)?\)")
TIME = re.compile(r"\\(?:t\(|move\(|fad|[kK]|r|pbo)")
EVENTS = "layer,start,end,style,name,marginl,marginr,marginv,effect,text"
STYLES = ("name,fontname,fontsize,primarycolour,secondarycolour,outlinecolour,"
          "backcolour,bold,italic,underline,strikeout,scalex,scaley,spacing,angle,"
          "borderstyle,outline,shadow,alignment,marginl,marginr,marginv,encoding")


def fields(line):
    return line.split(",", 9)


def vector(line):
    if line.startswith("Dialogue:"):
        f = fields(line)
        if len(f) == 10 and not f[8].lower().startswith(("banner", "scroll")):
            m = DRAW.fullmatch(f[-1])
            if m and re.search(r"\\p[1-9]\d*(?=\\|\})", m[1]):
                return m.groups()
    return None


def squash(path):
    return re.sub(r" *([mlb]) *", r"\1", path.strip()).replace(" -", "-")


def short(line):
    found = vector(line)
    if not found:
        return line
    tags, g = found
    tags = CLIP.sub(lambda m: squash(m[0]), tags)
    tags = re.sub(r"\\t\((\d+,\d+,)1,", r"\\t(\1", tags)
    tags = tags.replace(r"\1c&H", r"\c&H")
    tags = re.sub(r"(?<=[,(])(-?\d+\.\d+)(?=[,)])",
                  lambda m: m[0].rstrip("0").rstrip("."), tags)
    return line.split("{", 1)[0] + tags + squash(g)


def format_time(cs):
    return f"{cs//360000}:{cs//6000%60:02}:{cs//100%60:02}.{cs%100:02}"


def alternatives(line):
    """Only static, explicitly placed drawings. Never infer movement from a title or actor."""
    found = vector(line)
    if not found:
        return []
    tag, g = found
    if TIME.search(tag) or r"\pos(" not in tag:
        return []
    clip = CLIP.search(tag)
    if clip:
        return [line.replace(clip[0], "", 1)]
    # A local origin is safe to try only on untransformed, integer paths.
    if not POS0.search(tag) or re.search(r"\\(?:org|fsc|fr|fa|i?clip)", tag) or "." in g:
        return []
    nums = list(map(int, re.findall(r"-?\d+", g)))
    power = int(re.search(r"\\p(\d+)", tag)[1])
    if not 1 <= power <= 8 or not nums or len(nums) % 2 or len(g) < 120:
        return []
    unit = 2 ** (power-1)
    # Nearby origins often move a dense coordinate cluster below a digit boundary.
    def offsets(values):
        mid = (max(values)+min(values))/(2*unit)
        def cost(origin):
            return sum(len(str(abs(v-origin*unit))) for v in values)
        grid = [round(mid/3)*3 + delta for delta in range(-24, 25, 3)]
        return sorted(grid, key=lambda v: (cost(v), abs(v-mid)))

    xs, ys = offsets(nums[::2]), offsets(nums[1::2])
    options = []
    for x, y in [(xs[0], ys[0]), (xs[1], ys[0]), (xs[0], ys[1]), (xs[2], ys[2])]:
        pos = POS0.sub(lambda _: fr"\pos({x},{y})", tag)
        it = iter(str(v - unit * (x, y)[j % 2]) for j, v in enumerate(nums))
        new = re.sub(r"-?\d+", lambda _: next(it), g)
        trial = line.split("{", 1)[0] + pos + new
        if len(short(trial)) < len(short(line)) and trial not in options:
            options.append(trial)
    return sorted(options, key=lambda t: len(short(t)))


def isolate(lines, header, renderer, sizes, storage):
    """Give each static variant its own time slot in a temporary in-memory track."""
    choices = {}
    samples = []
    for n, line in enumerate(lines):
        options = alternatives(line)
        if not options:
            continue
        choices[n] = (len(samples), options)
        for text in [line] + options:
            f = fields(text)
            idx = len(samples)
            f[1:3] = [format_time(idx), format_time(idx+1)]
            samples.append(",".join(f))
    if not samples:
        return lines
    tmp = ("\n".join(header + samples) + "\n").encode("utf-8-sig")
    equal = [True] * len(samples)
    blank = set(choices)
    for size in sizes:
        _, sig = renderer.run(tmp, size, storage, range(5, 10*len(samples), 10), True)
        for n, (idx, options) in choices.items():
            if sig[idx] != EMPTY:
                blank.discard(n)
            for k in range(idx+1, idx+1+len(options)):
                equal[k] &= sig[idx] == sig[k]
    result = lines.copy()
    for n, (idx, options) in choices.items():
        if n in blank and CLIP.search(lines[n]):
            result[n] = None
        else:
            for k, opt in enumerate(options, idx+1):
                if equal[k]:
                    result[n] = opt
                    break
    return [line for line in result if line is not None]


def merge(lines):
    out = []
    for line in lines:
        found = vector(line)
        if found and r"\pos(" in found[0] and not TIME.search(found[0]) and out:
            f, prev = fields(line), fields(out[-1])
            if (prev[0] == f[0] and prev[2] == f[1] and prev[3:] == f[3:]):
                prev[2] = f[2]
                out[-1] = ",".join(prev)
                continue
        out.append(line)
    return out


def share_styles(lines, header):
    """Factor recurring base colors and borders. Preserve actor, layer and effect."""
    styles = {}
    for text in header:
        if text.startswith("Style:"):
            values = text[6:].strip().split(",")
            if len(values) == 23:
                styles[values[0]] = values
    pattern = re.compile(r"\\c&H([a-fA-F0-9]{6})&\\3c&H([a-fA-F0-9]{6})&"
                         r"\\4c&H([a-fA-F0-9]{6})&\\bord(\d+(?:\.\d+)?)")
    groups = {}
    used = {k.casefold() for k in styles}
    for n, line in enumerate(lines):
        v = vector(line)
        if not v or r"\r" in v[0]:
            continue
        f = fields(line)
        st = styles.get(f[3])
        m = pattern.search(v[0].split(r"\t(")[0])
        if not st or not m or not all(re.fullmatch("&H00[0-9a-fA-F]{6}", st[k])
                                      for k in (3, 5, 6)):
            continue
        groups.setdefault((f[3], m.groups()), []).append((n, m[0]))
    defs = []
    result = lines.copy()
    serial = 0
    for (base, (c, b, s, w)), items in groups.items():
        if len(items) < 5:
            continue
        while True:
            serial += 1
            name = f"V{serial}"
            if name.casefold() not in used:
                break
        used.add(name.casefold())
        values = styles[base].copy()
        values[0], values[3], values[5], values[6], values[16] = (
            name, "&H00"+c, "&H00"+b, "&H00"+s, w)
        defs.append("Style: " + ",".join(values))
        for n, remove in items:
            f = fields(result[n])
            f[3] = name
            f[-1] = f[-1].replace(remove, "", 1)
            result[n] = ",".join(f)
    return result, defs


def candidates(data, renderer, sizes, storage, deep):
    text = data.decode("utf-8-sig")
    newline = "\r\n" if "\r\n" in text else "\n"
    lines = text.replace("\r\n", "\n").split("\n")
    idx = lines.index("[Events]")
    fmt = next(i for i in range(idx+1, len(lines)) if lines[i].startswith("Format:"))
    if lines[fmt][7:].lower().replace(" ", "") != EVENTS:
        raise ValueError("压缩只支持标准 ASS v4+ 事件字段顺序")
    stop = next((n for n in range(fmt+1, len(lines)) if lines[n].startswith("[")), len(lines))
    events = lines[fmt+1:stop]
    header = lines[:fmt+1]
    def encode(body, defs=()):
        prefix = header.copy()
        if defs:
            section = prefix.index("[V4+ Styles]")
            end = next(i for i in range(section+1, len(prefix)) if prefix[i].startswith("["))
            prefix[end:end] = defs
        return newline.join(prefix+body+lines[stop:]).encode(
            "utf-8-sig" if data.startswith(b"\xef\xbb\xbf") else "utf-8")

    if deep:
        reduced = [short(v) for v in merge(isolate(events, header, renderer, sizes, storage))]
        if "[V4+ Styles]" in header and any(
                l.lower().replace(" ", "") == "format:"+STYLES for l in header):
            body, defs = share_styles(reduced, header)
            yield "structural+styles", encode(body, defs)
        yield "structural", encode(reduced)
    yield "syntax", encode([short(v) for v in events])
