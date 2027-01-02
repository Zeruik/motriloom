"""MotriLoom KR12 · TechABJ · MIT. Replay only the bundled synthetic histories."""
import argparse
import os
import tempfile
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import sys

HISTORIES_SHA256 = "d31170af95f9bdbd27c6cfdbcde0e0721b50e900ade146d13518191f04009153"
TIMES = (
    "capture_ms", "visible_ms", "delivered_to_reader_ns", "processed_ns",
    "ready_ns", "receipt_confirmed_ns", "mapping_known_ns", "evidence_known_ns",
    "mapping_withdrawn_ns",
)
NAMES = {
    "capture_ms": "采集 / capture",
    "visible_ms": "可见 / visibility",
    "delivered_to_reader_ns": "读者收件 / receipt",
    "processed_ns": "处理 / processing",
    "ready_ns": "就绪 / readiness",
    "receipt_confirmed_ns": "收件确认 / confirmation",
    "mapping_known_ns": "映射获知 / mapping knowledge",
    "evidence_known_ns": "证据获知 / evidence knowledge",
    "mapping_withdrawn_ns": "撤回记录 / recorded withdrawal",
}
WHY = {
    'supported': ('可以入窗', 'Supported'),
    'unknown_visibility': ('来源可见时间未知', 'Unknown source visibility'),
    'missing_value': ('没有观测值', 'Missing value'),
    'source_late': ('来源在截止后才可见', 'Source visible later'),
    'missing_receipt': ('缺读者收件记录', 'No reader receipt'),
    'missing_confirmed_ns': ('收件确认时间未知', 'No confirmation time'),
    'mapping_late': ('读者尚未获知映射', 'Mapping not yet known'),
    'withdrawn': ('映射已撤回', 'Mapping withdrawn'),
    'ready_uncertain': ('就绪区间跨越截止', 'Ready interval straddles cutoff'),
    'confirmation_late': ('收件确认迟到', 'Confirmation late'),
}


def encode(obj):
    return (json.dumps(obj, sort_keys=True, separators=(",", ":")) + "\n").encode()


def project(case):
    """Rebuild the observation-only view and retain separate retrospective facts."""
    header, domain = case["header"], case["domain"]
    clock = domain["mapping"] if domain else None
    receipts = {p["seq"]: p for p in domain["receipts"]} if domain else {}
    view = dict(header, schema="kinet.reader-window/1", rows=[], downstream_delivery_ns=None)
    deadline = header["at_ns"]

    def interval(tick):
        ns = (tick - clock["origin_tick"]) * {"ns": 1, "us": 1000}[domain["tick_unit"]]
        radius = (ns * clock["max_drift_ppm"] + 999999) // 1000000
        return clock["lower_ns"] + ns - radius, clock["upper_ns"] + ns + radius

    facts = {}
    for r in case["records"]:
        seq = r["seq"]
        rec = receipts.get(seq)
        gaps = []
        timing = dict(capture_ms=r["capture"], visible_ms=r["visible"])
        if r["visible"] is None:
            gaps.append("unknown_visibility")
        if rec is None:
            gaps.append("missing_receipt")
        else:
            confirmed = rec["confirmed_ns"]
            if confirmed is None:
                gaps.append("missing_confirmed_ns")
            timing.update(delivered_to_reader_ns=interval(rec["received"]),
                          processed_ns=interval(rec["processed"]), ready_ns=interval(rec["ready"]),
                          receipt_confirmed_ns=confirmed, mapping_known_ns=clock["known_ns"],
                          mapping_withdrawn_ns=clock["withdrawn_ns"],
                          evidence_known_ns=None if confirmed is None else max(confirmed, clock["known_ns"]))
        # First reason for the fixed cases. Additional gaps are recorded independently.
        if r["visible"] is None:
            reason = "unknown_visibility"
        elif r["value"] is None:
            reason = "missing_value"
        elif r["visible"] * 1000000 > deadline:
            reason = "source_late"
        elif rec is None:
            reason = "missing_receipt"
        elif confirmed is None:
            reason = "missing_confirmed_ns"
        elif deadline < clock["known_ns"]:
            reason = "mapping_late"
        elif clock["withdrawn_ns"] is not None and clock["withdrawn_ns"] <= deadline:
            reason = "withdrawn"
        elif timing["ready_ns"][0] <= deadline < timing["ready_ns"][1]:
            reason = "ready_uncertain"
        elif deadline < confirmed:
            reason = "confirmation_late"
        else:
            if not (timing["ready_ns"][1] <= confirmed <= deadline
                    and timing["delivered_to_reader_ns"][0] >= r["visible"] * 1000000):
                raise ValueError
            reason = "supported"
            row = dict(timing, seq=seq, value=r["value"], clock_id=domain["clock_id"],
                       epoch=domain["epoch"], tick_unit=domain["tick_unit"])
            del row["mapping_withdrawn_ns"]  # Later withdrawal is not an input.
            view["rows"].append(row)
        facts[seq] = reason, gaps, timing
    return encode(view), facts


