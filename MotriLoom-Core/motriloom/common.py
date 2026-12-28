"""Small, bounded file primitives shared by the UI and the isolated worker."""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import sys
import tempfile
from pathlib import Path
from typing import Any
from uuid import uuid4


class Problem(ValueError):
    """Recoverable data entry error, bilingual even in the console."""

    def __init__(self, zh: str, en: str):
        self.zh, self.en = zh, en
        super().__init__(f"{zh} / {en}")


def check(ok: Any, zh: str, en: str) -> None:
    if not ok:
        raise Problem(zh, en)


def number(value: Any) -> float | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        v = float(value)
        return v if math.isfinite(v) and abs(v) <= 1e20 else None
    except (TypeError, ValueError, OverflowError):
        return None


def missing(v: Any) -> bool:
    return v is None or str(v).strip().lower() in ("", "na", "n/a", "nan", "null", "none", "--")


def unique_pairs(pairs):
    obj = {}
    for k, v in pairs:
        if k in obj:
            raise ValueError(f"重复键 / Duplicate key: {k[:80]}")
        obj[k] = v
    return obj


def invalid_number(v):
    raise ValueError(f"非有限值 / Non-finite value: {v}")


def loads(data: str | bytes):
    return json.loads(data, parse_constant=invalid_number, object_pairs_hook=unique_pairs)


def read_json(path: Path, limit: int = 8_000_000) -> Any:
    check(path.is_file() and not path.is_symlink() and path.stat().st_size <= limit,
          f"无法安全读取 {path.name}，请检查大小和位置。", f"Check the size and location of {path.name}.")
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    check(len(data) <= limit, "文件太大。", "File too large.")
    return loads(data)


def encoded(data: Any, pretty=False) -> bytes:
    return (json.dumps(data, ensure_ascii=False, sort_keys=True, allow_nan=False,
                       indent=2 if pretty else None, separators=None if pretty else (",", ":")) + "\n").encode()


def identity(data: Any) -> str:
    return hashlib.sha256(encoded(data)).hexdigest()


def hash_file(path: Path) -> str:
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def atomic(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False, prefix=".writing-") as out:
        temp = Path(out.name)
        try:
            out.write(data)
            out.flush()
            os.fsync(out.fileno())
        except BaseException:
            out.close()
            temp.unlink(missing_ok=True)
            raise
    try:
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def save(path: Path, data: Any) -> None:
    atomic(path, encoded(data, pretty=True))


def local_file(directory: Path, name: str) -> Path:
    ok = (isinstance(name, str) and 0 < len(name) <= 200 and name not in (".", "..")
          and not re.search(r'[\\/:*?"<>|\x00-\x1f]', name) and name == name.rstrip(". ")
          and not re.fullmatch(r"(?i)(aux|nul|con|prn|com[0-9]|lpt[0-9])(\..*)?", name))
    check(ok, "文件名无效，请使用简单的本地名称。", "Use a plain local file name.")
    result = directory / name
    check(not result.is_symlink() and not result.is_junction() and result.resolve().parent == directory.resolve(),
          "请使用项目内的普通文件。", "Use regular files inside the project.")
    return result


def new_id(prefix="run") -> str:
    return f"{prefix}-{uuid4().hex[:12]}"


def limit_threads():
    for name in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
        os.environ[name] = "1"
    os.environ["PYTHONNOUSERSITE"] = "1"
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    os.environ["PYTHONUTF8"] = "1"
    os.environ["TORCH_FORCE_WEIGHTS_ONLY_LOAD"] = "1"
    try:
        import psutil
        proc = psutil.Process()
        if os.name == "nt":
            proc.nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
        elif proc.nice() < 5:
            proc.nice(5)
    except (ImportError, OSError, AttributeError):
        pass


def worker_command(*arguments) -> list[str]:
    """Always start our installed code, even if a project contains a Python file."""
    from . import ROOT
    return [sys.executable, "-I", "-B", str(ROOT / "launch.py"), *map(str, arguments)]
