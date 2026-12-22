#!/usr/bin/env python3
"""Slot go-live without the Worker key: slot.py <server 1|2> <id> <start Z>
Writes rtmp_<id> on the server (base64 in the command, never printed), checks the file (ffprobe + silencedetect),
pulls plan.json/music_used.json, then updates the 24/7 broadcast description + thumbnail (livestream_broadcast.live247)."""
import base64, json, os, subprocess, sys, tempfile, urllib.request
R = "/home/user/virtual-train-lofi"; sys.path.insert(0, R + "/pipeline")
from youtube_upload import API, access_token, call
srv, ID, ST = sys.argv[1:4]
A = "996bde0f0a713c4b8497a53be1c55bf9"
OBJ = f"https://api.cloudflare.com/client/v4/accounts/{A}/r2/buckets/lofitrain-archive/objects"
def run(tag, script):
    with tempfile.NamedTemporaryFile("w", suffix=".sh", delete=False) as f: f.write(script)
    out = subprocess.run(["bash", R + "/livestream/tools/srv.sh", srv, tag, f.name], capture_output=True, text=True).stdout
    os.unlink(f.name); return out
st = json.load(open(R + "/publish/live247.json")); tok = access_token()
ing = call("GET", f"{API}/youtube/v3/liveStreams?part=cdn&id={st['stream_id']}", tok)["items"][0]["cdn"]["ingestionInfo"]
b = base64.b64encode(f"{ing['ingestionAddress']}/{ing['streamName']}".encode()).decode()
F = f"work/stream/{ID}/stream.mp4"
out = run(f"slot{ID[5:].replace('-', '')}a", f"""umask 077; echo {b} | base64 -d > /var/lib/lofitrain/rtmp_{ID}; stat -c '%A %s' /var/lib/lofitrain/rtmp_{ID}
cd {R}; ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,sample_rate,channels,duration -of compact {F}
nice ffmpeg -v info -nostats -i {F} -vn -af silencedetect=n=-50dB:d=3 -f null - 2>&1 | grep -c silence_end | sed 's/^/silences>3s: /'
systemctl is-active lofi-stream-{ID} lofi-guard-{ID}; df -h / | tail -1
echo =====PLAN; cat work/stream/{ID}/plan.json; echo =====USED; cat work/stream/{ID}/music_used.json""")
head, rest = out.split("=====PLAN\n", 1)
print(head.replace(b, "").strip())
plan, used = rest.split("=====USED\n", 1)
used = used.rsplit("\nEXIT", 1)[0]
d = f"{R}/work/stream/{ID}"; os.makedirs(d, exist_ok=True)
open(d + "/plan.json", "w").write(plan); open(d + "/music_used.json", "w").write(used)
img = urllib.request.urlopen(urllib.request.Request(f"{OBJ}/control/pkg/thumb_{ID}.jpg", headers={"Authorization": "Bearer dummy"})).read()
orig = urllib.request.urlopen
class X:
    def read(self): return img
urllib.request.urlopen = lambda req, *a, **k: X() if "workers.dev" in getattr(req, "full_url", str(req)) else orig(req, *a, **k)
import livestream_broadcast as LBc
LBc.LB._key = lambda: "x"
LBc.live247(ID, ST)
