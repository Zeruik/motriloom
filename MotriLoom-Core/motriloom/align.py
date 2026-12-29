"""Explicit roles, strict group boundaries and past-only joins on observation clocks."""
from __future__ import annotations

from heapq import heappush, heappop
from collections import defaultdict
from dataclasses import dataclass
from statistics import median
import math

from .common import Problem, check, identity, missing, number
from .demo import ORIGIN
from .media import RGB
from .registry import registry
from .tables import BRACKET, UNITS, candidates, clock_header, clock_basis, stamp, unit_of


@dataclass
class Point:
    time: float
    group: tuple
    sample: int
    inputs: list
    label: object
    matched: int | None
    age_ms: float | None
    block: int = 0


def key(row,mapping):
    parts = []
    for kind in ("person","session","experiment"):
        field = mapping[kind]
        v = row.get(field) if field else ""
        check(not field or (not missing(v) and len(str(v))<=120),
              "分组列有空值或过长的标识，请补正来源。", "Check blank or invalid group identifiers.")
        parts.append(str(v).strip())
    return tuple(parts)


def clock_columns(source, mapping, first=None):
    fields = set(source.fields)
    roles = ("time","person","session","experiment")
    required = [mapping[k] for k in roles if mapping[k]]
    check(mapping["time"] in fields and mapping["time_unit"],
          f"请选择 {source.name} 的时间列和单位。", f"Select the clock and unit for {source.name}.")
    check(len(set(required))==len(required) and set(required)<=fields,
          "时间、人员、会话和实验组应分别指定不同的列。", "Select distinct time and group columns.")
    check(clock_header(mapping["time"])[0] not in ("receipt","visible"),
          "采集时间不能用接收或可用时间代替。","Select capture time, not receipt or readiness.")
    if clock_basis(mapping)=="receipt_proxy":
        check(not candidates(fields, "visible"),
              "另有可见时间列，请核对实际处理完成时刻。不要用接收时间替代。",
              "Use the feature-ready column instead of receipt time.")
    for field in (mapping["time"], mapping.get("visible")):
        if not field:
            continue
        role, units = clock_header(field)
        check(len(set(units)) <= 1,
              f"{field} 标有冲突的单位。请核对原始说明，在副本上修正。",
              f"Conflicting clock units in {field}. Check the source and correct a copy.")
        declared = units[0] if role and units else unit_of(field)
        if role and units or declared in ("s","ms","µs","ns"):
            check(declared == mapping["time_unit"],
                  f"{field} 表头标注为 {declared}，所选为 {mapping['time_unit']}。请核对说明，在副本中统一单位。",
                  f"Check clock units. The header specifies {declared} for {field}. Use the same clock units.")
    if first is not None:
        check(all(bool(mapping[k])==bool(first[k]) for k in roles[1:]),
              "两张表需要相同的分组维度，防止记录错配。", "Use matching grouping dimensions in both tables.")
        check(mapping["file"]!=first["file"], "请选择另一张辅助表。", "Select a different secondary table.")
    if mapping.get("visible"):
        check(mapping["visible"] in fields,"请核对可见时间。","Check visibility column.")
        field=mapping["visible"]
        check(field not in required,
              "可见时间须独立于采集、分组与目标列。","Choose a distinct visibility column.")
        required.append(field)
    return required