class HistoryError(ValueError):
    pass


def review(raw):
    source = Path(__file__).with_name("histories.json")
    try:
        data = read_local(source, 65536)
    except (ValueError, OSError) as exc:
        raise HistoryError from exc
    if sha256(data).hexdigest() != HISTORIES_SHA256:
        raise HistoryError
    histories = {}
    for name, case in sorted(json.loads(data).items()):
        window, facts = project(case)
        if window == raw:
            histories[name] = facts
    if not histories:
        raise ValueError
    view = json.loads(raw)
    evidence = []
    for seq in sorted(next(iter(histories.values()))):
        reasons, gaps, times = defaultdict(list), defaultdict(list), []
        for name, facts in histories.items():
            reason, missing, timing = facts[seq]
            reasons[reason].append(name)
            for gap in missing:
                gaps[gap].append(name)
            times.append(timing)
        different = [k for k in TIMES if len({t.get(k) for t in times}) > 1]
        evidence.append(dict(seq=seq, reasons=dict(reasons), timing_gaps=dict(gaps), timing_differs=different))
    return dict(schema="motriloom.kr12-lesson/1", purpose="retrospective-only", synthetic=True,
                histories_sha256=HISTORIES_SHA256, window_sha256=sha256(raw).hexdigest(),
                scope={k: view[k] for k in ("group", "session", "source", "reader", "clock", "at_ns", "unit")},
                eligible=len(view["rows"]), candidates=list(histories), origin="unknown",
                source_independence="unknown", downstream_delivery_ns=None, evidence=evidence)


def text(report, terms):
    s = report["scope"]
    names = report["candidates"]
    lines = [
        "融训 KR12 · 合成练习事后复核 / Synthetic retrospective review",
        f"{s['group']} · {s['session']} · {s['source']} ({s['unit']}) · {s['reader']} · {s['at_ns']} {s['clock']}",
        "读者窗口行数 / Eligible rows  " + str(report["eligible"]),
        f"逐字节相符的历史 / Matching histories ({len(names)})  " + ", ".join(names),
        "真实来源、来源独立性和融训收件时间未知。 / Origin, independence and delivery to MotriLoom remain unknown.",
        "多份历史相符。请对照每条记录的原因。 / Multiple histories fit. Compare the reasons by row."
        if len(names) > 1 else "只在本练习内唯一。 / Unique only within this exercise.",
    ]
    if not report["eligible"]:
        lines.append("这是合法空窗。仅凭空窗无法断定原因。 / Valid empty window. It alone cannot establish why.")
    lines.extend(["", "逐行首要原因 / First reason by row · * 全部相符历史 / all matches"])
    for item in report["evidence"]:
        labels = []
        for reason, group in item["reasons"].items():
            who = "*" if group == names else ",".join(group)
            desc = terms.get(reason, ("该历史没有此行", "Absent in this history"))
            labels.append(who + " → " + " / ".join(desc))
        lines.append(f"#{item['seq']}  " + " | ".join(labels))
        for gap, group in item["timing_gaps"].items():
            if item["reasons"].get(gap) != group:
                who = "*" if group == names else ",".join(group)
                lines.append("    缺证 / Gap · " + who + " → " + " / ".join(terms[gap]))
        if item["timing_differs"]:
            lines.append("    时间证据不同 / Timing differs · " +
                         ", ".join(NAMES[k] for k in item["timing_differs"]))
    lines.extend(["", "请保留原始记录、交接说明与独立摘要。 / Keep the original records, handoff note and independent digest.",
                  "含事后信息，不能作为训练输入。 / Contains retrospective facts. Do not use as model input.",
                  "Window SHA-256  " + report["window_sha256"]])
    return "\n".join(lines) + "\n"


def read_local(path, limit):
    if path.is_symlink() or not path.is_file():
        raise ValueError
    with path.open("rb") as f:
        data = f.read(limit + 1)
    if len(data) > limit:
        raise ValueError
    return data


def refuse(code, message):
    sys.stderr.buffer.write(f"拒绝 / REFUSED [{code}] {message}\n".encode("utf-8"))
    return 2


def save_new(dest, data):
    # Only the final link exposes the completed file. Never replace an existing name.
    handle = tempfile.NamedTemporaryFile(dir=dest.parent, prefix=".kr14-", suffix=".partial",
                                         delete=False)
    temp = Path(handle.name)
    try:
        with handle as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.link(temp, dest)
    finally:
        temp.unlink(missing_ok=True)


# These pins bind the classroom choices to the original published windows only.
LESSON = {'A': 'ce5651db01bbbcc0f4ce9d53eafebc727833b63e1d5353d12d95c0048d30a454', 'B': 'ab8a0c457c89ade7da4030e9bc1a30668260f9c66f5bafd7d3f36110a2b432d8', 'C': '001598fe35f9593a91a5ed93c89cdbae3c16419fb4a3e1a37920093893bb7b27'}


