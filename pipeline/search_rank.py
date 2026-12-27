"""search_rank.py "query" ... : where Lofi Train POV uploads rank in YouTube search (US, top 50). Weekly; baseline publish/views/search_rank_2026-12-12.json."""
import sys, json, urllib.parse
sys.path.insert(0, "/home/user/virtual-train-lofi/pipeline")
from youtube_upload import access_token, call
A="https://www.googleapis.com/youtube/v3"; t=access_token(); ME="UCLjE-J4o5HSXz1cCokDdZbQ"
res={}
for q in sys.argv[1:]:
    r=call("GET",f"{A}/search?part=snippet&maxResults=50&q={urllib.parse.quote(q)}&regionCode=US&relevanceLanguage=en",t)
    items=r["items"]; pos=[i+1 for i,x in enumerate(items) if x["snippet"]["channelId"]==ME]
    top=[(x["id"].get("kind","").split("#")[1], x["snippet"]["channelTitle"], x["snippet"]["title"][:60], x["snippet"].get("liveBroadcastContent")) for x in items[:8]]
    res[q]={"our_positions":pos,"top":top}
    print(q, "-> ours at", pos or "not in top 50")
print(json.dumps({q: v["our_positions"] for q, v in res.items()}))