def verify_roles(source, mapping, config, secondary=False):
    fields = set(source.fields)
    required = clock_columns(source, mapping, config["primary"] if secondary else None)
    if secondary:
        if mapping["media_file"]:
            check(mapping["media_file"] in fields and (not mapping["frame_index"] or mapping["frame_index"] in fields),
                  "请核对媒体名和帧号列。", "Check the media and frame columns.")
            check(not set(RGB)&fields, "提取的帧特征与已有字段重名。", "Frame feature names already exist.")
            check(not mapping.get("visible") or mapping["visible"] not in (mapping["media_file"], mapping["frame_index"]),
                  "可见时间不能用媒体名或帧号。", "Select a visibility field distinct from media and frame columns.")
            required.extend([mapping["media_file"],mapping["frame_index"]])
        check(mapping["features"] or mapping["media_file"], "请选辅助特征或关闭辅助表。",
              "Choose additional features or disable the secondary table.")
    else:
        check(mapping[config["group"]], "请选择人员、会话或实验组标识。", "Choose an isolation key.")
        check(config["target"] in fields and config["target"] not in required,
              "请选择单独的观测目标或分类标签。", "Choose a separate observation target or classification label.")
    inputs = set(mapping["features"])
    identifiers = {f for role in ("person","session","experiment") for f in candidates(fields,role)}
    chosen = inputs if secondary else inputs | {config["target"]}
    check(not identifiers.intersection(chosen),
          "标识列不能作为输入或目标。请改选观测列。","Keep identifiers out of inputs and targets.")
    for field in chosen:
        # Two explicit declarations for one column, not different units on separate sensors.
        suffix = BRACKET.search(field)
        outer = unit_of(field)
        inner = unit_of(field[:suffix.start()].rstrip()) if suffix else ""
        known = set(UNITS.values())
        assigned = mapping["units"].get(field,"")
        check(not (inner in known and outer in known and inner != outer) and
              not (outer in known and assigned in known and assigned != outer),
              f"{field} 单位冲突。请查说明并在副本中统一数值和单位。",
              f"Conflicting sensor units for {field}. Reconcile values and units in a copy.")
    clocks = set(candidates(fields,"visible")+candidates(fields,"receipt"))
    check(not inputs.intersection(clocks) and (secondary or config["target"] not in clocks),
          "接收和可用时刻只用于核对时间，不能作观测输入或目标。",
          "Keep receipt and readiness clocks out of features and targets.")
    check(inputs<=fields and not inputs.intersection(required), "输入不能包含时间或分组标识。",
          "Remove clocks and group identifiers from the inputs.")
    if config["task"]=="classification" or secondary:
        check(config["target"] not in inputs, "标签不能同时作为输入。", "Remove the target from input features.")
    for f in inputs:
        check(source.stats()[f]["numeric"]>0, f"输入 {f} 没有有效数字。", f"Input {f} has no numeric values.")


def index_rows(rows, mapping):
    groups = defaultdict(list)
    visible = mapping.get("visible")
    unit = mapping["time_unit"]
    for i,row in enumerate(rows,1):
        t = stamp(row.get(mapping["time"]),unit)
        if t is None or not math.isfinite(t) or abs(t)>=10**12:
            raise Problem(f"第 {i} 条记录时间无效，请检查时间列、单位或时区。",
                          f"Check clock, unit or timezone at record {i}.")
        if visible and not missing(row.get(visible)):
            v = stamp(row[visible],unit)
            if v is None or not math.isfinite(v) or abs(v)>=10**12:
                raise Problem(f"第 {i} 条可见时间无效，请核对可见列或单位。",
                              f"Check visibility column or unit at record {i}.")
            if v < t:
                raise Problem(f"第 {i} 条可见时间早于采集，请核对两列和单位。",
                              f"Visibility precedes capture at record {i}. Check both clocks.")
        try:
            group = key(row,mapping)
        except Problem as error:
            raise Problem(f"第 {i} 条记录 · {error.zh}", f"Record {i} · {error.en}") from error
        groups[group].append((t,i,row))
    for seq in groups.values():
        seq.sort(key=lambda x:x[0])
        for j in range(1, len(seq)):
            if seq[j][0] == seq[j-1][0]:
                a, b = seq[j-1][1], seq[j][1]
                raise Problem(f"第 {a}、{b} 条组内时间重复，请核对时间、会话和实验组。",
                              f"Duplicate clock at records {a} and {b}. Check session and experiment.")
    return groups


def split_groups(groups, level, membership=None):
    """Connected components keep a person together even when experiments span subjects."""
    parent = {g:g for g in groups}
    owners = {}
    def find(g):
        while parent[g]!=g:
            parent[g]=parent[parent[g]]
            g=parent[g]
        return g
    for g in groups:
        person,session,experiment = g
        ids = []
        if person:
            ids.append(("person",person))
        if session:
            ids.append(("session",person,session))
        if level=="experiment":
            ids.append(("experiment",experiment))
        check(ids, "分组标识为空。","Missing isolation key.")
        for uid in ids:
            root = owners.setdefault(uid,g)
            parent[find(g)] = find(root)
    components = defaultdict(list)
    for g in groups:
        components[find(g)].append(g)
    order = sorted(components,key=lambda root:identity(["split-v1",sorted(components[root])]))
    n = len(order)
    check(n>=3, f"只有 {n} 个独立分组。训练、验证和测试至少需要 3 个，请增加记录。",
          f"Found {n} independent groups. Add records to reach at least three groups.")
    nval = max(1,round(.2*n))
    ntest = max(1,round(.2*n))
    names = ["train"]*(n-nval-ntest)+["validation"]*nval+["test"]*ntest
    parts = {g:name for root,name in zip(order,names) for g in components[root]}
    for uid, g in owners.items():
        assert parts[g]==parts[find(g)]
    if membership is not None and n <= 256:
        membership.update((g,j) for j,root in enumerate(order) for g in components[root])
    return parts,n