def menu():
    # Match the UTF-8 reports when prompts are redirected through legacy pipes.
    if not sys.stdout.isatty():
        sys.stdout.reconfigure(encoding="utf-8")
    directory = Path(__file__).resolve().parent
    print("融训 · 合成窗口 / Synthetic windows · Q 退出 / Quit")
    try:
        key = input("A 台灯空窗 / Empty lamp   B 台灯 / Lamp   C 台秤 / Scale [A/B/C] > ").strip().upper()
        if key == "Q":
            return None
        if key not in LESSON:
            raise ValueError
        action = input("1 查看 / Read   2 另存 / Save new   3 核对 / Verify [1/2/3] > ").strip().upper()
        if action == "Q":
            return None
        if action not in ("1", "2", "3"):
            raise ValueError
    except (EOFError, KeyboardInterrupt):
        return None
    args = [str(directory / (key + ".json")), "--expect-window", LESSON[key]]
    if action != "1":
        name = "saved-" + key + ".json"
        print("练习目录 / Lesson folder · " + name, flush=True)
        args.extend(["--save-report" if action == "2" else "--verify-report", str(directory / name)])
    return args


def main():
    parser = argparse.ArgumentParser(description="合成窗口复核 / Replay a saved synthetic window",
                                     allow_abbrev=False)
    parser.add_argument("window", type=Path, help="A.json, B.json, C.json")
    parser.add_argument("--json", action="store_true", help="输出 JSON / Emit JSON")
    parser.add_argument("--expect-window", action="append", metavar="SHA256",
                        help="另行保留的窗口摘要 / Independently retained window digest")
    parser.add_argument("--verify-report", action="append", type=Path, metavar="FILE",
                        help="核对原始 JSON 报告 / Verify the original JSON report")
    parser.add_argument("--save-report", type=Path, action="append", metavar="NEW.json",
                        help="保存新报告，不覆盖 / Save a new report without replacing files")
    argv = sys.argv[1:]
    if not argv:
        try:
            argv = menu()
        except ValueError:
            return refuse("choice", "请重新运行并选择菜单中的一项 / Restart and select a listed choice")
        if argv is None:
            print("已取消 / Cancelled")
            return 1
    args = parser.parse_args(argv)
    if args.save_report and (len(args.save_report) != 1 or not args.expect_window
                             or args.verify_report or args.json
                             or args.save_report[0].suffix.lower() != ".json"):
        return refuse("options", "请指定独立窗口摘要和一个新 JSON 文件名 / Use a separate window digest and one new JSON filename")
    if args.verify_report and (not args.expect_window or len(args.verify_report) != 1):
        return refuse("pair", "须提供一个报告和独立窗口摘要 / Supply one report and a separate window digest")
    try:
        raw = read_local(args.window, 16384)
    except (ValueError, OSError):
        return refuse("input", "请选择原始窗口 / Choose an original window")
    digest = sha256(raw).hexdigest()
    if args.expect_window and args.expect_window != [digest]:
        return refuse("window", "窗口摘要不符或重复指定，请检查交接记录 / Check the handoff digest and specify it once")
    try:
        report = review(raw)
    except HistoryError:
        return refuse("history", "历史文件缺失或摘要不符，请恢复完整原件再核对 / Restore the complete pinned histories file")
    except (ValueError, OSError, KeyError, TypeError):
        return refuse("replay", "请核对窗口和练习原件 / Check window and exercise files")
    if args.save_report:
        try:
            save_new(args.save_report[0], encode(report))
        except FileExistsError:
            return refuse("exists", "已有文件保留，请用 3 核对或换新目录 / File kept. Verify with 3 or use a fresh folder")
        except OSError:
            return refuse("save", "未确认保存，请检查空间和硬链接支持，若有成品先复核 / Save unconfirmed. Check space and hard links, verify any final file")
        sys.stderr.buffer.write("已另存，来源仍未知 / Saved separately. Origin unknown\n".encode("utf-8"))
        return 0
    if args.verify_report:
        try:
            saved = read_local(args.verify_report[0], 32768)
        except (ValueError, OSError):
            return refuse("input", "无法读取报告 / Cannot read report")
        if saved != encode(report):
            return refuse("report", "报告与复算字节不同，请检查版本、内容和换行 / Check report version, content and line endings")
    if args.expect_window:
        status = ("窗口摘要与报告复算均相符 / Window digest and replayed report match"
                  if args.verify_report else "窗口摘要相符 / Window digest matches")
        sys.stderr.buffer.write((status + " · 来源仍未知 / Origin remains unknown\n").encode("utf-8"))
    sys.stdout.buffer.write(encode(report) if args.json else text(report, WHY).encode("utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
