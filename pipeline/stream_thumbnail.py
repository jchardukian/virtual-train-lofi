#!/usr/bin/env python3
"""Pick a stream thumbnail automatically and set it on a broadcast (owner 2026-11-26: custom thumbnails, never manual).
  python3 pipeline/stream_thumbnail.py <video.mp4> <broadcast_id> [--out thumb.jpg]
Samples ~40 frames away from tunnels/cards, scores colour + detail + brightness, crops the best to 1280x720 with a small
'LIVE 🚆' badge, uploads it via thumbnails.set."""
import argparse, subprocess, sys, pathlib, json
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
F = "/usr/share/fonts/opentype/inter/"

def frames(video, n=40):
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video],
                             capture_output=True, text=True).stdout)
    for i in range(n):
        t = d * (i + 0.5) / n
        b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.1f}", "-i", video, "-frames:v", "1", "-f", "image2pipe",
                            "-vcodec", "png", "-"], capture_output=True).stdout
        if not b:                                   # a seek that returned nothing: skip it
            continue
        im = cv2.imdecode(np.frombuffer(b, np.uint8), cv2.IMREAD_COLOR)
        if im is not None:
            yield t, im

def score(im):
    h, w = im.shape[:2]
    c = im[int(h * .08):int(h * .92), int(w * .1):int(w * .9)]
    hsv = cv2.cvtColor(c, cv2.COLOR_BGR2HSV).astype(np.float32)
    sat, val = hsv[..., 1].mean() / 255, hsv[..., 2].mean() / 255
    detail = cv2.Laplacian(cv2.cvtColor(c, cv2.COLOR_BGR2GRAY), cv2.CV_32F).var()
    if val < 0.25:                                  # tunnel / dark frame
        return -1
    return sat * 1.5 + min(detail / 400, 1.5) + (0.4 - abs(val - 0.6))

# owner 2026-11-29: "Should never have the same thumbnail twice in a row for all videos". The best-scoring frame was the
# same city every time (Detroit at night). The stream's list.txt (next to the video) says which city every second shows:
# skip the transitions and every city used in the last KEEP stream thumbnails (history kept in the archive).
HIST = "control/pkg/thumb_history.json"
KEEP = 6


def ride_frames(video, per_city=3):
    """(city, frame) candidates taken from each city's own ride file (work/stream/v/<city>.mp4), for the cities in the
    plan beside the video. Not from the stream itself: its timeline does not map exactly to the plan, and ride frames
    never show a tunnel or a 'next stop' card."""
    d = pathlib.Path(video).parent
    plan = d / "plan.json"
    if not plan.exists():
        return []
    v = d.parent / "v"
    out = []
    for c in dict.fromkeys(json.loads(plan.read_text())["order"]):
        f = v / f"{c}.mp4"
        if not f.exists():
            continue
        for k in range(per_city):
            t = 180 * (0.25 + 0.25 * k)
            b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.1f}", "-i", str(f), "-frames:v", "1", "-f", "image2pipe",
                                "-vcodec", "png", "-"], capture_output=True).stdout
            if b:
                im = cv2.imdecode(np.frombuffer(b, np.uint8), cv2.IMREAD_COLOR)
                if im is not None:
                    out.append((c, t, im))
    return out


def _history():
    try:
        import livestream_build as lb
        raw = lb.get(HIST)
        return json.loads(raw) if raw else []
    except BaseException as e:                               # no history yet / offline: just avoid nothing
        print("thumb history unavailable:", e, file=sys.stderr)
        return []


def _save_history(hist):
    try:
        import urllib.request, livestream_build as lb
        req = urllib.request.Request(f"{lb.WORKER}/obj/{HIST}", data=json.dumps(hist[-20:]).encode(), method="PUT",
                                     headers={"X-Key": lb._key(), "User-Agent": "curl/8.5.0"})
        urllib.request.urlopen(req, timeout=60).read()
    except BaseException as e:
        print("thumb history not saved:", e, file=sys.stderr)


def _winter(now=None):
    """owner 2026-12-15 (winter push approved): 1 Dec - 6 Jan the thumbnail prefers a snowy city when the slot has one"""
    import datetime
    d = (now or datetime.datetime.now(datetime.timezone.utc)).date()
    return (d.month == 12) or (d.month == 1 and d.day <= 6)


def _snowy(city):
    try:
        cfg = pathlib.Path(__file__).resolve().parent.parent / f"cities/illustrated/{city}.json"
        return (json.loads(cfg.read_text()).get("weather") or "").lower() == "snow"
    except Exception:
        return False


def make(video, out, avoid_recent=True):
    hist = _history() if avoid_recent else []
    recent = set(hist[-KEEP:])
    rides = sorted(ride_frames(video), key=lambda x: score(x[2]), reverse=True)
    if _winter():                                  # snowy cities first (stable sort keeps the score order inside each group)
        rides.sort(key=lambda x: not _snowy(x[0]))
    city = None
    pick = next(((c, t, im) for c, t, im in rides if score(im) >= 0 and c not in recent), rides[0] if rides else None)
    if pick:
        city, t, im = pick
        best = (t, im)
    else:                                            # no plan beside the video: fall back to frames of the stream itself
        best = max(frames(video), key=lambda x: score(x[1]))
    print(f"thumbnail: {city or '?'} (avoiding {sorted(recent)})", file=sys.stderr)
    if avoid_recent and city:
        _save_history(hist + [city])
    im = cv2.resize(best[1], (1280, 720), interpolation=cv2.INTER_AREA)
    pil = Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)).convert("RGBA")
    ov = Image.new("RGBA", pil.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    f = ImageFont.truetype(F + "InterDisplay-SemiBold.otf", 46)
    d.rounded_rectangle((1060, 36, 1244, 104), radius=18, fill=(220, 30, 40, 235))
    d.text((1082, 44), "LIVE", font=f, fill=(255, 255, 255, 255))
    Image.alpha_composite(pil, ov).convert("RGB").save(out, quality=92)
    return best[0]

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("broadcast"); ap.add_argument("--out", default="/tmp/stream_thumb.jpg")
    a = ap.parse_args()
    t = make(a.video, a.out)
    from youtube_upload import API, access_token, call
    call("POST", f"{API}/upload/youtube/v3/thumbnails/set?videoId={a.broadcast}", access_token(),
         data=open(a.out, "rb").read(), headers={"Content-Type": "image/jpeg"})
    print(json.dumps({"broadcast": a.broadcast, "frame_at_s": round(t, 1), "thumbnail": a.out}))

if __name__ == "__main__":
    main()