def field_rows(src, mapping, stream):
    return [dict(stream=stream, field=f, unit=mapping["units"].get(f,unit_of(f)) or "unknown")
            for f in mapping["features"]]


def visible_index(sequence, mapping, stats, *, include_latest=False):
    offset=mapping.get("offset_ms",0)/1000
    field=mapping.get("visible","")
    pending=[]
    last=-1
    cursor=0
    def at(now):
        nonlocal last,cursor
        while cursor<len(sequence) and sequence[cursor][0]+offset<=now:
            t,_,row=sequence[cursor]
            v=stamp(row.get(field),mapping["time_unit"]) if field else t
            stats["considered"]=stats.get("considered",0)+1
            if not field or v is None:
                stats["unknown"]+=1
                stats["visual_unknown"]=stats.get("visual_unknown",0)+1
            if v is not None:
                check(v>=t,"可见时间早于采集时间。","Visibility precedes capture.")
                if v+offset>now:
                    stats["late"]+=1
                    stats["visual_late"]=stats.get("visual_late",0)+1
                heappush(pending,(v+offset,cursor))
            cursor+=1
        while pending and pending[0][0]<=now:
            last=max(last,heappop(pending)[1])
        return (last,cursor-1) if include_latest else last
    return at


def check_subject_overlap(source, mapping, seqs, parts):
    # A second subject header may expose a missed identity across sessions.
    for field in candidates(source.fields,"person"):
        if field == mapping["person"]:
            continue
        seen = {}
        for group, rows in seqs.items():
            if group not in parts:
                continue
            for _, _, row in rows:
                value = row.get(field)
                if missing(value):
                    continue
                owner = seen.setdefault(str(value).strip(),parts[group])
                check(owner == parts[group],
                      f"人员候选列 {field} 有标识跨集合。请回第 2 步核对人员列，勿将会话当独立对象。",
                      f"Possible subject overlap in {field}. Verify person mapping in step 2.")


