"""Versioned built-ins. Data files cannot register import paths or execute extensions."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Callable, Protocol, Any
from pathlib import Path
from . import ROOT
from .common import check, read_json

class DatasetAdapter(Protocol):
    def __call__(self, path: Path, header_line: int, sheet: int) -> Any: ...
class FeatureExtractor(Protocol):
    def __call__(self, folder: Path, allowed: list[str], rows: list, file_field: str, index_field: str) -> list: ...
class ModelAdapter(Protocol):
    def __call__(self, spec: dict) -> Any: ...
class Trainer(Protocol):
    def __call__(self, project, run: Path, emit: Callable) -> dict: ...
class Evaluator(Protocol):
    def __call__(self, y, predictions, labels: list[str]) -> dict: ...
class Exporter(Protocol):
    def __call__(self, project, run: Path, emit: Callable) -> dict: ...

KINDS = ("DatasetAdapter","FeatureExtractor","ModelAdapter","Trainer","Evaluator","Exporter")


@dataclass(frozen=True)
class Entry:
    kind: str
    key: str
    version: int
    invoke: Callable
    input: str
    output: str
    units: str
    missing: str


class Registry:
    def __init__(self):
        self.entries = {}

    def register(self, entry):
        key = (entry.kind,entry.key,entry.version)
        if entry.kind not in KINDS or entry.version<1 or key in self.entries or not callable(entry.invoke):
            raise ValueError(f"Invalid or duplicate protocol {key}")
        self.entries[key] = entry

    def get(self, kind, key, version=1):
        entry = self.entries.get((kind,key,version))
        check(entry is not None,"接口版本不匹配。", "Unsupported adapter or protocol version.")
        return entry.invoke

    def describe(self):
        return [{k:v for k,v in vars(e).items() if k!="invoke"} for e in self.entries.values()]


def validate(name,obj):
    try:
        from jsonschema import Draft202012Validator
    except ModuleNotFoundError as error:
        if error.name!="jsonschema":raise
        from .core_schema import validate_local
        return validate_local(read_json(ROOT/"schemas"/f"{name}.schema.json"),obj)
    validator = Draft202012Validator(read_json(ROOT/"schemas"/f"{name}.schema.json"))
    err = next(validator.iter_errors(obj),None)
    if err:
        field = ".".join(map(str,err.absolute_path)) or name
        raise ValueError(f"请核对参数 / Check setting: {field} ({err.validator})")


def _model(spec):
    from .models import build
    return build(spec)


def _train(*args):
    from .training import train
    return train(*args)


def _export(*args):
    from .exporting import export
    return export(*args)


def _evaluate(*args):
    from .metrics import metrics
    return metrics(*args)


def _register():
    from .tables import read_table
    from .media import extract_index
    r = Registry()
    for kind,key,fn,source,dest,unit,missing in [
        ("DatasetAdapter","records",read_table,"local table","rows[N,F]","explicit per field","retain null"),
        ("FeatureExtractor","frame",extract_index,"local file + index[N]","RGB, contrast, edge[N,5]","1","reject invalid indices"),
        ("ModelAdapter","torch",_model,"float32[N,W,2F]","float32[N,K]","standardized + mask","input mask"),
        ("Trainer","cpu-first",_train,"isolated rows[N,F]","checkpoint","per manifest","skip unknown labels"),
        ("Evaluator","holdout",_evaluate,"y[N], scores[N,K]","metrics","label or target unit","no imputation"),
        ("Exporter","safe",_export,"selected run","safetensors + ONNX","see preprocessing","mask required"),
    ]:
        r.register(Entry(kind,key,1,fn,source,dest,unit,missing))
    return r

registry = _register()
