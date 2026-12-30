#!/usr/bin/env python3
"""Validate the Open Housing Operating Model and build its outputs.

Usage:
  python scripts/build.py            # validate, then write dist/, site/ and refresh README numbers
  python scripts/build.py --check    # validate only (used on pull requests)

Needs Python 3.9+ and PyYAML (pip install pyyaml).

The model has two views of the same organisation:
  - Services (model/services.yaml): the outside-in view, as residents and colleagues see it.
    Service > Request (tagged with an interaction pattern).
  - Operating model (model/function-areas/*.yaml): the inside-out view of how the work is done.
    Domain > Function area > Function > Activity.
Requests link to the functions or activities they rely on through `uses`.

Optional layers (layers/<id>/layer.yaml) add a point of view about activities, such as AI impact,
without changing the model. They are validated against the model and published separately.
"""
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import yaml
from datetime import date

ROOT = Path(__file__).resolve().parent.parent
MODEL = ROOT / "model"
DIST = ROOT / "dist"
LAYERS = ROOT / "layers"
SITE = ROOT / "site"
SLUG = "open-housing-operating-model"

AREA_KEYS = {"code", "name", "domain", "description", "functions", "notes", "references"}
FUNCTION_KEYS = {"code", "name", "description", "activities", "notes", "references", "specialist"}
ACTIVITY_KEYS = {"code", "name", "description", "notes", "references", "aliases"}
SERVICE_KEYS = {"code", "name", "group", "users", "goal", "description", "requests", "notes", "references", "specialist"}
REQUEST_KEYS = {"code", "name", "pattern", "uses", "description", "notes", "aliases", "specialist"}

errors, warnings = [], []


def err(where, msg):
    errors.append(f"{where}: {msg}")


def warn(where, msg):
    warnings.append(f"{where}: {msg}")


