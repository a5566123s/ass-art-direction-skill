"""Inspect, profile, compact and compare ASS tracks using local libass."""
import argparse
from collections import Counter
from fractions import Fraction
import json
import math
from pathlib import Path
import statistics as stats
import subprocess
import sys
from _ass_compact import candidates, fields
from _ass_render import Renderer, EMPTY


def size(s):
    w, h = map(int, s.lower().split("x"))
    if min(w, h) <= 0:
        raise ValueError("尺寸必须为正数")
    return w, h


def read(path):
    b = path.read_bytes()
    s = b.decode("utf-8-sig")
    if "\0" in s or "[Events]" not in s or not any(
            l.startswith("Dialogue:") for l in s.splitlines()):
        raise ValueError(f"{path} 缺少 ASS 事件或编码不受支持")
    return b


def timeline(a):
    if a.video:
        if a.fps or a.duration or a.storage:
            raise ValueError("片源模式自动读取时间戳及原始尺寸")
        probe = subprocess.run([
            "ffprobe", "-v", "error",
            "-select_streams", "v:0", "-show_frames", "-show_entries",
            "stream=width,height:frame=best_effort_timestamp_time", "-of", "json",
            str(a.video.resolve(strict=True))], capture_output=True)
        if probe.returncode or probe.stderr.strip():
            raise ValueError("ffprobe: " + probe.stderr.decode(errors="replace")[:500])
        info = json.loads(probe.stdout)
        stream = info["streams"][0]
        base = stream["width"], stream["height"]
        sec = [Fraction(f["best_effort_timestamp_time"]) for f in info["frames"]]
        if not sec or sec != sorted(sec):
            raise ValueError("缺少按显示顺序排列的帧时间戳")
        pts = [round(1000*(t-sec[0])) for t in sec]
    else:
        if not a.fps or not a.duration or min(a.fps, a.duration) <= 0 or not a.storage:
            raise ValueError("请提供 --video，或同时指定 --fps、--duration 和 --storage")
        base = a.storage
        pts = [round(1000*i/a.fps) for i in range(math.ceil(a.fps*a.duration))]
    return base, a.size or [base], pts


def describe(data):
    counts, lengths = Counter(), Counter()
    for line in data.decode("utf-8-sig").splitlines(keepends=True):
        if line.startswith("Dialogue:"):
            f = fields(line)
            key = (f[8] or "-") + " / " + f[3] + " / " + f[4]
            counts[key] += 1
            lengths[key] += len(line.encode())
    return dict(bytes=len(data), events=sum(counts.values()),
                groups=[dict(group=k, bytes=v, events=counts[k]) for k, v in lengths.most_common()])


def verify(renderer, base, sizes, pts, original, other, cache):
    result = []
    for wh in sizes:
        if wh not in cache:
            cache[wh] = renderer.run(original, wh, base, pts, True)[1]
        ref = cache[wh]
        if all(x == EMPTY for x in ref):
            raise ValueError("基线所有采样帧均为空，请核对时间轴、尺寸和字体")
        test = renderer.run(other, wh, base, pts, True)[1]
        bad = [i for i, (x, y) in enumerate(zip(ref, test)) if x != y]
        result.append(dict(size=wh, different_frames=len(bad),
                           first_differences=[dict(frame=i, ms=pts[i]) for i in bad[:20]]))
    return result


