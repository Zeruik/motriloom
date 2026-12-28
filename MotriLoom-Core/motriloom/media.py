"""Local image and video decoder. No URL, playlist, device, or model download."""
from __future__ import annotations
from contextlib import contextmanager
from pathlib import Path
import warnings
from .common import Problem, check, local_file

IMAGES = {".png", ".jpg", ".jpeg", ".bmp", ".webp"}
CONTAINERS = {".mp4":"mov", ".mov":"mov", ".avi":"avi", ".mkv":"matroska", ".webm":"matroska"}
MEDIA = IMAGES | set(CONTAINERS)
MAX_PIXELS, MAX_INDEX = 16_000_000, 18_000
RGB = ("frame_red", "frame_green", "frame_blue", "frame_contrast", "frame_edge")


def safe_size(size):
    w,h = size
    check(0 < w <= 8000 and 0 < h <= 8000 and w*h <= MAX_PIXELS,
          "图像尺寸超过限制，请先缩小画面。", "Resize images to 16 MP or less.")


def _refuse(*_, **__):
    raise OSError("External media resources disabled")


@contextmanager
def video(path):
    import av
    with path.open("rb") as src, av.open(src, format=CONTAINERS[path.suffix.lower()],
                                        mode="r", io_open=_refuse, options={
                                            "protocol_whitelist":"pipe",
                                            "enable_drefs":"0", "use_absolute_path":"0",
                                            "probesize":"3000000", "analyzeduration":"3000000"
                                        }) as container:
        check(len(container.streams.video)>0, "未发现视频轨。", "No video track found.")
        stream = container.streams.video[0]
        stream.thread_count = 1
        safe_size((stream.width,stream.height))
        yield container,stream


def frames(path: Path, indices):
    from PIL import Image
    ids = set(indices)
    check(ids and min(ids)>=0 and max(ids)<MAX_INDEX, "帧号超出范围。", "Frame index out of bounds.")
    try:
        if path.suffix.lower() in IMAGES:
            check(ids == {0}, "静态图像的帧号应为 0。", "Use index zero for a still image.")
            with warnings.catch_warnings(), Image.open(path,formats=["PNG","JPEG","BMP","WEBP"]) as image:
                warnings.simplefilter("error", Image.DecompressionBombWarning)
                safe_size(image.size)
                yield 0, image.convert("RGB"), None
            return
        with video(path) as (container, stream):
            for idx, frame in enumerate(container.decode(stream)):
                if idx in ids:
                    safe_size((frame.width,frame.height))
                    yield idx,frame.to_image().convert("RGB"),frame.time
                    ids.remove(idx)
                if not ids or idx >= MAX_INDEX-1:
                    break
        check(not ids, "请核对帧号，视频中没有指定的帧。", "Check the frame index against the source video.")
    except Problem:
        raise
    except Exception as exc:
        raise Problem(f"无法解码 {path.name}，请检查画面格式。",
                      f"Could not decode {path.name}. Check the media format.") from exc


def preview(path, index=0):
    it = frames(path,[index])
    try:
        frame, img, sec = next(it)
        img.thumbnail((720,420))
        return img, sec
    finally:
        it.close()


def frame_summary(image):
    import numpy as np
    from PIL import Image
    data = np.asarray(image.resize((24,16),Image.Resampling.BILINEAR), dtype=np.float32)/255.
    vals = [*data.mean(axis=(0,1)), data.std(), abs(np.diff(data,axis=1)).mean()]
    return {k:round(float(v),7) for k,v in zip(RGB,vals)}


def extract_index(folder: Path, allowed, rows, file_field, index_field):
    """An explicit index is mandatory. File order is never a surrogate timestamp."""
    grouped = {}
    for n,row in enumerate(rows):
        name = row.get(file_field)
        check(name in allowed and Path(name).suffix.lower() in MEDIA,
              f"第 {n+1} 条媒体索引未指向已导入的媒体文件。",
              f"Media row {n+1} must refer to an imported media file.")
        value = str(row.get(index_field,0)) if index_field else "0"
        check(value.isdecimal() and len(value)<=5, "请使用从 0 开始的整数帧号。", "Use zero-based integer frame indices.")
        grouped.setdefault(name, {}).setdefault(int(value),[]).append(n)
    check(sum(len(v) for v in grouped.values()) <= 4096, "本次最多提取 4096 帧。", "Use at most 4096 selected frames.")
    check(sum(max(v)+1 for v in grouped.values()) <= MAX_INDEX,
          "视频解码预算不足，请分段导入。", "Split the recordings to fit the decoding budget.")
    result = [dict(r) for r in rows]
    for name,requested in grouped.items():
        for i, img, _ in frames(local_file(folder,name),requested.keys()):
            summary = frame_summary(img)
            for n in requested[i]:
                result[n].update(summary)
    return result