def load(path):
    try:
        with open(path, encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
    except yaml.YAMLError as e:
        err(path.name, f"is not valid YAML ({e})")
        return {}


def check_name(where, name):
    if not isinstance(name, str) or not name.strip():
        err(where, "needs a name")
        return
    if name != name.strip() or "  " in name:
        err(where, f"name has extra spaces: '{name}'")
    if len(name) > 90:
        warn(where, f"name is long ({len(name)} characters); aim for under 90")
    if name.endswith("."):
        warn(where, "name should not end with a full stop")


def num_key(code):
    return [int(p) for p in re.findall(r"\d+", str(code))]


def load_operating_model(domain_ids, retired, seen):
    areas = []
    files = sorted((MODEL / "function-areas").glob("*.yaml"))
    if not files:
        err("model/function-areas", "no function area files found")
    for path in files:
        a = load(path)
        if not a:
            continue
        w = path.name
        if "services" in a and "functions" not in a:
            err(w, "the 'services' key is now called 'functions' (see CHANGELOG 0.2.0)")
        for k in set(a) - AREA_KEYS - {"services"}:
            err(w, f"unknown field '{k}' (allowed: {', '.join(sorted(AREA_KEYS))})")
        code = str(a.get("code", ""))
        if not re.fullmatch(r"\d{2}", code):
            err(w, f"function area code '{code}' must be two digits, e.g. \"07\"")
        if not path.name.startswith(code + "-"):
            err(w, f"file name should start with the area code '{code}-'")
        check_name(w, a.get("name"))
        if a.get("domain") not in domain_ids:
            err(w, f"domain '{a.get('domain')}' is not in domains.yaml ({', '.join(domain_ids)})")
        functions = a.get("functions") or []
        if not functions:
            err(w, "has no functions")
        names = set()
        for f in functions:
            fc = str(f.get("code", ""))
            fw = f"{w} › {fc or '?'}"
            for k in set(f) - FUNCTION_KEYS:
                err(fw, f"unknown field '{k}'")
            if not re.fullmatch(rf"{code}\.\d+", fc):
                err(fw, f"function code must look like {code}.N")
            check_name(fw, f.get("name"))
            if f.get("name") in names:
                err(fw, f"duplicate function name '{f.get('name')}' in this area")
            names.add(f.get("name"))
            acts = f.get("activities") or []
            if not acts:
                err(fw, "has no activities")
            anames = set()
            for x in acts:
                xc = str(x.get("code", ""))
                xw = f"{w} › {xc or '?'}"
                for k in set(x) - ACTIVITY_KEYS:
                    err(xw, f"unknown field '{k}'")
                if not re.fullmatch(rf"{re.escape(fc)}\.\d+", xc):
                    err(xw, f"activity code must look like {fc}.N")
                check_name(xw, x.get("name"))
                if x.get("name") in anames:
                    err(xw, f"duplicate activity name '{x.get('name')}' in this function")
                anames.add(x.get("name"))
        codes = [code] + [str(f.get("code")) for f in functions] + \
                [str(x.get("code")) for f in functions for x in (f.get("activities") or [])]
        for c in codes:
            if c in seen:
                err(w, f"code {c} is already used in {seen[c]}")
            seen[c] = w
            if c in retired:
                err(w, f"code {c} has been retired and must not be reused")
        areas.append(a)
    areas.sort(key=lambda a: num_key(a["code"]))
    for a in areas:
        a["functions"].sort(key=lambda f: num_key(f["code"]))
        for f in a["functions"]:
            f["activities"].sort(key=lambda x: num_key(x["code"]))
    return areas


def load_services(fn_index, act_index, retired, seen):
    doc = load(MODEL / "services.yaml")
    w = "services.yaml"
    patterns = doc.get("patterns") or []
    users = doc.get("users") or []
    groups = doc.get("groups") or []
    services = doc.get("services") or []
    pids, uids, gids = {p["id"] for p in patterns}, {u["id"] for u in users}, {g["id"] for g in groups}
    for s in services:
        sc = str(s.get("code", ""))
        sw = f"{w} › {sc or '?'}"
        for k in set(s) - SERVICE_KEYS:
            err(sw, f"unknown field '{k}'")
        if not re.fullmatch(r"S\d{2,3}", sc):
            err(sw, "service code must look like S01")
        check_name(sw, s.get("name"))
        if s.get("group") not in gids:
            err(sw, f"group '{s.get('group')}' is not listed under groups")
        for u in s.get("users") or []:
            if u not in uids:
                err(sw, f"user '{u}' is not listed under users")
        if not s.get("users"):
            err(sw, "needs at least one user")
        reqs = s.get("requests") or []
        if not reqs:
            err(sw, "has no requests")
        for r in reqs:
            rc = str(r.get("code", ""))
            rw = f"{w} › {rc or '?'}"
            for k in set(r) - REQUEST_KEYS:
                err(rw, f"unknown field '{k}'")
            if not re.fullmatch(rf"{re.escape(sc)}\.\d+", rc):
                err(rw, f"request code must look like {sc}.N")
            check_name(rw, r.get("name"))
            if r.get("pattern") not in pids:
                err(rw, f"pattern '{r.get('pattern')}' must be one of: {', '.join(sorted(pids))}")
            uses = [str(u) for u in (r.get("uses") or [])]
            if not uses:
                err(rw, "needs at least one function or activity code in 'uses'")
            for u in uses:
                if u not in fn_index and u not in act_index:
                    err(rw, f"uses '{u}', which is not a function or activity code")
            r["uses"] = uses
        for c in [sc] + [str(r.get("code")) for r in reqs]:
            if c in seen:
                err(w, f"code {c} is already used in {seen[c]}")
            seen[c] = w
            if c in retired:
                err(w, f"code {c} has been retired and must not be reused")
    services.sort(key=lambda s: num_key(s["code"]))
    return {"patterns": patterns, "users": users, "groups": groups, "services": services}


OBL_TYPES = {"act": "law", "regulations": "law", "standard": "standard", "code": "code"}
OBL_STATUS = {"in-force", "partly-in-force", "not-yet-in-force"}
AS_OF = date.today()


def parse_when(v):
    """YYYY, YYYY-MM or YYYY-MM-DD -> date (YYYY means 1 July, YYYY-MM the 1st of the month)."""
    m = re.fullmatch(r"(\d{4})(?:-(\d{2}))?(?:-(\d{2}))?", str(v or ""))
    if not m:
        return None
    y, mo, d = int(m.group(1)), m.group(2), m.group(3)
    return date(y, int(mo) if mo else 7, int(d) if d else 1)


def load_register_layer(ly, w, folder, fn_index, act_index):
    """A register layer: obligations plus links to functions/activities. Lenses are derived, not hand-edited."""
    reg = load(folder / str(ly.get("register", "register.yaml"))).get("obligations") or []
    ids = {}
    for i, o in enumerate(reg):
        ow = f"{w}/register.yaml › {o.get('id', '?')}"
        if not o.get("id") or not o.get("name"):
            err(ow, "each obligation needs an id and a name")
            continue
        if o["id"] in ids:
            err(ow, "duplicate obligation id")
        ids[o["id"]] = i
        if o.get("type") not in OBL_TYPES:
            err(ow, f"type must be one of: {', '.join(OBL_TYPES)}")
        if o.get("status") not in OBL_STATUS:
            err(ow, f"status must be one of: {', '.join(sorted(OBL_STATUS))}")
        for c in o.get("changes") or []:
            if not parse_when(c.get("date")):
                err(ow, f"change date '{c.get('date')}' must be YYYY, YYYY-MM or YYYY-MM-DD")
            if c.get("certainty") not in ("confirmed", "expected"):
                err(ow, "change certainty must be 'confirmed' or 'expected'")
        if not o.get("last_checked"):
            warn(ow, "has no last_checked date")
        watch = o.get("watch")
        if watch is not None and (not isinstance(watch, list)
                                  or not all(isinstance(u, str) and u.startswith("https://") for u in watch)):
            err(ow, "watch must be a list of https:// links")
    links = defaultdict(lambda: {"requires": set(), "shapes": set()})
    raw = []  # the links as written, at function or activity level
    lpath = folder / str(ly.get("links", "links.csv"))
    if not lpath.is_file():
        err(w, f"links file '{lpath.name}' not found")
        return None
    with open(lpath, newline="", encoding="utf-8") as f:
        for i, row in enumerate(csv.DictReader(f), start=2):
            rw = f"{w}/{lpath.name} line {i}"
            code, ob, rel = (row.get("code") or "").strip(), (row.get("obligation") or "").strip(), (row.get("relation") or "").strip()
            if ob not in ids:
                err(rw, f"obligation '{ob}' is not in the register")
                continue
            if rel not in ("requires", "shapes"):
                err(rw, "relation must be 'requires' or 'shapes'")
                continue
            if code in fn_index:
                targets = [x["code"] for x in fn_index[code][1]["activities"]]
            elif code in act_index:
                targets = [code]
            else:
                err(rw, f"'{code}' is not a function or activity code in the model")
                continue
            raw.append((code, ob, rel))
            for t in targets:
                links[t][rel].add(ob)
    ly["_raw_links"] = raw
    rank = {"law": 0, "standard": 1, "code": 2}
    values = {}
    for code in act_index:
        lk = links.get(code, {"requires": set(), "shapes": set()})
        req_kinds = [OBL_TYPES[reg[ids[o]]["type"]] for o in lk["requires"]]
        basis = min(req_kinds, key=lambda k: rank[k]) if req_kinds else "none"
        soonest = None
        for o in lk["requires"] | lk["shapes"]:
            for c in reg[ids[o]].get("changes") or []:
                d = parse_when(c.get("date"))
                if d and d >= AS_OF and (soonest is None or d < soonest):
                    soonest = d
        if soonest is None:
            changing = "stable"
        else:
            months = (soonest.year - AS_OF.year) * 12 + soonest.month - AS_OF.month
            changing = "next-12" if months <= 12 else "1-3y" if months <= 36 else "later"
        values[code] = {"basis": basis, "changing": changing}
    ly["_register"] = reg
    ly["_reg_ids"] = ids
    ly["_links"] = {c: {k: sorted(v) for k, v in d.items()} for c, d in links.items()}
    ly["as_of"] = AS_OF.isoformat()
    return values


TSM_THEMES = ["repairs", "safety", "engagement", "complaints", "neighbourhood"]


def load_results(rel_dir):
    """Landlord results for a measures layer, packed small for the atlas. None if there are none yet."""
    folder = ROOT / rel_dir
    years = sorted(p.stem for p in folder.glob("*.csv") if re.fullmatch(r"20\d\d-\d\d", p.stem)) if folder.is_dir() else []
    if not years:
        return None
    ten = {"LCRA": "R", "Combined": "R", "LCHO": "O", "All": "A"}
    rows = {y: list(csv.DictReader(open(folder / f"{y}.csv", encoding="utf-8"))) for y in years}
    info = {}
    for y in years:  # landlord details: the latest year wins
        lf = folder / f"{y}-landlords.csv"
        if lf.exists():
            for r in csv.DictReader(open(lf, encoding="utf-8")):
                if r["provider_code"]:
                    info[r["provider_code"]] = r
    names = {}
    for y in years:
        for r in rows[y]:
            names[r["provider_code"]] = r["provider_name"]
    codes = sorted(names, key=lambda c: names[c].lower())
    pos = {c: i for i, c in enumerate(codes)}
    keys = sorted({r["measure"] + (f".{r['part']}" if r["part"] else "") for y in years for r in rows[y]})
    kpos = {k: i for i, k in enumerate(keys)}
    vals = {}
    for y in years:
        grid = {t: [[None] * len(codes) for _ in keys] for t in "ROA"}
        for r in rows[y]:
            if r["value"] == "":
                continue
            k = r["measure"] + (f".{r['part']}" if r["part"] else "")
            t = ten.get(r["tenure"], "A")
            g = grid[t][kpos[k]]
            if t == "R" and r["tenure"] == "Combined" and g[pos[r["provider_code"]]] is not None:
                continue  # a landlord's separate tenant figure wins over a combined one
            g[pos[r["provider_code"]]] = float(r["value"])
        vals[y] = {t: [col if any(v is not None for v in col) else 0 for col in grid[t]] for t in "ROA"}
    land = []
    for c in codes:
        i = info.get(c, {})
        land.append([c, names[c], i.get("provider_type", ""), i.get("group_size", ""), i.get("region", ""), i.get("publication_url", "")])
    # Where the figures come from, for anyone using this file outside the atlas
    src = json.load(open(folder / "sources.json", encoding="utf-8")) if (folder / "sources.json").exists() else []
    pages = {}
    for s in src:
        pages.setdefault(s["year"], {"year": s["year"], "page": s["page"], "updated": s["updated"]})
    source = {
        "publisher": "Regulator of Social Housing",
        "licence": "Open Government Licence v3.0",
        "licence_url": "https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/",
        "years": [pages[y] for y in years if y in pages],
    }
    # What each key and tenure means, for anyone using this file outside the atlas
    parts = {}
    for y in years:
        for r in rows[y]:
            k = r["measure"] + (f".{r['part']}" if r["part"] else "")
            parts.setdefault(k, {"measure": r["measure"], "part": r["part_name"], "unit": r["unit"]})
    tenures = {
        "R": "Low-cost rental (LCRA), or the landlord's combined figure if it gave no separate one",
        "O": "Low-cost home ownership (LCHO)",
        "A": "The landlord as a whole (all tenures)",
    }
    return {"years": years, "L": land, "k": keys, "v": vals, "source": source,
            "parts": [parts[k] for k in keys], "tenures": tenures,
            "landlord_fields": ["provider_code", "provider_name", "provider_type", "group_size", "region", "publication_url"]}


WORSE = ("lower", "higher", "unclear")


def load_questions(path, w, ids):
    """Questions to ask your own data, per measure: 4 to 6 each, every one saying what data it needs."""
    if not path.is_file():
        err(w, "not found: every measure needs questions for the Where to look page")
        return None
    doc = load(path)
    status, by = doc.get("status"), str(doc.get("reviewed_by") or "").strip()
    if status not in ("draft", "reviewed"):
        err(w, "status must be 'draft' or 'reviewed'")
    if (status == "reviewed") != bool(by):
        err(w, "reviewed_by must name the reviewer when status is 'reviewed', and be empty while it's a draft")
    if status == "reviewed" and not parse_when(doc.get("reviewed_on")):
        err(w, "reviewed_on must be a date (YYYY-MM-DD) when status is 'reviewed'")
    qs = doc.get("questions") or {}
    for mid in qs:
        if mid not in ids:
            err(w, f"'{mid}' is not a measure in measures.yaml")
    out = {}
    for mid in ids:
        items = qs.get(mid) or []
        if not 4 <= len(items) <= 6:
            err(f"{w} › {mid}", f"has {len(items)} questions; each measure needs 4 to 6")
        for j, x in enumerate(items, start=1):
            if not isinstance(x, dict) or not str(x.get("q") or "").strip():
                err(f"{w} › {mid}", f"question {j} needs a q")
            elif not str(x.get("needs") or "").strip():
                err(f"{w} › {mid}", f"question {j} needs a 'needs': the data you'd need to answer it")
            elif set(x) - {"q", "needs"}:
                err(f"{w} › {mid}", f"question {j} has an unknown field: {', '.join(sorted(set(x) - {'q', 'needs'}))}")
        out[mid] = [[" ".join(str(x.get("q", "")).split()), " ".join(str(x.get("needs", "")).split())] for x in items if isinstance(x, dict)]
    return {"status": status, "reviewed_by": by, "reviewed_on": str(doc.get("reviewed_on") or ""), "q": out}


def load_measures_layer(ly, w, folder, fn_index, act_index):
    """A measures layer: performance measures plus links to the work that drives or influences them."""
    ms = load(folder / str(ly.get("measures", "measures.yaml"))).get("measures") or []
    ids = {}
    for i, m in enumerate(ms):
        mw = f"{w}/measures.yaml › {m.get('id', '?')}"
        if not m.get("id") or not m.get("name"):
            err(mw, "each measure needs an id and a name")
            continue
        if m["id"] in ids:
            err(mw, "duplicate measure id")
        ids[m["id"]] = i
        if m.get("kind") not in ("perception", "management"):
            err(mw, "kind must be 'perception' or 'management'")
        if m.get("theme") not in TSM_THEMES + ["overall"]:
            err(mw, f"theme must be one of: {', '.join(TSM_THEMES + ['overall'])}")
        if m.get("worse") not in WORSE:
            err(mw, f"worse must be one of: {', '.join(WORSE)} (which direction is worse)")
        if m.get("worse") == "unclear" and not m.get("worse_note"):
            err(mw, "a measure where higher isn't clearly better or worse needs a worse_note saying why")
        if not str(m.get("unit", "")).startswith("%") and "per " not in str(m.get("unit", "")):
            err(mw, "unit must be a percentage (starting with %) or a rate (such as per 1,000 homes), so falls can be worked out")
    falls = ly.get("falls") or {}
    for k in ("percent", "rate"):
        if not isinstance(falls.get(k), (int, float)) or falls[k] <= 0:
            err(f"{w}/layer.yaml", f"falls.{k} must be a positive number")
    links = defaultdict(lambda: {"drives": set(), "influences": set()})
    raw = []
    lpath = folder / str(ly.get("links", "links.csv"))
    if not lpath.is_file():
        err(w, f"links file '{lpath.name}' not found")
        return None
    with open(lpath, newline="", encoding="utf-8") as f:
        for i, row in enumerate(csv.DictReader(f), start=2):
            rw = f"{w}/{lpath.name} line {i}"
            code, mid, rel = (row.get("code") or "").strip(), (row.get("measure") or "").strip(), (row.get("relation") or "").strip()
            if mid not in ids:
                err(rw, f"measure '{mid}' is not in measures.yaml")
                continue
            if rel not in ("drives", "influences"):
                err(rw, "relation must be 'drives' or 'influences'")
                continue
            if code in fn_index:
                targets = [x["code"] for x in fn_index[code][1]["activities"]]
            elif code in act_index:
                targets = [code]
            else:
                err(rw, f"'{code}' is not a function or activity code in the model")
                continue
            if (code, mid) in {(c, m_) for c, m_, _ in raw}:
                err(rw, f"{code} is linked to {mid} more than once")
            raw.append((code, mid, rel))
            for t in targets:
                links[t][rel].add(mid)
    linked = {m_ for _, m_, _ in raw}
    for m in ms:  # overall measures reflect everything, so they're the only ones allowed no links
        if m.get("id") and m["id"] not in linked and m.get("theme") != "overall":
            err(f"{w}/measures.yaml › {m['id']}", "has no links in links.csv")
    ly["_raw_links"] = raw
    ly["_questions"] = load_questions(folder / str(ly.get("questions", "questions.yaml")), f"{w}/{ly.get('questions', 'questions.yaml')}", ids)
    values = {}
    for code in act_index:
        lk = links.get(code, {"drives": set(), "influences": set()})
        themes = {ms[ids[m]]["theme"] for m in lk["drives"]}
        theme = "none" if not themes else themes.pop() if len(themes) == 1 else "several"
        strength = "drives" if lk["drives"] else "influences" if lk["influences"] else "none"
        kinds = {ms[ids[m]]["kind"] for m in lk["drives"] | lk["influences"]}
        source = "none" if not kinds else "both" if len(kinds) == 2 else kinds.pop()
        values[code] = {"theme": theme, "strength": strength, "source": source}
    # Keep the register shape so the atlas and outputs can treat it like the regulation layer
    ly["_register"] = ms
    ly["_reg_ids"] = ids
    ly["_links"] = {c: {"requires": sorted(d["drives"]), "shapes": sorted(d["influences"])} for c, d in links.items()}
    ly["_rel_names"] = ["drives", "influences"]
    return values


def load_layers(act_index, fn_index=None):
    """Load optional activity layers. Each has layer.yaml (definitions) and a CSV keyed by activity code."""
    layers = []
    if not LAYERS.exists():
        return layers
    for ly_path in sorted(LAYERS.glob("*/layer.yaml")):
        ly = load(ly_path)
        w = f"layers/{ly_path.parent.name}"
        if not ly:
            continue
        fields = ly.get("fields") or {}
        if ly.get("applies_to") != "activities":
            err(w, "only layers that apply to 'activities' are supported")
            continue
        if not fields:
            err(w, "layer.yaml needs at least one field under 'fields'")
            continue
        allowed = {f: [str(v["id"]) for v in (fd.get("values") or [])] for f, fd in fields.items()}
        if ly.get("kind") in ("register", "measures"):
            loader = load_register_layer if ly.get("kind") == "register" else load_measures_layer
            values = loader(ly, w, ly_path.parent, fn_index or {}, act_index)
            if values is not None:
                layers.append({**ly, "_values": values})
            continue
        data_path = ly_path.parent / str(ly.get("data", ""))
        if not data_path.is_file():
            err(w, f"data file '{ly.get('data')}' not found")
            continue
        values, missing_cols = {}, []
        with open(data_path, newline="", encoding="utf-8") as f:
            rd = csv.DictReader(f)
            missing_cols = [c for c in ["code", *fields] if c not in (rd.fieldnames or [])]
            if missing_cols:
                err(w, f"{data_path.name} is missing columns: {', '.join(missing_cols)}")
                continue
            for i, row in enumerate(rd, start=2):
                code = (row.get("code") or "").strip()
                rw = f"{w}/{data_path.name} line {i}"
                if code not in act_index:
                    err(rw, f"'{code}' is not an activity code in the model")
                    continue
                if code in values:
                    err(rw, f"activity {code} appears more than once")
                    continue
                if row.get("activity") and row["activity"].strip() != act_index[code][2]["name"]:
                    warn(rw, f"activity name differs from the model ('{act_index[code][2]['name']}'); the model's name is used")
                rec = {}
                for fld, ok in allowed.items():
                    v = (row.get(fld) or "").strip()
                    if ok and v not in ok:
                        err(rw, f"{fld} '{v}' must be one of: {', '.join(ok)}")
                    rec[fld] = v
                values[code] = rec
        gaps = [c for c in act_index if c not in values]
        if gaps:
            warn(w, f"{len(gaps)} activities have no values in this layer yet (e.g. {', '.join(gaps[:5])})")
        layers.append({**{k: v for k, v in ly.items() if k != "data"}, "_values": values})
    return layers


def _ranks(xs):
    """Ranks from 1, with tied values sharing the average of their ranks."""
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    out, i = [0.0] * len(xs), 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for k in range(i, j + 1):
            out[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return out


def _pearson(a, b):
    n = len(a)
    ma, mb = sum(a) / n, sum(b) / n
    sab = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    saa, sbb = sum((x - ma) ** 2 for x in a), sum((y - mb) ** 2 for y in b)
    return sab / (saa * sbb) ** 0.5 if saa and sbb else None


CORR_MIN = 30  # fewer landlords than this with both results, and a correlation isn't shown


def tsm_correlations(ly):
    """How each measure moves with each other measure across landlords in the latest year (Spearman's rank correlation).
    Measures reported in parts use their first part (stage one complaints, non-emergency repairs, all ASB cases)."""
    res = ly.get("_results")
    if not res:
        return None
    year = res["years"][-1]
    v = res["v"][year]
    series, label = {}, {}
    for m in ly["_register"]:
        key = m["id"] if m["id"] in res["k"] else f"{m['id']}.1" if f"{m['id']}.1" in res["k"] else None
        if not key:
            continue
        ki = res["k"].index(key)
        col = v["R"][ki] or v["A"][ki]  # the tenants' figure if there is one, as in the atlas
        if col:
            series[m["id"]] = col
            part = res["parts"][ki]["part"]
            label[m["id"]] = f"{key} {part}".strip() if part else key
    pairs = []
    ids = list(series)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            both = [(x, y) for x, y in zip(series[a], series[b]) if x is not None and y is not None]
            if len(both) < CORR_MIN:
                continue
            r = _pearson(_ranks([x for x, _ in both]), _ranks([y for _, y in both]))
            if r is not None:
                pairs.append({"a": a, "b": b, "r": round(r, 3), "n": len(both)})
    return {
        "year": year,
        "method": "Spearman's rank correlation between two measures' results, across every landlord that published both, for the latest year",
        "caveat": "This shows which results tend to be high or low together across landlords. It doesn't show that one causes the other.",
        "minimum_landlords": CORR_MIN,
        "tenure": "The tenants' figure (low-cost rental, or combined if there's no separate one) where there is one; otherwise the landlord as a whole",
        "series": label,
        "source": res["source"],
        "pairs": pairs,
    }


def where_to_look_data(layers, svc, fn_index, info, corr):
    """Everything the Where to look page needs about each measure and the functions linked to it, worked out here so
    the page and anyone checking it get the same answer."""
    tsm = next((ly for ly in layers if ly.get("kind") == "measures"), None)
    if not tsm:
        return {}
    by_id = {ly["id"]: ly for ly in layers}
    fn_of = lambda c: c if c in fn_index else ".".join(c.split(".")[:2])
    order = {"drives": 0, "influences": 1}
    measures = {}
    for m in tsm["_register"]:
        ls = sorted([(c, r) for c, mid, r in tsm["_raw_links"] if mid == m["id"]], key=lambda x: (order[x[1]], num_key(x[0])))
        top = []
        if corr:
            rs = [(p["b"] if p["a"] == m["id"] else p["a"], p["r"], p["n"]) for p in corr["pairs"] if m["id"] in (p["a"], p["b"])]
            top = [list(x) for x in sorted(rs, key=lambda x: -abs(x[1]))[:5]]
        measures[m["id"]] = {"links": [list(x) for x in ls], "corr": top}
    fns = sorted({fn_of(c) for c, _, _ in tsm["_raw_links"]}, key=num_key)
    reg = by_id.get("regulation")
    ai, comms = by_id.get("ai-impact"), by_id.get("communications")
    reg_ids = reg["_reg_ids"] if reg else {}
    soon_end = date(AS_OF.year + 1, AS_OF.month, min(AS_OF.day, 28))
    out_fn = {}
    for f in fns:
        acts = [x["code"] for x in fn_index[f][1]["activities"]]
        mine = lambda c: c == f or c.startswith(f + ".")
        reqs = [r["code"] for s in svc["services"] for r in s["requests"] if any(mine(u) for u in r["uses"])]
        rules = {}
        for c, ob, rel in (reg or {}).get("_raw_links", []):
            if mine(c) and rules.get(ob) != "requires":
                rules[ob] = rel
        regs = []
        for ob, rel in sorted(rules.items(), key=lambda kv: (kv[1] != "requires", kv[0])):
            o = reg["_register"][reg_ids[ob]]
            soon = [[str(c.get("date")), c.get("certainty"), c.get("summary", "")] for c in o.get("changes") or []
                    if parse_when(c.get("date")) and AS_OF <= parse_when(c.get("date")) <= soon_end]
            regs.append([ob, rel, soon])
        flows = []
        for fl in (info or {}).get("flows", []):
            stage = [x for st in fl.get("stages") or [] for x in st.get("functions") or []]
            if f not in stage and f not in (fl.get("supporting") or []):
                continue
            hs = fl.get("handoffs") or []
            flows.append({"id": fl["id"], "n": fl["name"],
                          "in": [[h["entity"], h["from"], h["use"]] for h in hs if h["to"] == f],
                          "out": [[h["entity"], h["to"], h["use"]] for h in hs if h["from"] == f]})
        count = lambda ly, fld: {k: sum(1 for c in acts if (ly["_values"].get(c) or {}).get(fld) == k)
                                 for k in dict.fromkeys((ly["_values"].get(c) or {}).get(fld) for c in acts) if k}
        out_fn[f] = {
            "req": reqs, "reg": regs, "flows": flows,
            "ai": ({"impact": count(ai, "impact"),
                    "person": [c for c in acts if (ai["_values"].get(c) or {}).get("route") in ("human-decides", "redesign-first")]}
                   if ai else None),
            "comms": count(comms, "role") if comms else None,
        }
    return {
        "asOf": AS_OF.isoformat(),
        "falls": tsm.get("falls") or {},
        "measures": measures,
        "fn": out_fn,
        "questions": tsm.get("_questions"),
        "corr": {"year": corr["year"], "min": corr["minimum_landlords"], "series": corr["series"]} if corr else None,
        "entities": {e["id"]: e["name"] for e in (info or {}).get("entities", [])},
    }


COMPONENT_KEYS = {"id", "name", "side", "description", "patterns", "also", "except", "notes"}


def load_components(svc):
    """Shared components: resolve each one's rules (patterns, also, except) to a list of request codes."""
    path = MODEL / "components.yaml"
    if not path.exists():
        return []
    reqs = {r["code"]: (s, r) for s in svc["services"] for r in s["requests"]}
    pats = {p["id"] for p in svc["patterns"]}
    out, ids = [], set()
    for c in (load(path) or {}).get("components") or []:
        w = f"components.yaml › {c.get('id', '?')}"
        for k in c:
            if k not in COMPONENT_KEYS:
                err(w, f"unknown key '{k}'")
        if not c.get("id") or not c.get("name"):
            err(w, "needs an id and a name")
            continue
        if c["id"] in ids:
            err(w, "id is used twice")
        ids.add(c["id"])
        if c.get("side") not in ("front", "back"):
            err(w, "side must be front or back")
        for pt in c.get("patterns") or []:
            if pt not in pats:
                err(w, f"pattern '{pt}' isn't one of {', '.join(sorted(pats))}")
        for key in ("also", "except"):
            for code in c.get(key) or []:
                if str(code) not in reqs:
                    err(w, f"{key}: no request {code}")
        chosen = {code for code, (s_, r) in reqs.items() if r["pattern"] in (c.get("patterns") or [])}
        chosen |= {str(x) for x in c.get("also") or [] if str(x) in reqs}
        chosen -= {str(x) for x in c.get("except") or []}
        if not chosen:
            warn(w, "doesn't apply to any request")
        out.append({**c, "_requests": sorted(chosen, key=num_key)})
    return out


PAGES = [  # (output file, template, label, section). Section "tool" pages share the Tools tab and its sub-navigation.
    ("index.html", "template.html", "Atlas", "atlas"),
    ("tools.html", "pages/tools.html", "Tools", "tools"),
    ("patterns.html", "pages/patterns.html", "Patterns & components", "tool"),
    ("pressure.html", "pages/pressure.html", "Pressure map", "tool"),
    ("assess.html", "pages/assess.html", "Assess", "tool"),
    ("information.html", "pages/information.html", "Information model", "tool"),
    ("where-to-look.html", "pages/where-to-look.html", "Where to look", "tool"),
    ("ask-ai.html", "pages/ask-ai.html", "Ask your AI", "tool"),
    ("data.html", "pages/data.html", "Data", "data"),
    ("accessibility.html", "pages/accessibility.html", "Accessibility statement", "about"),
]


def nav_html(out, section, repo):
    """Main navigation (Atlas, Tools, Data, Contribute), plus a second row of tool tabs on the Tools pages."""
    cur = ' aria-current="page"'
    main = [("index.html", "Atlas", section == "atlas"), ("tools.html", "Tools", section in ("tools", "tool")),
            ("data.html", "Data", section == "data")]
    links = "".join(f'<a href="{h}"{cur if on else ""}>{t}</a>' for h, t, on in main)
    if repo:
        links += f'<a href="{repo}/blob/main/HOW-TO-CONTRIBUTE.md">Contribute</a>'
    sub = ""
    if section in ("tools", "tool"):
        tabs = [("tools.html", "All tools")] + [(o, label) for o, t, label, sec in PAGES if sec == "tool" and (SITE / t).exists()]
        sub = ('<nav class="subnav" aria-label="Tools"><div class="in">'
               + "".join(f'<a href="{h}"{cur if h == out else ""}>{t}</a>' for h, t in tabs) + "</div></nav>")
    return links, sub


def render_pages(compact, info=None, wtl=None):
    """Every page shares base.css, nav.html and the same data, so the site stays consistent and each page works offline."""
    data = json.dumps(compact, ensure_ascii=False, separators=(",", ":"))
    info_data = json.dumps(info or {}, ensure_ascii=False, separators=(",", ":"))  # only the information page uses it
    base_css = (SITE / "partials" / "base.css").read_text(encoding="utf-8")
    nav_tpl = (SITE / "partials" / "nav.html").read_text(encoding="utf-8")
    common_js = (SITE / "partials" / "common.js").read_text(encoding="utf-8")
    tsm_js = (SITE / "partials" / "tsm-results.js").read_text(encoding="utf-8")  # the atlas and Where to look share it
    wtl_data = json.dumps(wtl or {}, ensure_ascii=False, separators=(",", ":"))  # only Where to look uses it
    head_tpl = (SITE / "partials" / "head.html").read_text(encoding="utf-8")
    foot_path = SITE / "partials" / "footer.html"
    foot_tpl = foot_path.read_text(encoding="utf-8") if foot_path.exists() else ""
    meta = load(MODEL / "meta.yaml") or {}
    site_url = meta.get("site_url") or ""
    if not site_url:  # https://github.com/owner/repo -> https://owner.github.io/repo/
        m_ = re.match(r"https://github\.com/([^/]+)/([^/]+?)/?$", str(meta.get("repo_url") or ""))
        site_url = f"https://{m_.group(1).lower()}.github.io/{m_.group(2)}/" if m_ else ""
    if site_url and not site_url.endswith("/"):
        site_url += "/"
    repo = (load(MODEL / "meta.yaml") or {}).get("repo_url", "")
    for out, tpl_name, _, section in PAGES:
        tpl_path = SITE / tpl_name
        if not tpl_path.exists():
            continue
        links, sub = nav_html(out, section, repo)
        nav = nav_tpl.replace("__NAV_LINKS__", links).replace("<!--__SUBNAV__-->", sub)
        raw = tpl_path.read_text(encoding="utf-8")
        t_ = re.search(r"<title>(.*?)</title>", raw, re.S)
        d_ = re.search(r'<meta name="description" content="([^"]*)"', raw)
        head = (head_tpl.replace("__OG_TITLE__", t_.group(1).strip() if t_ else "Open Housing Operating Model")
                .replace("__OG_DESC__", d_.group(1) if d_ else "An open map of what a housing association does.")
                .replace("__PAGE_URL__", site_url + ("" if out == "index.html" else out))
                .replace("__SITE_URL__", site_url))
        raw = raw.replace("__SITE_URL__", site_url)  # the published address, for pages that show it
        raw = raw.replace("</head>", head + "</head>", 1)
        raw = raw.replace("</body>", foot_tpl.replace("__REPO__", repo) + "</body>", 1)  # the same footer on every page
        html = (raw.replace("/*__BASE_CSS__*/", base_css).replace("<!--__NAV__-->", nav)
                .replace("/*__COMMON_JS__*/", common_js).replace("/*__TSM_JS__*/", tsm_js)
                .replace("__WTL__", wtl_data).replace("__INFO__", info_data).replace("__DATA__", data))
        (SITE / out).write_text(html, encoding="utf-8")


def replace_block(text, name, body):
    pat = re.compile(rf"(<!-- BEGIN:{name} -->).*?(<!-- END:{name} -->)", re.S)
    return pat.sub(lambda m: m.group(1) + "\n" + body + "\n" + m.group(2), text)


INFO = ROOT / "information"
CRU = {"C": "create", "R": "read", "U": "update"}


def load_information(fn_index):
    """The information model: entities, which functions create, read or update them, and flows of work.
    Returns None if there's no information/ folder."""
    if not (INFO / "entities.yaml").exists():
        return None
    src = "information/entities.yaml"
    raw = load(INFO / "entities.yaml") or {}
    groups = raw.get("groups") or []
    gids = [g["id"] for g in groups]
    ents = raw.get("entities") or []
    eids = [e.get("id") for e in ents]
    if len(set(eids)) != len(eids):
        err(src, "entity ids must be unique")
    for e in ents:
        if e.get("group") not in gids:
            err(f"{src} › {e.get('id')}", f"group '{e.get('group')}' is not one of {', '.join(gids)}")
        cov = (e.get("hact") or {}).get("coverage")
        if cov not in ("detailed", "partial", "gap"):
            err(f"{src} › {e.get('id')}", "hact.coverage must be detailed, partial or gap")
    matrix = []
    with open(INFO / "matrix.csv", encoding="utf-8") as fh:
        for i, row in enumerate(csv.DictReader(fh), start=2):
            where = f"information/matrix.csv line {i}"
            f, e, use = row["function"].strip(), row["entity"].strip(), row["use"].strip().upper()
            if f not in fn_index:
                err(where, f"'{f}' is not a function code")
            if e not in eids:
                err(where, f"'{e}' is not an entity in entities.yaml")
            if not use or set(use) - set(CRU):
                err(where, "use must be made of C (create), R (read) and U (update)")
            matrix.append({"function": f, "entity": e, "use": "".join(c for c in "CRU" if c in use), "note": (row.get("note") or "").strip()})
    flows = (load(INFO / "flows.yaml") or {}).get("flows") or [] if (INFO / "flows.yaml").exists() else []
    mapped = {m["function"] for m in matrix}
    for fl in flows:
        for st in fl.get("stages") or []:
            for f in st.get("functions") or []:
                if f not in fn_index:
                    err(f"information/flows.yaml › {fl.get('id')}", f"'{f}' is not a function code")
                elif f not in mapped:
                    warn(f"information/flows.yaml › {fl.get('id')}", f"{f} is in the flow but not in the matrix yet")
        fl["records"] = flow_records(fl, matrix)
        fl["handoffs"] = flow_handoffs(fl, matrix)
    return {"version": str(raw.get("version", "")), "hact_version": str(raw.get("hact_version", "")),
            "groups": groups, "entities": ents, "matrix": matrix, "flows": flows}


def flow_records(fl, matrix):
    """The records a flow uses: those its stage functions create, read or update.

    Supporting functions keep records the whole flow relies on, but they only count for these records,
    so a supporting team's other records (repair appointments in an information request, say) stay out."""
    stage = {f for st in fl.get("stages") or [] for f in st.get("functions") or []}
    return sorted({m["entity"] for m in matrix if m["function"] in stage})


def flow_rows(fl, matrix):
    """The matrix rows in a flow: every row for its stage functions, and supporting functions' rows for its records only."""
    stage = {f for st in fl.get("stages") or [] for f in st.get("functions") or []}
    supp = set(fl.get("supporting") or []) - stage
    recs = set(fl.get("records") or flow_records(fl, matrix))
    return [m for m in matrix if m["function"] in stage or (m["function"] in supp and m["entity"] in recs)]


def flow_handoffs(fl, matrix):
    """Where a record written by one function area is next used by another, in the order of the flow."""
    order = [f for st in fl.get("stages") or [] for f in st.get("functions") or []]
    pos = {f: i for i, f in enumerate(order)}
    for f in fl.get("supporting") or []:
        pos.setdefault(f, -1)  # supporting functions keep records the whole flow relies on
    uses = defaultdict(list)
    for m in flow_rows(fl, matrix):
        uses[m["entity"]].append(m)
    out = []
    for e, ms in uses.items():
        ms.sort(key=lambda m: pos[m["function"]])
        last = None
        for m in ms:
            # A handoff is reading or updating a record another area wrote. Creating a new one (a new tenancy) isn't
            if (last and set(m["use"]) & {"R", "U"} and pos[m["function"]] > pos[last["function"]]
                    and m["function"].split(".")[0] != last["function"].split(".")[0]):
                out.append({"entity": e, "from": last["function"], "to": m["function"], "use": m["use"]})
            if set(m["use"]) & {"C", "U"}:
                last = m
    return sorted(out, key=lambda h: (pos[h["to"]], h["entity"]))


def write_ai_files(meta, svc, areas, domains, layers, info, fn_index, act_index):
    """One plain-text file that AI assistants can read whole, and an llms.txt that points to it."""
    site = (meta.get("site_url") or "").rstrip("/") + "/"
    repo = meta.get("repo_url") or ""
    dname = {d["id"]: d["name"] for d in domains}
    gname = {g["id"]: g["name"] for g in svc["groups"]}
    pname = {p["id"]: p["name"] for p in svc["patterns"]}
    uname = {u["id"]: u["name"] for u in svc["users"]}
    L = []
    w = L.append
    w(f"# Open Housing Operating Model, version {meta.get('version')}, for AI assistants")
    w("")
    w(f"An open map of what a housing association in England does, published under CC BY 4.0 by the Open Housing project. "
      f"Atlas: {site} · Source: {repo}. Generated {AS_OF.isoformat()} from the model's data files.")
    w("")
    w("## How to use this file")
    w("")
    w("- The model has two views. **Services** (outside in) are what residents and others ask for, split into requests. "
      "**Functions** (inside out) are how a landlord organises the work: 22 function areas, then functions, then activities.")
    w("- Codes are permanent. `S08` is a service, `S08.1` a request, `11` a function area, `11.5` a function, `11.5.1` an activity. "
      "Each request lists the functions or activities it uses.")
    w("- **Layers** add a point of view to every activity: AI impact, communications, HACT data standard coverage, regulation and "
      "Tenant Satisfaction Measures (TSMs). They're judgements for discussion, not measurements.")
    w("- When you answer a question with this file: quote codes and names exactly, say which layer a judgement comes from, "
      "never invent a code, and say plainly that the model describes typical practice, not any one landlord. "
      "Questions about a particular landlord's performance need that landlord's own data. Nothing here is legal advice.")
    w(f"- Link people to the atlas for detail: {site}#S08 opens a service, {site}?layer=tsm:theme colours the model by a layer, "
      f"and {site}information.html?flow=repairs shows the information behind a journey.")
    w("")
    w("## Services and requests (outside in)")
    w("")
    for s in svc["services"]:
        users = ", ".join(uname.get(u, u) for u in s.get("users") or [])
        w(f"### {s['code']} {s['name']}")
        w(f"Group: {gname.get(s['group'], s['group'])}. For: {users}. Goal: {s.get('goal', '')}".rstrip())
        if s.get("notes"):
            w(f"Note: {' '.join(str(s['notes']).split())}")
        for r in s["requests"]:
            al = f" (also known as: {'; '.join(r['aliases'])})" if r.get("aliases") else ""
            w(f"- {r['code']} {r['name']}{al} [{pname.get(r.get('pattern'), r.get('pattern'))}] uses {', '.join(r['uses'])}")
        w("")
    # Per-activity layer summary
    def lv(ly, code):
        rec = ly["_values"].get(code) or {}
        return ", ".join(str(v) for v in rec.values() if v not in (None, ""))
    def links(ly, key):
        lk = ly.get("_links", {}).get(key) or {}
        rn = ly.get("_rel_names", ["requires", "shapes"])
        parts = [f"{rn[0]} {', '.join(sorted(lk['requires']))}" if lk.get("requires") else "",
                 f"{rn[1]} {', '.join(sorted(lk['shapes'] - lk.get('requires', set())))}" if lk.get("shapes") and (lk["shapes"] - lk.get("requires", set())) else ""]
        return "; ".join(p for p in parts if p)
    plain = [ly for ly in layers if ly.get("kind") not in ("register", "measures")]
    linked = [ly for ly in layers if ly.get("kind") in ("register", "measures")]
    w("## Function areas, functions and activities (inside out)")
    w("")
    w("Each activity line ends with its layer values, by layer id: " + "; ".join(f"{ly['id']} = {ly['name']} ({', '.join(f['name'] for f in ly['fields'].values())})" for ly in plain) + ". "
      "Each function lists the regulation and TSMs linked to it.")
    w("")
    for a in areas:
        w(f"### {a['code']} {a['name']} ({dname.get(a['domain'], a['domain'])})")
        for f in a["functions"]:
            extra = []
            for ly in linked:
                acts = [x["code"] for x in f["activities"]]
                req, shp = set(), set()
                for c in acts:
                    lk = ly.get("_links", {}).get(c) or {}
                    req |= set(lk.get("requires") or []); shp |= set(lk.get("shapes") or [])
                rn = ly.get("_rel_names", ["requires", "shapes"])
                bits = ([f"{rn[0].lower()} {', '.join(sorted(req))}"] if req else []) + ([f"{rn[1].lower()} {', '.join(sorted(shp - req))}"] if shp - req else [])
                if bits:
                    extra.append(f"{ly['name']}: {'; '.join(bits)}")
            w(f"#### {f['code']} {f['name']}" + (f" ({' | '.join(extra)})" if extra else ""))
            for x in f["activities"]:
                vals = " | ".join(f"{ly['id']}: {v}" for ly, v in ((ly, lv(ly, x["code"])) for ly in plain) if v)
                w(f"- {x['code']} {x['name']}" + (f" | {vals}" if vals else ""))
        w("")
    w("## Layers explained")
    w("")
    for ly in layers:
        w(f"### {ly['name']}")
        w(" ".join(str(ly.get("summary", "")).split()))
        if ly.get("caveat"):
            w(f"Caveat: {' '.join(str(ly['caveat']).split())}")
        for fk, fd in (ly.get("fields") or {}).items():
            vals = "; ".join(f"{v['id']} = {v['name']}" + (f" ({v['description']})" if v.get("description") else "") for v in fd.get("values") or [])
            if vals:
                w(f"- {fd['name']}: {vals}")
        if ly.get("kind") == "register":
            w("")
            w("Register entries (id: name, status, summary, changes coming):")
            for e in ly["_register"]:
                ch = "; ".join(f"{c.get('date')} ({c.get('certainty')}): {c.get('summary')}" for c in e.get("changes") or [])
                w(f"- {e['id']}: {e['name']}. {e.get('status', '')}. {' '.join(str(e.get('summary', '')).split())}" + (f" Changes: {ch}" if ch else ""))
        if ly.get("kind") == "measures":
            w("")
            w("Measures (id: name, theme):")
            for m in ly["_register"]:
                w(f"- {m['id']}: {m['name']} (theme: {m.get('theme')}{', ' + m['note'] if m.get('note') else ''})")
        w("")
    if info:
        w("## Information model")
        w("")
        w("The main records a landlord keeps, how far the HACT UK Housing Data Standard covers each, and which functions create (C), read (R) and update (U) them.")
        w("")
        for e in info["entities"]:
            h = e.get("hact") or {}
            w(f"- {e['id']}: {e['name']} ({e['group']}). {e.get('description', '')}. HACT: {h.get('coverage', 'unknown')}" + (f" ({h['note']})" if h.get("note") else ""))
        w("")
        byf = defaultdict(list)
        for m in info["matrix"]:
            byf[m["function"]].append(f"{m['entity']} {m['use']}")
        w("Who uses which records, by function:")
        for fc in sorted(byf, key=num_key):
            w(f"- {fc} {fn_index[fc][1]['name']}: {', '.join(byf[fc])}")
        w("")
        for fl in info["flows"]:
            w(f"### Flow: {fl['name']}")
            w(" ".join(str(fl.get("summary", "")).split()))
            w("Stages: " + " → ".join(f"{st['name']} ({', '.join(st['functions'])})" for st in fl["stages"]))
            if fl.get("handoffs"):
                w("Handoffs between function areas: " + "; ".join(f"{h['entity']} from {h['from']} to {h['to']}" for h in fl["handoffs"]))
            w("")
    text = "\n".join(L).rstrip() + "\n"
    llms = "\n".join([
        "# Open Housing Operating Model",
        "",
        "> An open map of what a housing association in England does: the services residents use, and the functions and activities "
        "behind them, with layers for AI impact, communications, regulation, Tenant Satisfaction Measures and the HACT data standard. CC BY 4.0.",
        "",
        "Read model-for-ai.md for the whole model in one file. Quote codes exactly, and treat layers as judgements for discussion, not facts about any landlord.",
        "",
        "## The model",
        "",
        f"- [The whole model, for AI assistants]({site}model-for-ai.md): services, requests, functions, activities, layers and the information model in one plain-text file",
        f"- [Ask your AI]({site}ask-ai.html): tested prompts for using the model with Copilot, ChatGPT or Claude",
        "- [The Open Housing connector](https://mcp.openhousing.org.uk/): an MCP server at https://mcp.openhousing.org.uk/mcp for looking things up in this model, Housing clocks (legal deadlines) and Housing updates (what to tell residents) while answering",
        "",
        "## Data",
        "",
        f"- [Everything as JSON]({site}open-housing-operating-model.json)",
        f"- [Downloads]({site}data.html): CSV and JSON for the model, each layer and the information model",
        "",
        "## Optional",
        "",
        f"- [Source and how to contribute]({repo})",
        "",
    ])
    for d in (DIST, SITE):
        (d / "model-for-ai.md").write_text(text, encoding="utf-8")
        (d / "llms.txt").write_text(llms, encoding="utf-8")
    return len(text)


def main(check_only):
    meta = load(MODEL / "meta.yaml")
    domains = load(MODEL / "domains.yaml").get("domains", [])
    retired = {str(r.get("code")) for r in (load(MODEL / "retired.yaml").get("retired") or [])}
    domain_ids = [d["id"] for d in domains]
    if len(set(domain_ids)) != len(domain_ids):
        err("domains.yaml", "domain ids must be unique")

    seen = {}
    areas = load_operating_model(domain_ids, retired, seen)
    fn_index = {f["code"]: (a, f) for a in areas for f in a["functions"]}
    act_index = {x["code"]: (a, f, x) for a in areas for f in a["functions"] for x in f["activities"]}
    svc = load_services(fn_index, act_index, retired, seen)
    specs = (load(MODEL / "specialist.yaml") or {}).get("specialist") or []
    spec_ids = [x["id"] for x in specs]
    def check_spec(where, item):
        tags = item.get("specialist") or []
        if not isinstance(tags, list):
            err(where, "specialist must be a list, e.g. [older-people]")
            tags = []
        for t in tags:
            if t not in spec_ids:
                err(where, f"specialist '{t}' is not in specialist.yaml ({', '.join(spec_ids)})")
        item["specialist"] = [t for t in tags if t in spec_ids]
    for a in areas:
        for f in a["functions"]:
            check_spec(f"{a['code']} › {f['code']}", f)
    for s in svc["services"]:
        check_spec(f"services.yaml › {s['code']}", s)
        for r in s["requests"]:
            check_spec(f"services.yaml › {r['code']}", r)
    comps = load_components(svc)
    layers = load_layers(act_index, fn_index)
    info = load_information(fn_index)

    for m in warnings:
        print("warning:", m)
    if errors:
        print(f"\n{len(errors)} problem(s) found:")
        for m in errors:
            print("  -", m)
        sys.exit(1)

    # Which activities each request relies on
    used_by = defaultdict(set)
    for s in svc["services"]:
        for r in s["requests"]:
            acts = set()
            for u in r["uses"]:
                acts |= {x["code"] for x in fn_index[u][1]["activities"]} if u in fn_index else {u}
            r["_acts"] = sorted(acts, key=num_key)
            for c in acts:
                used_by[c].add(s["code"])

    n_f = sum(len(a["functions"]) for a in areas)
    n_a = len(act_index)
    n_s = len(svc["services"])
    n_r = sum(len(s["requests"]) for s in svc["services"])
    n_used = len(used_by)
    print(f"OK: {n_s} services, {n_r} requests | {len(domains)} domains, {len(areas)} function areas, "
          f"{n_f} functions, {n_a} activities | {n_used} activities support a service (v{meta.get('version')})")
    for ly in layers:
        print(f"Layer '{ly['id']}' v{ly.get('version')}: values for {len(ly['_values'])} of {n_a} activities")
    if info:
        print(f"Information model v{info['version']}: {len(info['entities'])} entities, {len(info['matrix'])} links from "
              f"{len({m['function'] for m in info['matrix']})} functions, {len(info['flows'])} flow(s)")
    if check_only:
        return

    DIST.mkdir(exist_ok=True)
    dname = {d["id"]: d["name"] for d in domains}

    # JSON: both views
    clean = lambda d: {k: v for k, v in d.items() if not k.startswith("_")}
    model = {
        "meta": meta,
        "services": {**{k: svc[k] for k in ("patterns", "users", "groups")},
                     "services": [{**clean(s), "requests": [clean(r) for r in s["requests"]]} for s in svc["services"]]},
        "domains": [{**d, "function_areas": [{k: v for k, v in a.items() if k != "domain"} for a in areas if a["domain"] == d["id"]]}
                    for d in domains],
    }
    (DIST / f"{SLUG}.json").write_text(json.dumps(model, indent=1, ensure_ascii=False), encoding="utf-8")

    sname = {x["id"]: x["name"] for x in specs}
    # CSV: one row per activity
    with open(DIST / f"{SLUG}.csv", "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(["activity_code", "domain", "function_area_code", "function_area", "function_code", "function",
                     "activity", "supports_services", "specialist"])
        for a in areas:
            for fn in a["functions"]:
                for x in fn["activities"]:
                    wr.writerow([x["code"], dname[a["domain"]], a["code"], a["name"], fn["code"], fn["name"], x["name"],
                                 " ".join(sorted(used_by.get(x["code"], []), key=num_key)),
                                 "; ".join(sname[t] for t in fn["specialist"])])

    # CSV: one row per request
    gname = {g["id"]: g["name"] for g in svc["groups"]}
    uname = {u["id"]: u["name"] for u in svc["users"]}
    pname = {p["id"]: p["name"] for p in svc["patterns"]}
    with open(DIST / "open-housing-services.csv", "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(["request_code", "service_code", "service", "group", "users", "goal", "request", "pattern",
                     "uses", "function_areas", "specialist"])
        for s in svc["services"]:
            for r in s["requests"]:
                fa = sorted({act_index[c][0]["code"] + " " + act_index[c][0]["name"] for c in r["_acts"]})
                wr.writerow([r["code"], s["code"], s["name"], gname[s["group"]], "; ".join(uname[u] for u in s["users"]),
                             s.get("goal", ""), r["name"], pname[r["pattern"]], " ".join(r["uses"]), "; ".join(fa),
                             "; ".join(sname[t] for t in dict.fromkeys(s["specialist"] + r["specialist"]))])

    # CSV: one row per component and request
    with open(DIST / "open-housing-components.csv", "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(["component_id", "component", "side", "request_code", "request", "pattern", "service_code", "service"])
        for c in comps:
            for code in c["_requests"]:
                s_, r = next((s_, r) for s_ in svc["services"] for r in s_["requests"] if r["code"] == code)
                wr.writerow([c["id"], c["name"], c["side"], code, r["name"], pname[r["pattern"]], s_["code"], s_["name"]])

    # Compact data for the site pages
    aidx = {a["code"]: i for i, a in enumerate(areas)}
    for ly in layers:
        if ly.get("results") and "_results" not in ly:
            ly["_results"] = load_results(ly["results"])
    compact = {
        "version": meta.get("version"), "released": str(meta.get("released", "")), "repo": meta.get("repo_url", ""),
        "domains": [d["name"] for d in domains],
        "areas": [{"c": a["code"], "n": a["name"], "desc": a.get("description", ""), "d": domain_ids.index(a["domain"]),
                   "s": [{"c": f["code"], "n": f["name"], "a": [x["name"] for x in f["activities"]],
                          "u": [sorted(used_by.get(x["code"], []), key=num_key) for x in f["activities"]],
                          "sp": [spec_ids.index(t) for t in f["specialist"]]}
                         for f in a["functions"]]} for a in areas],
        "patterns": [{"id": p["id"], "n": p["name"], "desc": p.get("description", "")} for p in svc["patterns"]],
        "users": [{"id": u["id"], "n": u["name"]} for u in svc["users"]],
        "groups": [{"id": g["id"], "n": g["name"]} for g in svc["groups"]],
        "specs": [{"id": x["id"], "n": x["name"], "desc": x.get("description", "")} for x in specs],
        "components": [{"id": c["id"], "n": c["name"], "side": c["side"], "desc": c.get("description", ""), "r": c["_requests"]}
                       for c in comps],
        "services": [{"c": s["code"], "n": s["name"], "g": s["group"], "u": s["users"], "goal": s.get("goal", ""),
                      "sp": [spec_ids.index(t) for t in s["specialist"]],
                      "r": [{"c": r["code"], "n": r["name"], "p": r["pattern"], "sp": [spec_ids.index(t) for t in r["specialist"]],
                             "a": [[aidx[act_index[c][0]["code"]], c] for c in r["_acts"]]} for r in s["requests"]]}
                     for s in svc["services"]],
        "layers": [{"id": ly["id"], "n": ly.get("name", ly["id"]), "v": str(ly.get("version", "")), "summary": ly.get("summary", ""),
                    "caveat": ly.get("caveat", ""), "sources": ly.get("sources") or [],
                    "fields": [{"id": f, "n": fd.get("name", f), "vals": [{"id": str(v["id"]), "n": v.get("name", str(v["id"])),
                                                                           "desc": v.get("description", "")} for v in fd.get("values") or []]}
                               for f, fd in ly["fields"].items()],
                    "data": {c: [next((i for i, v in enumerate(fd.get("values") or []) if str(v["id"]) == rec[f]), -1)
                                 for f, fd in ly["fields"].items()] for c, rec in ly["_values"].items()},
                    **({"asOf": ly.get("as_of"),
                        "register": [{"id": o["id"], "n": o["name"], "t": o.get("type"), "st": o.get("status"),
                                      "enf": o.get("enforcer", ""), "url": o.get("url", ""), "chk": str(o.get("last_checked", "")),
                                      "ch": [{"d": str(c.get("date")), "c": c.get("certainty"), "s": c.get("summary", "")}
                                             for c in o.get("changes") or []]} for o in ly["_register"]],
                        "links": {c: [[ly["_reg_ids"][o], 0] for o in d["requires"]] + [[ly["_reg_ids"][o], 1] for o in d["shapes"] if o not in d["requires"]]
                                  for c, d in ly["_links"].items()}} if ly.get("kind") == "register" else {}),
                    **({"kind": "measures", "rel": ["Drives", "Influences"], "falls": ly.get("falls") or {},
                        **({"res": f"layers/{ly['id']}-results.json"} if ly.get("_results") else {}),
                        "register": [{"id": m["id"], "n": f"{m['id']} {m['name']}", "t": m.get("kind"), "th": m.get("theme"),
                                      "u": m.get("unit", ""), "note": m.get("note", ""), "w": m.get("worse"), "wn": m.get("worse_note", ""), "ch": []}
                                     for m in ly["_register"]],
                        "links": {c: [[ly["_reg_ids"][o], 0] for o in d["requires"]] + [[ly["_reg_ids"][o], 1] for o in d["shapes"] if o not in d["requires"]]
                                  for c, d in ly["_links"].items()}} if ly.get("kind") == "measures" else {})}
                   for ly in layers],
    }
    # Layers: one JSON and one CSV each, kept apart from the core model outputs
    if layers:
        (DIST / "layers").mkdir(exist_ok=True)
        (SITE / "layers").mkdir(exist_ok=True)
    corr = None
    for ly in layers:  # landlord results, fetched by the atlas only when someone picks a landlord
        if ly.get("_results"):
            blob = json.dumps(ly["_results"], ensure_ascii=False, separators=(",", ":"))
            for d in (DIST, SITE):
                (d / "layers" / f"{ly['id']}-results.json").write_text(blob, encoding="utf-8")
        if ly.get("kind") == "measures" and ly.get("_results"):  # published for anyone to check
            corr = tsm_correlations(ly)
            if corr:
                for d in (DIST, SITE):
                    (d / "layers" / f"{ly['id']}-correlations.json").write_text(json.dumps(corr, indent=1, ensure_ascii=False), encoding="utf-8")
    for ly in layers:
        out = {k: v for k, v in ly.items() if not k.startswith("_")}
        lk = ly.get("_links", {})
        rn = ly.get("_rel_names", ["requires", "shapes"])
        out["activities"] = [{"code": c, "activity": act_index[c][2]["name"], **rec,
                              **({rn[0]: lk.get(c, {}).get("requires", []), rn[1]: lk.get(c, {}).get("shapes", [])} if lk else {})}
                             for c, rec in sorted(ly["_values"].items(), key=lambda kv: num_key(kv[0]))]
        if ly.get("_register"):
            out["measures" if ly.get("kind") == "measures" else "register"] = ly["_register"]
        if ly.get("kind") == "measures":
            # Publish what layer.yaml names by file: the links as rows, and the questions with their review status,
            # so tools such as the Open Housing connector give the same answer as the Where to look page
            out["links"] = [{"code": c, "measure": m, "rel": r} for c, m, r in ly.get("_raw_links", [])]
            q = ly.get("_questions")
            if q:
                out["questions"] = {"status": q["status"], "reviewed_by": q["reviewed_by"], "reviewed_on": q["reviewed_on"],
                                    "measures": {mid: [{"question": a, "needs": b} for a, b in items] for mid, items in q["q"].items()}}
        (DIST / "layers" / f"{ly['id']}.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
        with open(DIST / "layers" / f"{ly['id']}.csv", "w", newline="", encoding="utf-8") as f:
            wr = csv.writer(f)
            lk = ly.get("_links", {})
            wr.writerow(["activity_code", "function_area", "function", "activity", *ly["fields"].keys(),
                         *(ly.get("_rel_names", ["requires", "shapes"]) if lk else [])])
            for c, rec in sorted(ly["_values"].items(), key=lambda kv: num_key(kv[0])):
                a, fn, x = act_index[c]
                wr.writerow([c, a["name"], fn["name"], x["name"], *[rec[k] for k in ly["fields"]],
                             *([" ".join(lk.get(c, {}).get("requires", [])), " ".join(lk.get(c, {}).get("shapes", []))] if lk else [])])
        for ext in ("json", "csv"):
            (SITE / "layers" / f"{ly['id']}.{ext}").write_bytes((DIST / "layers" / f"{ly['id']}.{ext}").read_bytes())

    # Information model: JSON with everything, CSVs for the entities and the matrix
    info_compact = {}
    if info:
        (DIST / "information").mkdir(exist_ok=True)
        (SITE / "information").mkdir(exist_ok=True)
        fname = {f: fn_index[f][1]["name"] for f in fn_index}
        aname = {a["code"]: a["name"] for a in areas}
        (DIST / "information" / "information-model.json").write_text(json.dumps(info, indent=1, ensure_ascii=False), encoding="utf-8")
        with open(DIST / "information" / "entities.csv", "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["id", "entity", "group", "description", "hact_coverage", "hact_entities", "hact_modules", "hact_note"])
            for e in info["entities"]:
                h = e.get("hact") or {}
                w.writerow([e["id"], e["name"], e["group"], e.get("description", ""), h.get("coverage", ""),
                            "; ".join(h.get("entities") or []), "; ".join(h.get("modules") or []), h.get("note", "")])
        with open(DIST / "information" / "matrix.csv", "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["function", "function_name", "function_area", "entity", "create", "read", "update", "note"])
            for m in info["matrix"]:
                w.writerow([m["function"], fname[m["function"]], aname[m["function"].split(".")[0]], m["entity"],
                            *["yes" if c in m["use"] else "" for c in "CRU"], m["note"]])
        for name in ("information-model.json", "entities.csv", "matrix.csv"):
            (SITE / "information" / name).write_bytes((DIST / "information" / name).read_bytes())
        info_compact = {**info, "fn": {f: [fname[f], f.split(".")[0]] for f in {m["function"] for m in info["matrix"]}},
                        "areas": {a["code"]: a["name"] for a in areas}}
    render_pages(compact, info_compact, where_to_look_data(layers, svc, fn_index, info, corr))
    ai_chars = write_ai_files(meta, svc, areas, domains, layers, info, fn_index, act_index)
    for name in (f"{SLUG}.csv", f"{SLUG}.json", "open-housing-services.csv", "open-housing-components.csv"):
        (SITE / name).write_bytes((DIST / name).read_bytes())

    # Refresh the generated parts of README.md
    readme_path = ROOT / "README.md"
    if readme_path.exists():
        readme = readme_path.read_text(encoding="utf-8")
        counts = (f"Version {meta.get('version')} has **{n_s} services** made up of **{n_r} requests**, delivered through "
                  f"**{len(areas)} function areas, {n_f} functions and {n_a} activities**.")
        svc_rows = ["| Code | Service | Group | Requests |", "|---|---|---|---|"] + [
            f"| {s['code']} | {s['name']} | {gname[s['group']]} | {len(s['requests'])} |" for s in svc["services"]]
        area_rows = ["| Code | Function area | Domain | Functions | Activities |", "|---|---|---|---|---|"] + [
            f"| {a['code']} | {a['name']} | {dname[a['domain']]} | {len(a['functions'])} | "
            f"{sum(len(f['activities']) for f in a['functions'])} |" for a in areas]
        readme = replace_block(readme, "counts", counts)
        readme = replace_block(readme, "services", "\n".join(svc_rows))
        readme = replace_block(readme, "areas", "\n".join(area_rows))
        readme_path.write_text(readme, encoding="utf-8")

    print(f"Wrote dist/ (3 CSVs and JSON), the site pages, model-for-ai.md ({ai_chars // 1000}k characters) and llms.txt, and refreshed README.md")


if __name__ == "__main__":
    main("--check" in sys.argv)
