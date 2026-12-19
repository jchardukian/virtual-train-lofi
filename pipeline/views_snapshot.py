#!/usr/bin/env python3
"""Once a day: save every upload's views/likes to publish/views/<YYYY-MM-DD>.json (YouTube Data API only; the
Analytics API is not available). Comparing days shows which titles, cities and times keep gaining views."""
import datetime, json, pathlib, sys, urllib.request
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
import youtube_upload as y

out = ROOT / f"publish/views/{datetime.date.today().isoformat()}.json"
if out.exists():
    sys.exit(0)
t = y.access_token()
g = lambda u: json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"Authorization": "Bearer " + t}), timeout=30))
ch = g("https://www.googleapis.com/youtube/v3/channels?part=statistics,contentDetails&mine=true")["items"][0]
ids, tok = [], ""
while True:
    r = g(f"https://www.googleapis.com/youtube/v3/playlistItems?part=contentDetails&maxResults=50&playlistId={ch['contentDetails']['relatedPlaylists']['uploads']}&pageToken={tok}")
    ids += [i["contentDetails"]["videoId"] for i in r["items"]]
    tok = r.get("nextPageToken")
    if not tok:
        break
vids = {}
for i in range(0, len(ids), 50):
    for v in g("https://www.googleapis.com/youtube/v3/videos?part=snippet,statistics&id=" + ",".join(ids[i:i + 50]))["items"]:
        vids[v["id"]] = {"title": v["snippet"]["title"], "published": v["snippet"]["publishedAt"],
                         "views": int(v["statistics"].get("viewCount", 0)), "likes": int(v["statistics"].get("likeCount", 0))}
out.write_text(json.dumps({"taken": datetime.datetime.utcnow().isoformat() + "Z", "channel": ch["statistics"], "videos": vids},
                          indent=1, ensure_ascii=False) + "\n")
print(out)
# 2026-12-12: Buffer can't set tags, so tag any new uploads for search as part of the daily snapshot
try:
    import seo_tag_shorts
    seo_tag_shorts.main()
except Exception as e:
    print("tagging skipped:", e)
