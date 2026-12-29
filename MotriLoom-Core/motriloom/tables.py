"""Bounded offline import. Values and units are reported independently of semantics."""
from __future__ import annotations

import csv
import datetime as dt
import io
import math
import re
import statistics
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .common import check, loads, missing, number, Problem

TABLES = {".csv", ".tsv", ".jsonl", ".ndjson", ".xlsx"}
MAX_ROWS, MAX_FIELDS, MAX_CELLS = 150_000, 256, 2_000_000
MAX_TABLE = 40 * 1024 * 1024
TIME_SCALES = {"s": 1., "ms": .001, "µs": 1e-6, "ns": 1e-9}
KNOWN = {
    "visible": tuple(prefix+suffix for prefix in ("visible","available","visible_time","available_at","可见时间",
                                                  "feature_ready","feature_available","predictor_visible","可用时间")
                     for suffix in ("","_s","_ms","_us","_ns")),
    "receipt": tuple(prefix+suffix for prefix in ("received","received_at","receipt","接收时间")
                     for suffix in ("","_s","_ms","_us","_ns")),
    "time": ("capture_ns","capture_ms","capture_time_ns","capture_time_ms","tick_ns","timestamp_ms", "time_ms", "timestamp_us", "timestamp_ns", "time_s", "timestamp_s",
             "time", "timestamp", "时间戳", "时间", "时间戳_ms", "时间_秒"),
    "person": ("subject", "participant", "person_id", "person", "subject_id", "人员", "人员编号", "被试"),
    "session": ("seq","sequence","session", "session_id", "recording", "trial_id", "会话", "会话编号", "记录编号"),
    "experiment": ("experiment", "experiment_id", "group", "实验组", "实验编号"),
    "target": ("label", "terrain", "class", "posture", "标签", "地形", "姿态"),
}
UNITS = {"s":"s", "ms":"ms", "us":"µs", "µs":"µs", "ns":"ns", "a":"A", "ma":"mA",
         "deg":"°", "degree":"°", "rad":"rad", "deg_s":"°/s", "rad_s":"rad/s",
         "m_s2":"m/s²", "m_s_2":"m/s²", "m/s²":"m/s²", "nm":"N·m", "hz":"Hz",
         "v":"V", "秒":"s", "毫秒":"ms", "微秒":"µs", "纳秒":"ns", "g":"g"}


def unit_of(name):
    found = re.search(r"[\[(（【]([^\])）】]+)[\])）】]$", name)
    if found:
        u = found[1].strip()
        return UNITS.get(u.casefold().replace("μ","µ"), u)
    for key in sorted(UNITS, key=len, reverse=True):
        if name.casefold().endswith("_"+key):
            return UNITS[key]
    return ""


# Only exact stems and explicit unit tokens. Never infer a time scale from values.
CLOCK_STEMS = {
    "time": ("time","timestamp","capture","capture_time","tick","时间","时间戳","采集时间","采集时刻"),
    "visible": ("available","visible","available_at","visible_time","feature_ready",
                "feature_available","predictor_visible","可用时间","可见时间","处理完成时间"),
    "receipt": ("received","receipt","received_at","接收时间","接收时刻"),
}
CLOCK_UNIT = re.compile(r"(?:_|\s+)(ns|ms|us|μs|s|秒|毫秒|微秒|纳秒)$")
BRACKET = re.compile(r"(?:\[([^\[\]]+)\]|\(([^()]+)\)|（([^（）]+)）|【([^【】]+)】)$")


def clock_header(field):
    """Return the role and explicit unit tokens, including conflicting declarations."""
    stem = field.strip().casefold()
    units = []
    for _ in range(2):
        match = BRACKET.search(stem) or CLOCK_UNIT.search(stem)
        if not match:
            break
        token = next(x for x in match.groups() if x).strip().replace("μ","µ")
        units.append(UNITS.get(token,token))
        stem = stem[:match.start()].rstrip()
    stem = "_".join(stem.split())
    role = next((k for k,v in CLOCK_STEMS.items() if stem in v), "")
    return role, units


def clock_unit(field):
    role, units = clock_header(field)
    if role and units:
        return units[0] if len(set(units)) == 1 and units[0] in TIME_SCALES else ""
    return unit_of(field) if unit_of(field) in TIME_SCALES else ""


