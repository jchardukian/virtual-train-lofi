#!/usr/bin/env python3
"""Create a scheduled YouTube live broadcast for a day's stream and print where to send it.

  python3 pipeline/livestream_broadcast.py <date> <start ISO time> [--hours 4] [--title-index N]

Creates (or reuses, by title + start time) a public liveBroadcast with auto-start and auto-stop, a reusable 1080p30
RTMP liveStream, binds them, and writes work/stream/<date>/broadcast.json with the broadcast id, watch URL and the
ingestion URL (which contains the stream key: never print it, never commit it; it is handed to the stream server only).
Title from the owner-approved rotation (publish/limits.json livestream_titles); description from livestream_build.credits.
The saved stream (VOD) stays on the channel as the evergreen long-form.
"""
import argparse, datetime, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
from youtube_upload import API, access_token, call  # noqa: E402
import livestream_build as LB  # noqa: E402


LIVE247 = ROOT / "publish/live247.json"
# 2026-12-12 (owner: show up in search): lead with the phrases people actually type ("lofi train ride", "train window")
TITLE_247 = "Lofi Train Ride 24/7 Live 🚆 Cozy Train Window Around the World | Lofi to Study, Sleep & Relax"
LEAD_247 = ("Lofi Train Ride live 24/7: cozy train window views of cities around the world, with lofi hip hop and "
            "chillhop to study, sleep and relax.")
# owner 2026-12-15 (growth: snowy Shorts pull 5-10x the views; "1 and 2 are approved ... I guess that's still fine"):
# seasonal title + lead from 1 to 26 December, the standard ones the rest of the year. Applied at every slot handover.
XMAS_TITLE = "Christmas Lofi Train Ride 24/7 🎄 Cozy Train Window Around the World | Lofi to Study & Relax"
XMAS_LEAD = ("Cozy Christmas lofi train ride, live 24/7: snowy cities, twinkling city lights and train window views around "
             "the world, with lofi hip hop and chillhop to study, sleep and relax.")


def seasonal(now=None):
    """(title, lead) for the date: Christmas from 1 to 26 December, else the standard ones"""
    d = (now or datetime.datetime.now(datetime.timezone.utc)).date()
    return (XMAS_TITLE, XMAS_LEAD) if d.month == 12 and d.day <= 26 else (TITLE_247, LEAD_247)


