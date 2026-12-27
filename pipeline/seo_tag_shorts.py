"""Tag new uploads for search (owner 2026-12-12: "we're invisible to non subscribers").

Shorts go out through Buffer, which cannot set tags or the video language, so each Short arrives with neither.
Run once a day (with views_snapshot.py): every public upload with no tags gets city + search tags and English as
its title/audio language. Titles and descriptions are never changed here.
Tags come from YouTube autocomplete research (2026-12-12): "lofi train ride", "train window", "cozy lofi", ...
"""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from youtube_upload import access_token, call

A = "https://www.googleapis.com/youtube/v3"
ROOT = Path(__file__).resolve().parent.parent
BASE = ["lofi", "lofi train", "lofi train ride", "train window", "train ride", "cozy lofi", "chillhop", "lofi hip hop",
        "study music", "sleep music", "relaxing music", "train pov", "lofi train pov"]


def city_names():
    """hashtag -> display name, from publish/meta/<city>.json (falls back to the file name)."""
    m = {}
    for f in (ROOT / "publish/meta").glob("*.json"):
        try:
            j = json.loads(f.read_text())
        except Exception:
            continue
        name = j.get("name") or f.stem.replace("_", " ").title()
        m[(j.get("hashtag") or f.stem.replace("_", "")).lower()] = name
    return m


def main(dry=False):
    t = access_token(); names = city_names()
    up = call("GET", f"{A}/channels?part=contentDetails&mine=true", t)["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    r = call("GET", f"{A}/playlistItems?part=contentDetails&maxResults=50&playlistId={up}", t)   # newest 50 is plenty daily
    ids = [i["contentDetails"]["videoId"] for i in r["items"]]
    vids = call("GET", f"{A}/videos?part=snippet,status&id={','.join(ids)}", t)["items"]
    n = 0
    for v in vids:
        sn = v["snippet"]
        if sn.get("tags") or v["status"]["privacyStatus"] != "public" or sn.get("liveBroadcastContent") != "none":
            continue
        cities = [names.get(h.lower(), h) for h in re.findall(r"#(\w+)", sn["title"]) if h.lower() not in ("lofi", "shorts")]
        extra = [x for c in cities for x in (f"{c.lower()} lofi", f"{c.lower()} train", c.lower())]
        sn["tags"] = list(dict.fromkeys(extra + BASE + (["shorts"] if "#shorts" in sn["title"].lower() else [])))[:30]
        sn["defaultLanguage"] = sn["defaultAudioLanguage"] = "en"
        body = {"id": v["id"], "snippet": {k: sn[k] for k in ("title", "description", "categoryId", "tags",
                                                               "defaultLanguage", "defaultAudioLanguage")}}
        if not dry:
            call("PUT", f"{A}/videos?part=snippet", t, body)
        n += 1; print("tagged", v["id"], sn["title"])
    print(n, "tagged")


if __name__ == "__main__":
    main(dry="--dry" in sys.argv)
