#!/usr/bin/env python3
"""Every tracked piece of junk circling the Earth, from Jonathan McDowell's General Catalog of Artificial Space Objects (GCAT). Standard library only.

python3 scripts/build.py                       fetch the current catalogue, the list of organisations and the list of working satellites, build data/
python3 scripts/build.py CURRENT.tsv ORGS.tsv ACTIVE.tsv  use downloaded copies
"""
import collections, csv, datetime, re, sys, time, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
BASE = "https://planet4589.org/space/gcat/tsv/"
HEAD = "JCAT DeepCat Satcat Piece Active Type Name LDate Parent Owner State SDate ExpandedStatus DDate ODate Period Perigee PF Apogee AF Inc IF OpOrbit".split()
KIND = {"P": "dead satellite", "R": "rocket stage", "C": "part or cover", "D": "fragment", "Z": "other"}
COUNTRY = {"US": "United States", "UK": "United Kingdom", "RU": "Russia", "SU": "Soviet Union", "CN": "China", "TR": "Türkiye", "KR": "South Korea", "KP": "North Korea", "TW": "Taiwan", "HK": "Hong Kong", "I-EU": "European Union", "I-ESA": "European Space Agency", "CZ": "Czechia", "UNK": "Unknown"}
TIDY = {"Phillipines": "Philippines", "Balaeric Is.": "Spain", "Solomon Is.": "Solomon Islands", "UAE": "United Arab Emirates", "ARABSAT": "Arabsat (several countries)", "EUMETSAT": "Eumetsat (several countries)", "INMARSAT": "Inmarsat (several countries)", "RASCOM": "Rascom (several countries)"}
PLAIN = {"FY-1C": "Fengyun-1C", "SNAPSHOT-1": "Snapshot", "CZ-6A Y2 Stage 2": "Long March 6A, 2022", "CZ-6A Y21 Stage 2": "Long March 6A, 2024"}
MONTH = {m: i + 1 for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())}

def fetch(path):
    for i in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(BASE + path, headers={"User-Agent": "DataHub (+https://datahub.io)"}), timeout=180) as r: return r.read()
        except OSError:
            if i == 4: raise
            time.sleep(15 * (i + 1))
given = sys.argv[1:]
cur, org, act = ([Path(p).read_bytes() for p in given] if len(given) == 3 else [fetch("derived/currentcat.tsv"), fetch("tables/orgs.tsv"), fetch("derived/active.tsv")])
def table(b):
    lines = b.decode("utf-8", "replace").split("\n"); head = lines[0].lstrip("#").split("\t")
    when = re.search(r"Updated (\d{4}) (\w{3}) +(\d+)", lines[1]); date = datetime.date(int(when[1]), MONTH[when[2]], int(when[3])).isoformat()
    return head, date, [dict(zip(head, (c.strip() for c in l.split("\t")))) for l in lines[2:] if l and l[0] != "#"]
head, date, rows = table(cur); assert head == HEAD, ("columns changed", head)
orgs = {r["Code"]: r for r in table(org)[2]}
def country(code):
    o = orgs.get(code, {}); n = COUNTRY.get(code) or next((o[k] for k in ("ShortEName", "ShortName") if o.get(k, "-") not in ("-", "")), code); return TIDY.get(n, n)
num = lambda v: f"{float(v):g}" if re.fullmatch(r"-?\d+(\.\d+)?", v) else ""
at = {r["JCAT"]: r for r in rows}; assert len(at) == len(rows)
def broke(r):  # what a fragment came off, following "main debris" entries to the craft itself
    p = at.get(r["Parent"]); return re.sub(r" ((main|large) )?deb(ris)?$", "", p["Name"]) if p else ""
working = {r["JCAT"] for r in table(act)[2]}; assert len(working) > 10000, len(working)
junk = []
for r in rows:
    if r["ExpandedStatus"] != "In Earth orbit" or r["Active"] == "A" or r["JCAT"] in working: continue
    d = re.match(r"(\d{4})(?: (\w{3}))?(?: +(\d+))?", r["LDate"]) or {1: "", 2: None, 3: None}; assert (d[1] or r["LDate"] == "-"), r
    f = broke(r) if r["Type"][0] == "D" else ""
    junk.append({"id": r["JCAT"], "name": r["Name"], "kind": KIND.get(r["Type"][0], "other"), "broke_off": PLAIN.get(f, f), "country": country(r["State"]), "launch_date": f"{d[1]}-{MONTH[d[2]]:02}-{int(d[3]):02}" if d[2] and d[3] else "", "launch_year": d[1], "launch": "" if r["Piece"] == "-" else r["Piece"].rsplit(" ", 1)[0] if " " in r["Piece"] else re.sub(r"[A-Z]+$", "", r["Piece"]),
                 "lowest_km": num(r["Perigee"]), "highest_km": num(r["Apogee"]), "tilt_degrees": num(r["Inc"])})
assert len(junk) > 10000, len(junk)
def write(file, rows):
    with open(ROOT / "data" / file, "w", newline="", encoding="utf-8") as h: w = csv.DictWriter(h, list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)
    print(file, len(rows))
write("objects.csv", sorted(junk, key=lambda r: r["id"]))
frag = [r for r in junk if r["kind"] == "fragment" and r["broke_off"]]
c = collections.Counter((r["broke_off"], r["launch"]) for r in frag); one = {(r["broke_off"], r["launch"]): r for r in frag}
write("breakups.csv", [{"broke_up": k[0], "launch": k[1], "country": one[k]["country"], "launch_date": one[k]["launch_date"], "fragments": n, "share_of_junk_percent": f"{100 * n / len(junk):.2f}"} for k, n in sorted(c.items(), key=lambda t: (-t[1], t[0]))])
n = collections.Counter((r["country"], r["kind"]) for r in junk); t = collections.Counter(r["country"] for r in junk)
write("countries.csv", [{"country": k, "objects": v, "fragments": n[k, "fragment"], "dead_satellites": n[k, "dead satellite"], "rocket_stages": n[k, "rocket stage"], "parts": n[k, "part or cover"] + n[k, "other"]} for k, v in sorted(t.items(), key=lambda x: (-x[1], x[0]))])
f = ROOT / "data" / "history.csv"; hist = {r["date"]: r for r in csv.DictReader(open(f, encoding="utf-8"))} if f.exists() else {}
k = collections.Counter(r["kind"] for r in junk)
hist[date] = {"date": date, "objects": len(junk), "fragments": k["fragment"], "dead_satellites": k["dead satellite"], "rocket_stages": k["rocket stage"], "parts": k["part or cover"] + k["other"], "from_fengyun_1c": sum(r["broke_off"] == "Fengyun-1C" for r in junk)}
write("history.csv", [hist[d] for d in sorted(hist)])