def align(project, config, *, membership=None):
    primary, aux = config["primary"],config["secondary"]
    source = project.table(primary["file"],config["options"])
    verify_roles(source,primary,config)
    seqs = index_rows(source.rows,primary)
    parts,n_independent = split_groups(seqs,config["group"],membership)
    check_subject_overlap(source,primary,seqs,parts)
    cols = field_rows(source,primary,"primary")
    raw_features = list(primary["features"])
    extra, second, mapped = [],{},None
    media = bool(aux and aux["media_file"])
    if aux:
        mapped = project.table(aux["file"],config["options"])
        verify_roles(mapped,aux,config,True)
        extra = list(aux["features"])
        cols += field_rows(mapped,aux,"secondary")
        rows = mapped.rows
        if media:
            rows = registry.get("FeatureExtractor","frame")(project.raw,project.media,rows,
                                                          aux["media_file"],aux["frame_index"])
            extra += list(RGB)
            cols += [dict(stream="frame",field=f,unit="1") for f in RGB]
        second = index_rows(rows,aux)
        check_subject_overlap(mapped,aux,second,parts)
        check(set(seqs)&set(second),"两张表没有共同分组，请检查标识。","Check group IDs. The tables have no matching groups.")
    check(0<len(cols)<=96,"请选 1 至 96 个输入特征。","Choose 1–96 input features.")
    if config["model"]=="fusion":
        check(extra and raw_features,"融合模型需要两个来源的特征。","Fusion needs inputs from both sources.")
    mixed = {str(r.get("source","")).upper()==ORIGIN for tab in (source,mapped) if tab for r in tab.rows if "source" in r}
    if project.synthetic:
        check(mixed=={True},"教学来源标记不一致。","Inconsistent teaching data marker.")
    check(len(mixed)<=1, "合成与其他记录不可混用。", "Keep synthetic and other records separate.")
    stats = dict(late=0,unknown=0,raw_rows=len(source.rows), independent_groups=n_independent, sequences=len(seqs), matched=0,
                 unmatched=0, discarded_sampling=0, gap_breaks=0, invalid_steps=0, unlabelled=0,
                 dropped_targets=0, missing_values=0, max_age_ms=0., unused_secondary_groups=len(set(second)-set(seqs)),
                 origin="synthetic" if project.synthetic else "declared-synthetic" if True in mixed else "unclassified",
                 time_profiles={}, periods_ms=[], columns={})
    for src,mp,tag in [(source,primary,"primary"),(mapped,aux,"secondary")]:
        if src:
            stats["time_profiles"][tag]=src.time_profile(mp["time"],mp["time_unit"],mp["person"],mp["session"],mp["experiment"])
            stats["columns"][tag]=src.stats()
    groups = {}
    if aux:
        # Mutually exclusive outcomes per raw primary timestamp, before sampling.
        pairing = dict(current=0, previous=0, no_capture=0, expired=0,
                       awaiting_ready=0, unknown_ready=0)
        stats["pairing"] = pairing
    for group, sequence in sorted(seqs.items()):
        points, block = [],0
        secondary = second.get(group,[])
        times = [s[0]+aux["offset_ms"]/1000 for s in secondary]
        dt = [b[0]-a[0] for a,b in zip(sequence,sequence[1:])]
        typical = median(dt) if dt else 0.
        stats["periods_ms"].append(round(1000*typical,6))
        max_gap = config["max_gap_ms"]/1000 if config["max_gap_ms"] else 2.5*typical
        lookup=visible_index(secondary,aux,stats,include_latest=True) if aux else None
        prev, retained = None,None
        for t,i,row in sequence:
            if prev is not None and t-prev>max_gap+1e-8:
                stats["gap_breaks"]+=1
                block+=1
                retained=None
            prev=t
            features = [number(row.get(f)) for f in raw_features]
            visible=primary.get("visible","")
            ready=stamp(row.get(visible),primary["time_unit"]) if visible else t
            if not visible or ready is None:
                stats["unknown"]+=1
            if ready is not None:
                check(ready>=t,"可见时间早于采集时间。","Visibility precedes capture.")
            if ready is None or ready>t:
                stats["late"]+=int(ready is not None)
                features=[None]*len(features)
            match,age = None,None
            if aux:
                j, latest = lookup(t)
                if j>=0 and 0 <= (t-times[j])*1000 <= aux["max_age_ms"]+1e-6:
                    age = max(0.,(t-times[j])*1000)
                    _,match,other=secondary[j]
                    features.extend(number(other.get(f)) for f in extra)
                    pairing["current" if j==latest else "previous"]+=1
                    stats["matched"]+=1
                    stats["max_age_ms"]=max(stats["max_age_ms"],round(age,6))
                else:
                    if latest < 0:
                        reason = "no_capture"
                    elif (t-times[latest])*1000 > aux["max_age_ms"]+1e-6:
                        reason = "expired"
                    elif aux.get("visible") and missing(secondary[latest][2].get(aux["visible"])):
                        reason = "unknown_ready"
                    else:
                        reason = "awaiting_ready"
                    pairing[reason]+=1
                    stats["unmatched"]+=1
                    features.extend([None]*len(extra))
            label=row.get(config["target"])
            if config["task"]=="forecast":
                label=number(label)
            else:
                label=None if missing(label) else str(label).strip()
            if label is None:
                stats["unlabelled"]+=1
            n_missing=features.count(None)
            stats["missing_values"]+=n_missing
            if n_missing==len(cols) or (n_missing and config["missing"]=="drop"):
                stats["invalid_steps"]+=1
                block+=1
                retained=None
                continue
            if retained is not None and (t-retained)*1000+1e-5 < config["sample_ms"]:
                stats["discarded_sampling"]+=1
                continue
            retained=t
            points.append(Point(t,group,i,features,label,match,age,block))
        groups[group]=points
    if aux:
        stats["unqueried"]=len(mapped.rows)-stats.get("considered",0)
        check(stats["matched"], "没有可配对的视觉记录。请核对可用时间空值、分组、帧龄和时钟单位。",
              "No secondary observations matched. Check missing ready times, groups, age and clock units.")
    return groups, parts, cols, stats
