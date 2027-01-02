"""Offline lesson checks. No package installation or remote interpreter resolution."""
import hashlib
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
BASE = "75077b4754d2a52b560243a863a92039c672bf64"
OLD_SUMS = "6e57af0641f1ba727683bc8322d0ea4e6d59e4a3ecdbf667cdd37c84d0ca8e1c"
OLD_TRACE = "6b8d3eb50df663e7809ea2cc16c8d6d2d37fb49eaa92d09d4693e2dd2eabd5ac"
# Reconstruct 805c995 first (README only), then 75077b4 (trace only).
CI_SUMS = "2cedd912434ad77153d16e23f737ace38d16be7ec7cbee6361f3f3e2e73786e1"
CI_README = "ed7043c80a5ab9e9e9998070ce6de0dae8a8b29ede9fd1f46303461d04873755"
NEW_SUMS = "130f283f743ad23e62ee07509b4becf454962dabd4aede7e3ab2b736dcce8ecf"
CI_FILES = {".github/lesson_ci.py", ".github/workflows/lesson.yml"}


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT).decode().strip()


def verify():
    manifest = (ROOT / "SHA256SUMS").read_bytes()
    require(hashlib.sha256(manifest).hexdigest() == NEW_SUMS, "Changed lesson manifest")
    entries = dict(line.split("  ")[::-1] for line in manifest.decode().splitlines())
    previous = manifest.replace((entries["README.md"] + "  README.md").encode(),
                                (CI_README + "  README.md").encode(), 1)
    require(hashlib.sha256(previous).hexdigest() == CI_SUMS, "Unexpected change from 805c995")
    original = previous.replace((entries["trace.py"] + "  trace.py").encode(),
                                (OLD_TRACE + "  trace.py").encode(), 1)
    require(hashlib.sha256(original).hexdigest() == OLD_SUMS, "Unexpected change from " + BASE)
    paths = set(git("ls-files", "-z").rstrip("\0").split("\0"))
    require(paths == set(entries) | {"SHA256SUMS"} | CI_FILES, "Unexpected tracked files")
    for name, digest in entries.items():
        f = ROOT / name
        require(not f.is_symlink() and hashlib.sha256(f.read_bytes()).hexdigest() == digest, name)
    print("Verified lesson files:", len(entries), "plus manifest", NEW_SUMS, flush=True)


def candidates(version):
    yield Path(sys.executable)
    cache = os.environ.get("RUNNER_TOOL_CACHE")
    if cache:
        for folder in (Path(cache) / "Python").glob(version + ".*"):
            if folder.name.split(".")[-1].isdigit():
                yield folder / "x64" / ("python.exe" if os.name == "nt" else "bin/python3")
    if os.name != "nt":
        installed = shutil.which("python" + version)
        if installed:
            yield Path(installed)


def main():
    require(sys.argv[1:] in (["3.12"], ["3.13"]), "Choose 3.12 or 3.13")
    version = sys.argv[1]
    if os.environ.get("GITHUB_ACTIONS") == "true":
        require(git("rev-parse", "HEAD") == os.environ["GITHUB_SHA"], "Wrong checkout")
        require(os.environ["RUNNER_ARCH"] == "X64", "Expected x64 runner")
        print("Commit", os.environ["GITHUB_SHA"])
    print("Host", platform.system(), platform.machine(), "base", BASE)
    probe = ("import platform,sys; print(platform.python_implementation(), "
             "platform.python_version(), platform.machine(), sys.maxsize)")
    for candidate in candidates(version):
        if not candidate.is_file():
            continue
        command = [str(candidate), "-ISB", "-X", "utf8"]
        identity = subprocess.check_output(command + ["-c", probe], timeout=10).decode().split()
        impl, actual, arch, size = identity
        if (impl == "CPython" and actual.startswith(version + ".") and
                arch.lower() in {"x86_64", "amd64"} and int(size) == 2**63-1):
            break
    else:
        raise SystemExit("Missing preinstalled CPython x64 " + version + ". No download attempted.")
    print("Interpreter", *identity)
    verify()
    try:
        subprocess.run(command + ["check.py"], cwd=ROOT, timeout=120, check=True)
        env = dict(os.environ, LC_ALL="C")
        r = subprocess.run([str(candidate), "-ISB", "-X", "utf8=0", "trace.py"],
                           input=b"B\n1\n", capture_output=True, env=env, cwd=ROOT, timeout=15)
        require(r.returncode == 0 and "融训" in r.stdout.decode("utf-8")
                and b"Matching histories (4)" in r.stdout, "Redirected menu failed")
        print("Redirected bilingual B menu OK")
    finally:
        verify()


if __name__ == "__main__":
    main()