def candidates(fields, kind):
    if kind in CLOCK_STEMS:
        return [f for f in fields if clock_header(f)[0] == kind]
    return [f for f in fields if f.strip().casefold() in KNOWN[kind]]


def suggest(fields, kind):
    options = candidates(fields, kind)
    if kind in CLOCK_STEMS and len(options)==1:
        _, units = clock_header(options[0])
        if units and not clock_unit(options[0]):
            return ""
    return options[0] if len(options) == 1 else ""


def clock_basis(mapping):
    field = mapping.get("visible","")
    if not field:
        return "capture_only"
    return "receipt_proxy" if clock_header(field)[0] == "receipt" else "mapped"


def stamp(v, unit):
    if unit == "ISO 8601":
        try:
            obj = dt.datetime.fromisoformat(str(v).strip())
            if obj.tzinfo is None:
                return None
            return obj.timestamp()
        except (ValueError, OSError, OverflowError):
            return None
    n = number(v)
    return n * TIME_SCALES[unit] if n is not None and unit in TIME_SCALES else None


def scalar(v):
    if isinstance(v, (dict, list)):
        raise Problem("请把嵌套字段展开成表格列。", "Flatten nested fields into scalar columns.")
    if isinstance(v, (dt.datetime, dt.date, dt.time)):
        return v.isoformat()
    if isinstance(v, str):
        check(len(v) <= 8192, "单元格文字太长。", "A cell exceeds 8192 characters.")
        return v.strip()
    return v


def header(row):
    items = [str(c).strip() if c is not None else "" for c in row]
    check(0 < len(items) <= MAX_FIELDS and all(items) and len(set(items))==len(items)
          and all(len(c)<=96 and not any(ord(x)<32 for x in c) for c in items),
          "表头需要 1–256 个不重复、非空的列名。", "Use 1–256 unique, non-empty column names.")
    return items


def count_guard(n, width):
    check(n <= MAX_ROWS and width <= MAX_FIELDS and n * width <= MAX_CELLS,
          "表格太大。请按实验分成更小的表格。", "Table too large. Split by recording or experiment.")


@dataclass
class Source:
    name: str
    fields: list[str]
    rows: list[dict[str, Any]]
    meta: dict = field(default_factory=dict)
    _stats: dict = field(default_factory=dict)

    def stats(self):
        if self._stats:
            return self._stats
        for f in self.fields:
            values = [r.get(f) for r in self.rows if not missing(r.get(f))]
            numeric = sorted(v for v in map(number, values) if v is not None)
            n = len(numeric)
            outliers = 0
            if n >= 8:
                q1, _, q3 = statistics.quantiles(numeric, n=4, method="inclusive")
                margin = (q3-q1) * 3.
                if margin:
                    outliers = sum(v < q1-margin or v > q3+margin for v in numeric)
            self._stats[f] = dict(missing=len(self.rows)-len(values), numeric=n,
                                  nonnumeric=len(values)-n, unit=unit_of(f), outliers=outliers,
                                  minimum=numeric[0] if n else None, maximum=numeric[-1] if n else None,
                                  distinct=len(set(map(str,values))))
        return self._stats

    def time_profile(self, time, unit, person="", session="", experiment=""):
        # Keep acquisition-order diagnostics but estimate Hz in the order used by align.
        clocks = {}
        invalid = duplicate = reordered = 0
        for row in self.rows:
            t = stamp(row.get(time), unit)
            if t is None or not math.isfinite(t) or abs(t) >= 10**12:
                invalid += 1
                continue
            group = tuple(str(row.get(k, "")).strip() if k else ""
                          for k in (person, session, experiment))
            values = clocks.setdefault(group, [])
            if values and t < values[-1]:
                reordered += 1
            values.append(t)
        deltas = []
        for values in clocks.values():
            values.sort()
            for i in range(1, len(values)):
                d = values[i] - values[i-1]
                if d == 0:
                    duplicate += 1
                else:
                    deltas.append(d)
        period = statistics.median(deltas) if deltas else 0.
        return dict(invalid=invalid, duplicates=duplicate, reordered=reordered,
                    hz=round(1/period, 6) if period > 1e-12 else None,
                    gaps=sum(d>1.5*period for d in deltas), groups=len(clocks))


