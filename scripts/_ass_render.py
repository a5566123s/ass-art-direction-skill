"""Small libass binding. Keep timing separate from reading renderer-owned bitmaps."""
import ctypes as C
import ctypes.util
import hashlib
import os
from pathlib import Path
import struct
import sys
from time import perf_counter_ns

P, I, S = C.c_void_p, C.c_int, C.c_char_p


class Image(C.Structure):
    pass


Image._fields_ = [
    ("w", I), ("h", I), ("stride", I), ("bitmap", P),
    ("color", C.c_uint32), ("x", I), ("y", I),
    ("next", C.POINTER(Image)), ("kind", I),
]


def fingerprint(ptr):
    """Compare visible layers in drawing order, excluding stride padding."""
    digest = hashlib.sha256()
    while ptr:
        im = ptr.contents
        if im.w and im.h and im.color & 255 != 255:
            # libass may omit the padding on the very last row.
            buf = C.string_at(im.bitmap, (im.h - 1) * im.stride + im.w)
            if im.stride != im.w:
                buf = b"".join(buf[y:y+im.w] for y in range(0, len(buf), im.stride))
            if buf.count(0) != len(buf):
                digest.update(struct.pack("<iiiiI", im.x, im.y, im.w, im.h, im.color))
                digest.update(buf)
        ptr = im.next
    return digest.digest()


EMPTY = fingerprint(None)


class Renderer:
    def __init__(self, library=None, fonts=None):
        explicit = library or os.environ.get("LIBASS_PATH")
        local = Path(__file__).resolve().parent.parent / "runtime" / "libass-9.dll"
        if explicit:
            name = str(Path(explicit).expanduser().resolve(strict=True))
        elif sys.platform == "win32" and local.is_file():
            name = str(local)
        else:
            name = ctypes.util.find_library("ass") if sys.platform != "win32" else None
        if not name:
            raise ValueError("找不到 libass 共享库，请用 --libass 指定可信的 DLL、so 或 dylib")
        self.dll = C.CDLL(name)
        self.fonts = str(Path(fonts).resolve()).encode() if fonts else None
        if fonts and not Path(fonts).is_dir():
            raise ValueError("字体目录无效")

        def bind(key, ret, *args):
            func = getattr(self.dll, "ass_" + key)
            func.restype = ret
            func.argtypes = args
            return func

        self.version = hex(bind("library_version", I)())
        self.init = bind("library_init", P)
        self.done = bind("library_done", None, P)
        self.new = bind("renderer_init", P, P)
        self.release = bind("renderer_done", None, P)
        self.free = bind("free_track", None, P)
        self.extract = bind("set_extract_fonts", None, P, I)
        self.fontdir = bind("set_fonts_dir", None, P, S)
        self.select = bind("set_fonts", None, P, S, S, I, S, I)
        self.frame = bind("set_frame_size", None, P, I, I)
        self.storage = bind("set_storage_size", None, P, I, I)
        self.read = bind("read_memory", P, P, S, C.c_size_t, S)
        self.render = bind("render_frame", C.POINTER(Image), P, P, C.c_longlong, P)

    def run(self, data, size, storage, times, check=False):
        """Fresh caches per run. Time ass_read_memory and ass_render_frame only."""
        lib = self.init()
        if not lib:
            raise RuntimeError("ass_library_init failed")
        renderer = track = None
        try:
            self.extract(lib, 1)
            if self.fonts:
                self.fontdir(lib, self.fonts)
            renderer = self.new(lib)
            if not renderer:
                raise RuntimeError("ass_renderer_init failed")
            self.frame(renderer, *size)
            self.storage(renderer, *storage)
            self.select(renderer, None, b"Arial", 1, None, 1)
            buf = C.create_string_buffer(data)
            t = perf_counter_ns()
            track = self.read(lib, buf, len(data), None)
            load = (perf_counter_ns() - t) / 1e6
            if not track:
                raise ValueError("libass 无法解析字幕")
            samples = []
            visible = False
            for ms in times:
                t = perf_counter_ns()
                ptr = self.render(renderer, track, ms, None)
                elapsed = (perf_counter_ns() - t) / 1e6
                visible |= bool(ptr)
                samples.append(fingerprint(ptr) if check else elapsed)
            if not visible and not check:
                raise ValueError("测试区间没有字幕，请检查时间轴和片源")
            return load, samples
        finally:
            if track:
                self.free(track)
            if renderer:
                self.release(renderer)
            self.done(lib)
