import sys,json
sys.path.insert(0,"/home/user/virtual-train-lofi/pipeline")
from youtube_upload import API, access_token, call
st=json.load(open("/home/user/virtual-train-lofi/publish/live247.json")); tok=access_token()
b=call("GET",f"{API}/youtube/v3/liveBroadcasts?part=status&id={st['broadcast_id']}",tok)["items"][0]["status"]
s=call("GET",f"{API}/youtube/v3/liveStreams?part=status&id={st['stream_id']}",tok)["items"][0]["status"]
h=s.get("healthStatus",{})
print(b["lifeCycleStatus"],s["streamStatus"],h.get("status"),[i.get("type") for i in h.get("configurationIssues",[])])
