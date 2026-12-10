"""Rank topics on TikTok and on YouTube separately, from public data.

Each platform is read from its own file and reported in its own table: the numbers are never pooled.

    yt-dlp --flat-playlist -J https://www.tiktok.com/@mulanga_mj > tiktok.json
    yt-dlp --js-runtimes node --flat-playlist -J https://www.youtube.com/@mulanga_mj/videos > youtube.json
    python3 tools/topics.py --tiktok tiktok.json --youtube youtube.json --since 2025-12-10

A video goes into the FIRST topic whose pattern matches its caption or title, so the order of TOPICS matters.
"""

import argparse
import datetime as dt
import json
import re
import statistics as st

TOPICS = [
    ("Brand deals", r"\baxe\b|#ad\b|sponsored|@cottonon|garage|skin|blemish|fragrance|scent|soundcore|refill"),
    ("Poverty Study List", r"poverty|study list"),
    ("NSFAS / money", r"nsfas|allowance|money|budget|r2000|broke|bursar|15k"),
    ("Career / Jobmas / CV", r"jobmas|\bcv\b|career|internship|\bjobs?\b|hired|linkedin|interview|github|welcome to tech|tech graduates"),
    ("Matric / results", r"matric|results|remark|rewrite|upgrade|\baps\b|late appl|applications"),
    ("Varsity guides (first year, res, uni life)", r"first year|first-year|\bres\b|residence|dorm|universit|varsity|\buni\b|campus|registration|semester|freshers|roommate|coll[ae]d?ge|colledge"),
    ("Study tips / motivation", r"study|distinction|exam|grade|marks|procrastinat|motivation|lock in|academic|cum laude|\bsupp\b|habits"),
    ("Venda / Makhadzi / local", r"makhadzi|venda|tshivenda|limpopo|east london|amapiano|isixhosa"),
]
OTHER = "Life / vlog / other"


def topic(text):
    text = (text or "").lower()
    for name, pattern in TOPICS:
        if re.search(pattern, text):
            return name
    return OTHER


def load(path, since):
    entries = json.load(open(path))["entries"]
    rows = []
    for e in entries:
        ts = e.get("timestamp")
        if since and ts and dt.datetime.fromtimestamp(ts, dt.timezone.utc).date() < since:
            continue
        rows.append({
            "title": e.get("title") or e.get("description") or "",
            "views": e.get("view_count") or 0,
            "saves": e.get("save_count") or 0,
            "shares": e.get("repost_count") or 0,
        })
    return rows


def table(rows, with_rates):
    groups = {}
    for r in rows:
        groups.setdefault(topic(r["title"]), []).append(r)
    out = []
    for name, rs in groups.items():
        views = [r["views"] for r in rs]
        total = sum(views)
        row = {"topic": name, "posts": len(rs), "median": int(st.median(views)), "total": total,
               "over_100k": sum(v >= 100_000 for v in views), "best": max(rs, key=lambda r: r["views"])}
        if with_rates:
            row["saves_pct"] = round(100 * sum(r["saves"] for r in rs) / total, 1) if total else 0
            row["shares_pct"] = round(100 * sum(r["shares"] for r in rs) / total, 1) if total else 0
        out.append(row)
    return sorted(out, key=lambda r: -r["median"])


def show(title, rows, with_rates):
    print(f"\n## {title}\n")
    head = "| Topic | Posts | Median views | Total views | 100k+ |" + (" Saved | Shared |" if with_rates else "") + " Best video |"
    print(head)
    print("|" + "---|" * (head.count("|") - 1))
    for r in rows:
        rates = f" {r['saves_pct']}% | {r['shares_pct']}% |" if with_rates else ""
        print(f"| {r['topic']} | {r['posts']} | {r['median']:,} | {r['total']:,} | {r['over_100k']} |{rates} "
              f"{r['best']['title'][:50].strip()} ({r['best']['views']:,}) |")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tiktok")
    ap.add_argument("--youtube")
    ap.add_argument("--since", type=dt.date.fromisoformat, help="only videos posted on or after this date")
    ap.add_argument("--json", help="also write the tables to this file")
    a = ap.parse_args()
    result = {}
    if a.tiktok:
        result["tiktok"] = table(load(a.tiktok, a.since), True)
        show(f"TikTok{' since ' + str(a.since) if a.since else ''}", result["tiktok"], True)
    if a.youtube:
        # yt-dlp's flat YouTube listing has no dates, so --since does not apply here.
        result["youtube"] = table(load(a.youtube, None), False)
        show("YouTube long videos (all time)", result["youtube"], False)
    if a.json:
        json.dump(result, open(a.json, "w"), indent=1, default=str)


if __name__ == "__main__":
    main()
