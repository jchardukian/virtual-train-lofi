#!/usr/bin/env python3
"""Extra seasonal Short from an already released city (owner 2026-12-15: winter/Christmas push approved).

Snowy Shorts pull 5-10x the views of the rest (2026-12-15 snapshot: snowy Minneapolis 146 views/day), so during the
season each snowy city gets a third Short cut from a part of its ride that neither of its first two Shorts showed.
No new art: the master comes from the private archive and is cut with the build's exact vertical settings.

  python3 pipeline/season_short.py <city> <due ISO with offset> "<title>" "<summary>" "<hashtags>"

Prints the Buffer payload (title, text, public url, due time, hashes), like release_city.py. The agent creates the post
and logs it to publish/release_log.json with item "season_short".
"""
import hashlib, json, pathlib, secrets, subprocess, sys, urllib.request

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
import release_city as R          # noqa: E402
import remake_short2 as M         # noqa: E402

LEN = M.LEN


def pick_third(master, used, rs):
    """start (s) whose 25 s window differs most from every window already used as a Short"""
    f = M.frames(master, rs)
    dur = len(f) / M.FPS
    n = (LEN - 5) * M.FPS
    best, best_t = -1.0, None
    for t in range(20, int(dur - LEN - 3)):
        a = t * M.FPS
        d = min(float(np.abs(f[a:a + n] - f[int(u * M.FPS):int(u * M.FPS) + n]).mean()) for u in used)
        if d > best:
            best, best_t = d, t
    return float(best_t), best


def main():
    city, due, title, summary, hashtags = sys.argv[1:6]
    # owner 2026-12-22: snowy winter Shorts through January. --round N cuts the N-th extra window (round 1 = the
    # December season Short); every earlier round's window counts as used, so each round shows a new part of the ride.
    rnd = int(sys.argv[sys.argv.index("--round") + 1]) if "--round" in sys.argv else 1
    limits = json.loads((ROOT / "publish/limits.json").read_text())
    used_music = json.loads((ROOT / "data/music/used.json").read_text())[city]
    D = ROOT / f"output/cities/{city}/illustrated"
    R.fetch_shorts(city, D)                                   # SHA256SUMS + SHORT2_START of the current build
    m = D / f"{city}_illustrated_master.mp4"
    if not m.exists() or R.sha(m) != next(l.split()[0] for l in (D / "SHA256SUMS").read_text().splitlines() if "_master.mp4" in l):
        subprocess.run(["pipeline/fetch_master.sh", city], cwd=ROOT, check=True, stdout=sys.stderr)
    w, h = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height",
                                    "-of", "csv=p=0", str(m)], capture_output=True, text=True, check=True).stdout.strip().split(","))
    rs = w // 1920
    s2 = float((D / "SHORT2_START").read_text()) if (D / "SHORT2_START").exists() else 100.0
    used = [2.0, s2]
    for _ in range(rnd - 1):
        used.append(pick_third(m, used, rs)[0])
    start, diff = pick_third(m, used, rs)
    print(f"{city}: season Short starts at {start:.0f} s (diff {diff:.1f} vs Shorts at 2 and {s2:.0f} s)", file=sys.stderr)
    out = D / f"{city}_illustrated_vertical_season{'' if rnd == 1 else rnd}.mp4"
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", str(start), "-i", str(m), "-t", str(LEN),
                    "-filter_complex", f"[0:v]crop={608 * rs}:{h}:{656 * rs}:0,scale=1080:1920:flags=lanczos,fade=t=in:d=0.5,"
                    "fade=t=out:st=24.3:d=0.7[v];[0:a]afade=t=in:d=0.5,afade=t=out:st=24:d=1,loudnorm=I=-16:TP=-1.5:LRA=11,"
                    "alimiter=limit=0.6:level=false,aresample=48000[a]", "-map", "[v]", "-map", "[a]", "-c:v", "libx264",
                    "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
                    "-movflags", "+faststart", str(out)], check=True)
    subprocess.run(["pipeline/fix_peak.sh", str(out)], cwd=ROOT, check=True, stdout=sys.stderr)
    if subprocess.run([sys.executable, "pipeline/audio_gate.py", str(out)], cwd=ROOT, stdout=subprocess.DEVNULL).returncode:
        sys.exit("audio gate failed")
    built = R.sha(out)
    fc = R.carded(out, short=True)
    want = R.sha(fc)
    key = f"{secrets.token_hex(12)}/{city}_short_season{'' if rnd == 1 else rnd}.mp4"
    R.cf("PUT", f"lofitrain-delivery/objects/{key}", fc.read_bytes(), "video/mp4")
    fc.unlink()
    url = f"{R.DELIVERY}/{key}"
    got = hashlib.sha256(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "curl/8.5.0"}),
                                                timeout=300).read()).hexdigest()
    if got != want:
        sys.exit("public copy does not match")
    titles, dur_a = used_music["titles"], used_music.get("durations_s", [999])[0]
    songs = titles[:1] if start + LEN <= dur_a - 4 else titles[1:] if start >= dur_a else titles
    text = "\n\n".join([limits["promotion"]["description_line"], summary + f"\n▶ Ride along live, 24/7: {R.STREAM}",
                        limits["channel_blurb"], R.FOOTAGE + "\n" + R.credit(songs, "Trimmed."), hashtags])
    if "AI" in (text + " " + title).replace("-", " ").split():
        sys.exit("Short text mentions AI")
    print(json.dumps({"city": city, "item": "season_short" if rnd == 1 else f"winter_short_{rnd}", "title": title, "text": text, "url": url, "due_at": due,
                      "start_s": start, "media_sha256": want, "built_sha256": built, "links_to": R.STREAM,
                      "preview": str(out)}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