def benchmark(renderer, base, sizes, pts, tracks, rounds):
    if rounds < 1:
        raise ValueError("--rounds 必须为正数")
    result = []
    for wh in sizes:
        samples = [[] for _ in tracks]
        windows = [[] for _ in tracks]
        renderer.run(tracks[0], wh, base, pts[:min(120, len(pts))])
        for n in range(rounds):
            order = list(range(len(tracks)))
            for i in (order if n % 2 == 0 else order[::-1]):
                load, ms = renderer.run(tracks[i], wh, base, pts)
                ordered = sorted(ms)
                windows[i].append(ms)
                samples[i].append(dict(load_ms=load, first_ms=ms[0], mean_ms=stats.mean(ms),
                                       p95_ms=ordered[math.ceil(.95*len(ms))-1],
                                       p99_ms=ordered[math.ceil(.99*len(ms))-1],
                                       max_ms=max(ms), peak_at_ms=pts[ms.index(max(ms))]))
        for i, rows in enumerate(samples):
            med = {k: round(stats.median(row[k] for row in rows), 6)
                   for k in rows[0] if k != "peak_at_ms"}
            groups = {}
            for stamp, values in zip(pts, zip(*windows[i])):
                groups.setdefault(stamp // 1000, []).append(stats.median(values))
            hot = sorted(groups, key=lambda t: stats.mean(groups[t]), reverse=True)[:5]
            result.append(dict(track=i, size=wh, median=med, runs=rows,
                               hotspots=[dict(second=t, mean_ms=stats.mean(groups[t]),
                                              frames=len(groups[t])) for t in hot]))
    return result


def cli():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name, desc in [("stats", "统计文件及各组字节数"), ("bench", "测单版或交替测两版"),
                       ("verify", "按显示帧比较可见图层"), ("compact", "验证后另存精简副本")]:
        p = sub.add_parser(name, help=desc)
        p.add_argument("input", type=Path)
        p.add_argument("--report", type=Path, help="另存 JSON 报告，不覆盖已有文件")
        if name == "stats":
            continue
        if name == "verify":
            p.add_argument("other", type=Path)
        if name == "bench":
            p.add_argument("other", type=Path, nargs="?")
            p.add_argument("--rounds", type=int, default=4)
        if name == "compact":
            p.add_argument("-o", "--output", required=True, type=Path)
            p.add_argument("--deep", action="store_true", help="试验静态裁切、局部坐标和公共样式")
        p.add_argument("--video", type=Path, help="本地视频，第一帧视为 0 ms")
        p.add_argument("--fps", type=Fraction)
        p.add_argument("--duration", type=Fraction, help="秒")
        p.add_argument("--storage", type=size, help="无视频时的原片尺寸，如 1920x1080")
        p.add_argument("--size", type=size, action="append", help="可重复，默认原片尺寸")
        p.add_argument("--libass", help="本机 libass 共享库路径")
        p.add_argument("--fonts", type=Path, help="额外字体目录")
    return parser.parse_args()


def main():
    a = cli()
    outputs = [p for p in [a.report, getattr(a, "output", None)] if p]
    if len({p.resolve() for p in outputs}) != len(outputs):
        raise ValueError("报告与输出不能同名")
    for p in outputs:
        if p.exists() or not p.parent.is_dir():
            raise ValueError(f"输出已存在或目录不存在：{p}")
    data = read(a.input)
    report = dict(command=a.command, input=str(a.input), bytes=len(data))
    code = 0
    if a.command == "stats":
        report.update(describe(data))
    else:
        r = Renderer(a.libass, a.fonts)
        base, sizes, pts = timeline(a)
        report.update(libass=r.version, storage=base, frames=len(pts), last_ms=pts[-1])
        if getattr(a, "other", None):
            other = read(a.other)
            report.update(other=str(a.other), other_bytes=len(other))
        if a.command == "bench":
            tracks = [data, other] if a.other else [data]
            report["bench"] = benchmark(r, base, sizes, pts, tracks, a.rounds)
        if a.command == "verify":
            report["checks"] = verify(r, base, sizes, pts, data, other, {})
            code = int(any(c["different_frames"] for c in report["checks"]))
        if a.command == "compact":
            cache = {}
            report["attempts"] = []
            for mode, candidate in candidates(data, r, sizes, base, a.deep):
                if len(candidate) >= len(data):
                    continue
                results = verify(r, base, sizes, pts, data, candidate, cache)
                report["attempts"].append(dict(mode=mode, bytes=len(candidate), checks=results))
                if not any(c["different_frames"] for c in results):
                    with a.output.open("xb") as f:
                        f.write(candidate)
                    report.update(output=str(a.output), output_bytes=len(candidate),
                                  events=describe(candidate)["events"])
                    break
            else:
                report["status"] = "没有更小且验证通过的候选版，未写字幕"
                code = 1
    text = json.dumps(report, ensure_ascii=False, indent=2)
    if a.report:
        with a.report.open("x", encoding="utf8") as f:
            f.write(text + "\n")
    print(text)
    return code


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        sys.exit(main())
    except (OSError, ValueError, IndexError, KeyError, StopIteration, RuntimeError,
            subprocess.CalledProcessError, AttributeError) as e:
        print("ASS tool:", str(e) or type(e).__name__, file=sys.stderr)
        sys.exit(2)
