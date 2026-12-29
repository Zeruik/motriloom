"""Local project snapshots. Source files are never edited, referenced by URL, or executed."""
from __future__ import annotations

from pathlib import Path
import os
import shutil
import tempfile
from . import __version__
from .common import Problem, check, save, read_json, local_file, hash_file, identity, new_id
from .tables import TABLES, read_table, suggest, unit_of, clock_unit
from .media import MEDIA, RGB
from .demo import generate, SENSORS, VISION, ORIGIN

PROJECT_FILE = "project.motriloom"
EXTENSIONS = TABLES | MEDIA
MAX_FILES, MAX_TOTAL = 512, 512*1024*1024


def collect(paths):
    pending = list(map(Path, paths))
    selected = []
    scanned = 0
    while pending:
        item = pending.pop()
        scanned += 1
        check(scanned<=5000, "文件夹过大，请选择更具体的记录目录。", "Choose a smaller recordings folder.")
        check(not str(item).startswith(("\\\\","//")) and not item.is_symlink() and not item.is_junction(),
              "只接受本地文件，不读取链接。", "Only direct local files are supported.")
        if item.is_dir():
            for f in item.iterdir():
                if not f.name.startswith("."):
                    pending.append(f)
                check(len(pending)<=5000, "请缩小选择范围。","Narrow your selection.")
        elif item.suffix.lower() in EXTENSIONS and item.is_file():
            selected.append(item)
            check(len(selected)<=MAX_FILES, "一次最多 512 个文件。", "Select at most 512 files.")
    check(selected, "请导入 CSV、XLSX、JSONL、图像或视频。", "Import CSV, XLSX, JSONL, images or video.")
    return sorted(selected, key=lambda p:p.name.casefold())