def live247(day, start):
    """owner 2026-11-29: one continuous 24/7 stream. One public broadcast that never auto-stops and one reusable
    stream key; every 8-hour slot (alternating servers) pushes into the same key. The first call creates them; later
    calls refresh the description (this slot's music credits) and thumbnail (a different city each time) and write
    work/stream/<day>/broadcast.json with the ingestion URL (stream key: never printed, never committed)."""
    limits = json.loads((ROOT / "publish/limits.json").read_text())
    desc = LB.credits(day)
    desc = desc.replace("Ride the train around the world for eight hours of lofi and chillhop.",
                        "Ride the train around the world, live 24/7, with lofi and chillhop the whole way.")
    desc = desc.replace("The route:", "The route right now:")
    title, lead = seasonal()
    desc = lead + "\n\n" + desc
    if "AI" in desc.replace("-", " ").split() or "AI" in title.split():
        sys.exit("description mentions AI")
    tok = access_token()
    st = json.loads(LIVE247.read_text()) if LIVE247.exists() else None
    if st:
        b = call("GET", f"{API}/youtube/v3/liveBroadcasts?part=snippet,status,contentDetails&id={st['broadcast_id']}", tok)["items"]
        if not b or b[0]["status"]["lifeCycleStatus"] in ("complete", "revoked"):
            print("24/7 broadcast is over; creating a new one", file=sys.stderr)
            st = None
    if not st:
        start_z = datetime.datetime.fromisoformat(start).astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        b = call("POST", f"{API}/youtube/v3/liveBroadcasts?part=snippet,status,contentDetails", tok, {
            "snippet": {"title": title, "description": desc, "scheduledStartTime": start_z},
            "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False},
            "contentDetails": {"enableAutoStart": True, "enableAutoStop": False, "enableDvr": True, "recordFromStart": True,
                               "latencyPreference": "normal", "enableEmbed": False}})
        s = call("POST", f"{API}/youtube/v3/liveStreams?part=snippet,cdn,contentDetails", tok, {
            "snippet": {"title": "lofitrain 24/7"},
            "cdn": {"ingestionType": "rtmp", "resolution": "1080p", "frameRate": "30fps"},
            "contentDetails": {"isReusable": True}})
        call("POST", f"{API}/youtube/v3/liveBroadcasts/bind?id={b['id']}&part=id,contentDetails&streamId={s['id']}", tok)
        st = {"broadcast_id": b["id"], "stream_id": s["id"], "created": start_z, "watch_url": f"https://youtu.be/{b['id']}"}
        LIVE247.write_text(json.dumps(st, indent=1) + "\n")
        pl = limits.get("promotion", {}).get("streams_playlist")
        if pl:
            try:
                call("POST", f"{API}/youtube/v3/playlistItems?part=snippet", tok,
                     {"snippet": {"playlistId": pl, "resourceId": {"kind": "youtube#video", "videoId": b["id"]}}})
            except Exception as e:
                print("NOT ADDED TO PLAYLIST:", e, file=sys.stderr)
        print("created the 24/7 broadcast", file=sys.stderr)
    else:
        cur = b[0]["snippet"]
        call("PUT", f"{API}/youtube/v3/liveBroadcasts?part=snippet", tok, {"id": st["broadcast_id"], "snippet": {
            "title": title, "description": desc, "scheduledStartTime": cur["scheduledStartTime"]}})
        print("description updated for", day, file=sys.stderr)
    import urllib.request
    try:
        img = urllib.request.urlopen(urllib.request.Request(f"{LB.WORKER}/obj/control/pkg/thumb_{day}.jpg",
                                     headers={"X-Key": LB._key(), "User-Agent": "curl/8.5.0"}), timeout=120).read()
        call("POST", f"{API}/upload/youtube/v3/thumbnails/set?videoId={st['broadcast_id']}", tok, data=img,
             headers={"Content-Type": "image/jpeg"})
        print("thumbnail set", file=sys.stderr)
    except Exception as e:
        print("THUMBNAIL NOT SET:", e, file=sys.stderr)
    s = call("GET", f"{API}/youtube/v3/liveStreams?part=cdn&id={st['stream_id']}", tok)["items"][0]
    ing = s["cdn"]["ingestionInfo"]
    out = {"date": day, "title": title, "broadcast_id": st["broadcast_id"], "stream_id": st["stream_id"],
           "scheduled_start": start, "watch_url": st["watch_url"], "rtmp": f"{ing['ingestionAddress']}/{ing['streamName']}",
           "mode": "24/7"}
    d = LB.WORK / day
    d.mkdir(parents=True, exist_ok=True)
    (d / "broadcast.json").write_text(json.dumps(out, indent=1) + "\n")
    log_p = ROOT / "publish/livestream_log.json"
    log = json.loads(log_p.read_text()) if log_p.exists() else []
    log.append({k: v for k, v in out.items() if k != "rtmp"})
    log_p.write_text(json.dumps(log, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "rtmp"}, ensure_ascii=False))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("date"); ap.add_argument("start")
    ap.add_argument("--title-index", type=int)
    ap.add_argument("--separate", action="store_true", help="old mode: a separate broadcast for this slot")
    a = ap.parse_args()
    if not a.separate:
        return live247(a.date, a.start)
    limits = json.loads((ROOT / "publish/limits.json").read_text())
    rot = limits["livestream_titles"]["rotation"]
    log_p = ROOT / "publish/livestream_log.json"
    log = json.loads(log_p.read_text()) if log_p.exists() else []
    title = rot[a.title_index if a.title_index is not None else len(log) % len(rot)]
    desc = LB.credits(a.date)
    if "AI" in desc.replace("-", " ").split() or "AI" in title.split():
        sys.exit("description mentions AI")
    start = datetime.datetime.fromisoformat(a.start).astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    tok = access_token()
    b = call("POST", f"{API}/youtube/v3/liveBroadcasts?part=snippet,status,contentDetails", tok, {
        "snippet": {"title": title, "description": desc, "scheduledStartTime": start},
        "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False},
        "contentDetails": {"enableAutoStart": True, "enableAutoStop": True, "enableDvr": True, "recordFromStart": True,
                           "latencyPreference": "normal", "enableEmbed": False}})
    s = call("POST", f"{API}/youtube/v3/liveStreams?part=snippet,cdn,contentDetails", tok, {
        "snippet": {"title": f"lofitrain {a.date}"},
        "cdn": {"ingestionType": "rtmp", "resolution": "1080p", "frameRate": "30fps"},
        "contentDetails": {"isReusable": True}})
    call("POST", f"{API}/youtube/v3/liveBroadcasts/bind?id={b['id']}&part=id,contentDetails&streamId={s['id']}", tok)
    import urllib.request                                 # automatic custom thumbnail made on the stream server
    try:
        img = urllib.request.urlopen(urllib.request.Request(f"{LB.WORKER}/obj/control/pkg/thumb_{a.date}.jpg",
                                     headers={"X-Key": LB._key(), "User-Agent": "curl/8.5.0"}), timeout=120).read()
        call("POST", f"{API}/upload/youtube/v3/thumbnails/set?videoId={b['id']}", tok, data=img, headers={"Content-Type": "image/jpeg"})
        print("thumbnail set", file=sys.stderr)
    except Exception as e:
        print("THUMBNAIL NOT SET:", e, file=sys.stderr)
    pl = limits.get("promotion", {}).get("streams_playlist")     # owner 2026-11-26: end screens point at this playlist
    if pl:
        try:
            call("POST", f"{API}/youtube/v3/playlistItems?part=snippet", tok,
                 {"snippet": {"playlistId": pl, "resourceId": {"kind": "youtube#video", "videoId": b["id"]}}})
            print("added to the streams playlist", file=sys.stderr)
        except Exception as e:
            print("NOT ADDED TO PLAYLIST:", e, file=sys.stderr)
    ing = s["cdn"]["ingestionInfo"]
    out = {"date": a.date, "title": title, "broadcast_id": b["id"], "stream_id": s["id"], "scheduled_start": start,
           "watch_url": f"https://youtu.be/{b['id']}", "rtmp": f"{ing['ingestionAddress']}/{ing['streamName']}"}
    d = LB.WORK / a.date
    d.mkdir(parents=True, exist_ok=True)
    (d / "broadcast.json").write_text(json.dumps(out, indent=1) + "\n")
    log.append({k: v for k, v in out.items() if k != "rtmp"})
    log_p.write_text(json.dumps(log, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "rtmp"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
