"""Find outlier TikToks: videos that beat their own creator's usual views by a wide margin.

A video's score is its views divided by the median views of that creator's videos in the same window, so a
huge account and a small one are judged on the same scale. Sort by the score, never by raw views.

    python3 tools/outliers.py studentcreator1 techcareers_za mulanga_mj --days 30 --min 3
    python3 tools/outliers.py --file tiktok.json --days 365        # a profile already saved with yt-dlp -J

Each handle is fetched with `yt-dlp --flat-playlist -J https://www.tiktok.com/@<handle>`.
Paid posts (#ad, sponsored) are left out. Pinned videos can't be told apart in this data, so a very old video
outside the window is ignored by the date filter rather than by its pin.
"""

import argparse
import datetime as dt
import json
import re
import statistics as st
import subprocess

AD = re.compile(r"#ad\b|#sponsored|sponsored|paid partnership|#partner", re.I)


def fetch(handle):
    out = subprocess.run(
        ["yt-dlp", "--flat-playlist", "-J", "--no-warnings", f"https://www.tiktok.com/@{handle}"],
        capture_output=True, text=True, timeout=600,
    )
    if out.returncode != 0:
        raise SystemExit(f"Couldn't fetch @{handle}: {out.stderr.strip()[-300:]}")
    return json.loads(out.stdout)


def videos(data, handle, since):
    rows = []
    for e in data.get("entries", []):
        ts, views = e.get("timestamp"), e.get("view_count")
        title = e.get("title") or e.get("description") or ""
        if not ts or views is None or AD.search(title):
            continue
        posted = dt.datetime.fromtimestamp(ts, dt.timezone.utc)
        if posted < since:
            continue
        rows.append({
            "handle": handle, "posted": posted, "views": views, "title": title,
            "saves": e.get("save_count") or 0, "shares": e.get("repost_count") or 0,
            "url": e.get("url") or e.get("webpage_url") or f"https://www.tiktok.com/@{handle}/video/{e.get('id')}",
        })
    return rows


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("handles", nargs="*", help="TikTok handles, without @")
    p.add_argument("--file", action="append", default=[], help="a saved yt-dlp -J profile (repeatable)")
    p.add_argument("--days", type=int, default=30, help="only videos posted in the last N days (default 30)")
    p.add_argument("--min", type=float, default=3.0, help="only show videos at least this many times the median")
    p.add_argument("--top", type=int, default=30)
    p.add_argument("--skip", help="leave out videos whose caption matches this regex (e.g. known paid posts: 'axe|blemish')")
    a = p.parse_args()

    since = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=a.days)
    sources = [(h.lstrip("@"), fetch(h.lstrip("@"))) for h in a.handles]
    for f in a.file:
        data = json.load(open(f))
        sources.append((data.get("uploader") or data.get("title") or f, data))

    found = []
    for handle, data in sources:
        rows = videos(data, handle, since)
        if len(rows) < 5:
            print(f"@{handle}: only {len(rows)} videos in the last {a.days} days, skipped")
            continue
        median = st.median(r["views"] for r in rows)
        for r in rows:
            r["median"], r["score"] = median, r["views"] / max(median, 1)
        found += [r for r in rows if r["score"] >= a.min and not (a.skip and re.search(a.skip, r["title"], re.I))]

    found.sort(key=lambda r: -r["score"])
    print(f"\n## Outliers, last {a.days} days (at least {a.min:g}× the creator's median)\n")
    print("| Score | Creator | Posted | Views | Creator median | Saved | Shared | Video |")
    print("|---|---|---|---|---|---|---|---|")
    for r in found[: a.top]:
        title = re.sub(r"\s+", " ", r["title"])[:60].replace("|", "/")
        print(f"| {r['score']:.1f}× | @{r['handle']} | {r['posted']:%d %b} | {r['views']:,} | {int(r['median']):,} "
              f"| {r['saves'] / max(r['views'], 1):.1%} | {r['shares'] / max(r['views'], 1):.1%} | [{title}]({r['url']}) |")
    if not found:
        print("No outliers in this window.")


if __name__ == "__main__":
    main()