def from_rows(name, rows, meta, header_line=1):
    it = iter(rows)
    check(0 <= header_line <= 1000, "请输入有效的表头行。", "Check the header row.")
    for _ in range(max(0, header_line-1)):
        next(it, None)
    start = next(it, None)
    check(start, "表格为空，请检查表头位置。", "Empty table. Check the header position.")
    if header_line:
        fields = header(start)
    else:
        import itertools
        fields = header([f"field_{i+1}" for i in range(len(start))])
        it = itertools.chain([start], it)
    data = []
    for i, row in enumerate(it, header_line+1):
        if not row or all(missing(v) for v in row):
            continue
        count_guard(len(data)+1, len(fields))
        check(len(row) == len(fields), f"{name} 的第 {i} 行列数与表头不符。",
              f"Row {i} of {name} has a different number of columns.")
        data.append(dict(zip(fields, map(scalar,row))))
    check(data, "只有表头，未发现记录。", "No records below the header.")
    meta.update(header_line=header_line)
    return Source(name, fields, data, meta)


def read_excel(path, header_line, sheet):
    import openpyxl
    with zipfile.ZipFile(path) as z:
        files = z.infolist()
        check(len(files) <= 1500 and sum(f.file_size for f in files) <= 100_000_000
              and not any(f.flag_bits & 1 or f.filename.lower().endswith("vbaproject.bin") for f in files),
              "工作簿体积过大、已加密或含宏。请另存为普通表格。", "Use a smaller, unencrypted, macro-free workbook.")
    book = openpyxl.load_workbook(path, read_only=True, data_only=True, keep_links=False)
    try:
        check(0 <= sheet < len(book.worksheets), "找不到工作表。", "Worksheet not found.")
        ws = book.worksheets[sheet]
        count_guard(max(0,(ws.max_row or 0)-1), ws.max_column or 1)
        return from_rows(path.name, ws.iter_rows(values_only=True),
                         {"format":"xlsx", "sheet":ws.title, "sheets":book.sheetnames}, header_line)
    finally:
        book.close()


def read_table(path: Path, header_line=1, sheet=0) -> Source:
    ext = path.suffix.lower()
    check(ext in TABLES and path.stat().st_size <= MAX_TABLE, "请选择 40 MiB 以内的表格。",
          "Select a supported table up to 40 MiB.")
    try:
        if ext == ".xlsx":
            return read_excel(path, header_line, sheet)
        raw = path.read_bytes()
        for encoding in ("utf-8-sig", "gb18030"):
            try:
                text = raw.decode(encoding)
                break
            except UnicodeDecodeError:
                continue
        else:
            raise Problem("请将文本另存为 UTF-8。", "Save this text as UTF-8.")
        check("\x00" not in text, "请使用普通文本文件。", "Select a plain text file.")
        meta = {"format":ext[1:], "encoding":encoding}
        if ext in {".jsonl", ".ndjson"}:
            fields, rows = {}, []
            for i, line in enumerate(io.StringIO(text), 1):
                if not line.strip():
                    continue
                try:
                    obj = loads(line)
                    if not isinstance(obj,dict):
                        raise ValueError()
                    fields.update(dict.fromkeys(obj))
                    count_guard(len(rows)+1,len(fields))
                    rows.append({k:scalar(v) for k,v in obj.items()})
                except Problem:
                    raise
                except (ValueError, RecursionError) as err:
                    raise Problem(f"第 {i} 行 JSON 无效。", f"Invalid JSON object on line {i}.") from err
            check(rows, "文件没有记录。", "No records found.")
            return Source(path.name, header(list(fields)), rows, meta)
        try:
            delimiter = csv.Sniffer().sniff(text[:8192], delimiters=",;\t|").delimiter
        except csv.Error:
            delimiter = "\t" if ext == ".tsv" else ","
        meta.update(delimiter=delimiter)
        return from_rows(path.name, csv.reader(io.StringIO(text,newline=""), delimiter=delimiter,strict=True),
                         meta, header_line)
    except Problem:
        raise
    except Exception as exc:
        raise Problem(f"无法读取 {path.name}。请检查文件格式、编码及表头。",
                      f"Cannot read {path.name}. Check the format, encoding and header.") from exc
