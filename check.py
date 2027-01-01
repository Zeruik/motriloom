"""Offline checks for the MotriLoom KR12 exercise. Run with python3 -ISB check.py."""
import hashlib
import html
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
EXPECTED = {
    "A": (0, ["late", "unwitnessed", "withdrawn"], "43c438e975e346dc9cb31d63a4d9c0ba31bbf53f6608e6a032163f9154a78f37"),
    "B": (2, ["at", "future", "later-stamp", "pending"], "78bcd94573dcdc29624404198bf486687711e329b9a0c555194d903a23624eec"),
    "C": (0, ["original-before"], "c0d96e3418f5d97dd92532b49a5dfa8bdc1900d56eadd137fd185edbacfe8a89"),
}


def check(ok, name):
    if not ok:
        raise SystemExit("失败 / FAILED · " + name)


def run(path, *args, refused=False):
    r = subprocess.run([sys.executable, "-ISB", str(ROOT / "trace.py"), str(path), *args],
                       capture_output=True, timeout=10)
    if refused:
        check(r.returncode == 2 and b"REFUSED" in r.stderr and not r.stdout, "expected refusal")
    else:
        check(r.returncode == 0 and not r.stderr, "replay")
    return r.stdout


def check_menu():
    import shutil
    with tempfile.TemporaryDirectory() as folder:
        dest = Path(folder) / "双语 lesson"
        dest.mkdir()
        for name in ("trace.py", "histories.json", "B.json"):
            shutil.copyfile(ROOT / name, dest / name)

        def choose(keys, status, expected):
            result = subprocess.run([sys.executable, "-ISB", "trace.py"], input=keys.encode(),
                                    cwd=dest, capture_output=True, timeout=10)
            check(result.returncode == status and expected in result.stdout + result.stderr, repr(keys))
            print("Menu", repr(keys), status, expected.decode())

        report = dest / "saved-B.json"
        choose("B\nQ\n", 1, b"Cancelled")
        choose("B\n4\n", 2, b"[choice]")
        choose("B\n3\n", 2, b"[input]")
        choose("B\n1\n", 0, b"Matching histories (4)")
        check(not report.exists(), "preview only")
        choose("B\n2\n", 0, b"Saved separately")
        original = report.read_bytes()
        check(hashlib.sha256(original).hexdigest() ==
              "4c75e2fb8ef082fb55a87a394ebc46f142669f7a928f5f4a4a29d1559ace3c0b", "KR12 report")
        choose("B\n2\n", 2, b"[exists]")
        check(report.read_bytes() == original, "report retained")
        report.write_bytes(original[:80])
        choose("B\n3\n", 2, b"[report]")
        report.write_bytes(original)
        choose("B\n3\n", 0, b"replayed report match")


def main():
    check_menu()
    page = (ROOT / "Read-first.html").read_text(encoding="utf-8")
    for name, (rows, histories, digest) in EXPECTED.items():
        window = ROOT / (name + ".json")
        text = run(window)
        check(hashlib.sha256(text).hexdigest() == digest, name + " text")
        check(html.escape(text.decode("utf-8").strip(), quote=False) in page, name + " HTML")
        report = json.loads(run(window, "--json"))
        check(report["eligible"] == rows and report["candidates"] == histories, name)
        check(report["origin"] == report["source_independence"] == "unknown"
              and report["downstream_delivery_ns"] is None, "unknown")
        print(name, rows, histories)
    raw = (ROOT / "B.json").read_bytes()
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder) / "A.json"
        copy.write_bytes(raw)
        check(json.loads(run(copy, "--json"))["candidates"] == EXPECTED["B"][1], "name")
        saved = run(copy, "--json")
        for label, old, new in [
            ("unit", b'"lx"', b'"g"'),
            ("cutoff", b'"at_ns":115000000', b'"at_ns":115000001'),
            ("delivery", b'"downstream_delivery_ns":null', b'"downstream_delivery_ns":0'),
            ("visibility", b'"visible_ms":81', b'"visible_ms":null'),
        ]:
            check(raw.count(old) == 1, label)
            copy.write_bytes(raw.replace(old, new))
            run(copy, refused=True)
            print("拒绝 / REFUSED ·", label)
        copy.write_bytes(saved)
        run(copy, refused=True)
        print("拒绝 / REFUSED · report")
        copy.write_bytes(raw)
        check(run(copy, "--json") == saved, "reopen")
    print("通过 / PASS")


if __name__ == "__main__":
    main()