class Project:
    def __init__(self, path: Path):
        path = Path(path)
        if path.is_file() and path.name == PROJECT_FILE:
            path = path.parent
        self.path = path.resolve()
        self.raw = local_file(self.path, "raw")
        self.runs = local_file(self.path, "runs")
        self.file = local_file(self.path, PROJECT_FILE)
        self.meta = read_json(self.file, 2_000_000)
        check(self.meta.get("schema")=="motriloom.project/1" and self.raw.is_dir() and self.runs.is_dir(),
              "请选择有效的融训项目。","Select a valid MotriLoom project.")
        from .registry import validate
        validate("project",self.meta)
        self.verify()
        self._cache = {}

    @classmethod
    def create(cls, folder: Path, title: str, demo=False, *, media=True):
        folder = Path(folder)
        folder.mkdir(exist_ok=True, parents=True)
        path = local_file(folder, title.strip())
        check(len(title)<=80 and not path.exists(), "项目名过长或已使用，请换一个名称。",
              "Choose a shorter, unused project name.")
        path.mkdir()
        (path/"raw").mkdir()
        (path/"runs").mkdir()
        save(path/PROJECT_FILE, dict(schema="motriloom.project/1", app=__version__, title=path.name,
             origin="unclassified", files=[], options={}, config=None, latest=None, holdouts={}))
        project = cls(path)
        if demo:
            with tempfile.TemporaryDirectory(dir=path) as tmp:
                project.add(generate(Path(tmp),media=media), generated=True)
        return project

    @property
    def synthetic(self):
        return self.meta["origin"] == "synthetic"

    @property
    def names(self):
        return [entry["name"] for entry in self.meta["files"]]

    @property
    def tables(self):
        return [n for n in self.names if Path(n).suffix.lower() in TABLES]

    @property
    def media(self):
        return [n for n in self.names if Path(n).suffix.lower() in MEDIA]

    @property
    def dataset_id(self):
        return identity(sorted(entry["sha256"] for entry in self.meta["files"]))

    def save(self):
        save(self.file, self.meta)

    def verify(self):
        files = self.meta["files"]
        check(isinstance(files,list) and len(files)<=MAX_FILES and len(set(n.casefold() for n in self.names))==len(files),
              "项目清单异常。", "Invalid project manifest.")
        total = 0
        for f in files:
            path = local_file(self.raw, f["name"])
            check(path.suffix.lower() in EXTENSIONS and path.is_file(),
                  f"原始文件 {path.name} 不存在。", f"Missing raw file {path.name}.")
            total += path.stat().st_size
            check(total<=MAX_TOTAL and path.stat().st_size==f["bytes"] and hash_file(path)==f["sha256"],
                  f"{path.name} 与导入时不一致，请使用原始副本建立新项目。",
                  f"{path.name} has changed. Create a project from the original files.")

    def add(self, paths, generated=False):
        check(not self.synthetic and not (generated and self.names),
              "教学项目不能混入其他记录。请另建空白项目。","Keep the synthetic demo separate. Create a blank project.")
        check(not self.meta["latest"], "已有训练记录，请为新数据建立新项目。",
              "Training has started. Create a separate project for different data.")
        selected = collect(paths)
        names = [n.casefold() for n in self.names + [p.name for p in selected]]
        check(len(names)<=MAX_FILES and len(names)==len(set(names)), "有同名文件，请先区分文件名，或减少文件数量。",
              "Use unique file names and at most 512 files.")
        check(sum(f["bytes"] for f in self.meta["files"])+sum(p.stat().st_size for p in selected)<=MAX_TOTAL,
              "每个项目最多 512 MiB。","Maximum project size is 512 MiB.")
        added, records = [], []
        old = self.meta.copy()
        try:
            for p in selected:
                dest = local_file(self.raw,p.name)
                with p.open("rb") as src, dest.open("xb") as dst:
                    added.append(dest)
                    shutil.copyfileobj(src,dst,1024*1024)
                check(dest.stat().st_size==p.stat().st_size and hash_file(dest)==hash_file(p),
                      "导入时文件有变化，请重试。", "Source changed during import. Try again.")
                records.append(dict(name=p.name,bytes=dest.stat().st_size,sha256=hash_file(dest),
                                    modified_ns=p.stat().st_mtime_ns,format=p.suffix.lower()[1:]))
            self.meta.update(files=self.meta["files"]+records, config=None,
                             origin="synthetic" if generated else "unclassified")
            self.save()
        except Exception:
            self.meta = old
            for p in added:
                p.unlink(missing_ok=True)
            raise

    def table(self, name, options=None):
        check(name in self.tables,"请选择已导入的表格。","Select an imported table.")
        opts = (self.meta["options"] if options is None else options).get(name,{})
        key = (name,opts.get("header_line",1),opts.get("sheet",0))
        if key not in self._cache:
            from .registry import registry
            if len(self._cache)>=4:
                self._cache.clear()
            self._cache[key] = registry.get("DatasetAdapter","records")(local_file(self.raw,name),key[1],key[2])
        return self._cache[key]

    def mapping(self, name, secondary=False):
        source = self.table(name)
        roles = {key:suggest(source.fields,key) for key in ("time","person","session","experiment")}
        roles["time_unit"] = clock_unit(roles["time"])
        roles.update(file=name, features=[], units={})
        if self.synthetic:
            roles["features"] = [f for f in (VISION if secondary else SENSORS) if f in source.fields]
        roles["units"] = {f:unit_of(f) or ("1" if f in VISION and self.synthetic else "") for f in source.fields}
        if secondary:
            roles.update(offset_ms=0., max_age_ms=240., media_file="", frame_index="")
        return roles

    def defaults(self):
        check(self.tables,"先导入一份带时间和分组的表格。","Import a table with timestamps and groups.")
        from .welcome import LESSON
        trays = self.synthetic and self.tables == [LESSON]
        name = 'observations.csv' if self.synthetic and not trays else self.tables[0]
        primary = self.mapping(name)
        secondary = self.mapping("vision.jsonl",True) if self.synthetic and not trays else None
        if trays:
            primary.update(features=['mass_g','signal_V'],visible='available_ms')
        return dict(schema="motriloom.run/1", dataset=self.dataset_id, options=self.meta["options"].copy(),
                    primary=primary, secondary=secondary, target=suggest(self.table(name).fields,"target"),
                    task="classification", group="person" if primary["person"] else "session",
                    confirmed=False, window=4 if trays else 12, stride=2, horizon=1, sample_ms=0., max_gap_ms=0.,
                    missing="mask", scale="standard", model="linear", device="cpu",
                    epochs=3 if trays else 32, patience=8, batch=64, seed=42, learning_rate=.025, hidden=24,
                    search=False, repeats=1, budget_seconds=30 if trays else 120)

    def new_run(self, config, *, reviewed=None):
        check(config["dataset"]==self.dataset_id, "数据已变更，请重新检查。", "Data changed. Review again.")
        project = Project(self.path)
        if reviewed is not None:
            check(self.dataset_id not in project.meta["holdouts"],
                  "留出集已使用。请保留原报告，另用独立组建项目。","Holdout already used. Use fresh groups.")
        self.meta["holdouts"] = project.meta["holdouts"]
        run = local_file(self.runs, new_id())
        run.mkdir()
        save(run/"config.json",config)
        if reviewed is not None:
            save(run/"reviewed.json",reviewed)
        self.meta.update(config=config, latest=run.name)
        self.save()
        return run

    def run(self, name=None):
        return local_file(self.runs, name or self.meta["latest"])
