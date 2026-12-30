#!/usr/bin/env python3
"""A Short cut at a chosen start with a bottom-anchored zoom (owner 2026-12-30: fix Savannah and Salt Lake City).

Some rides have a low skyline: the build's full-height 9:16 crop shows ~60-75% sky (Salt Lake City, Savannah). A crop
anchored on the window sill and zoomed in by --zoom keeps the sill and the city and drops the empty top of the sky
(and, for Savannah, the viaduct span that floated across it). Masters are 4K, so a zoom up to ~1.6 still has more
source pixels than the 1080x1920 output.

  python3 pipeline/zoom_short.py <city> <item> <start_s> <zoom> <due ISO> "<title>" "<summary>" "<hashtags>"

Prints the Buffer payload like season_short.py.
"""
import hashlib, json, secrets, subprocess, sys, urllib.request

sys.path.insert(0, __import__("os").path.dirname(__file__))
import release_city as R          # noqa: E402
import combo_short as C           # noqa: E402

LEN = 25


def main():
    city, item, start, zoom, due, title, summary, hashtags = sys.argv[1:9]
    start, zoom = float(start), float(zoom)
    limits = json.loads((C.ROOT / "publish/limits.json").read_text())
    m, _ = C.master(city)
    w, h = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height",
                                    "-of", "csv=p=0", str(m)], capture_output=True, text=True, check=True).stdout.strip().split(","))
    rs = w / 1920
    cw, ch = int(608 * rs / zoom) // 2 * 2, int(h / zoom) // 2 * 2
    cx, cy = int(960 * rs - cw / 2), h - ch
    out = m.with_name(f"{city}_illustrated_vertical_{item}.mp4")
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", str(start), "-i", str(m), "-t", str(LEN),
                    "-filter_complex", f"[0:v]crop={cw}:{ch}:{cx}:{cy},scale=1080:1920:flags=lanczos,fade=t=in:d=0.5,"
                    "fade=t=out:st=24.3:d=0.7[v];[0:a]afade=t=in:d=0.5,afade=t=out:st=24:d=1,loudnorm=I=-16:TP=-1.5:LRA=11,"
                    "alimiter=limit=0.6:level=false,aresample=48000[a]", "-map", "[v]", "-map", "[a]", "-c:v", "libx264",
                    "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
                    "-movflags", "+faststart", str(out)], check=True)
    subprocess.run(["pipeline/fix_peak.sh", str(out)], cwd=C.ROOT, check=True, stdout=sys.stderr)
    if subprocess.run([sys.executable, "pipeline/audio_gate.py", str(out)], cwd=C.ROOT, stdout=subprocess.DEVNULL).returncode:
        sys.exit("audio gate failed")
    built = R.sha(out)
    fc = R.carded(out, short=True)
    want = R.sha(fc)
    key = f"{secrets.token_hex(12)}/{city}_{item}.mp4"
    R.cf("PUT", f"lofitrain-delivery/objects/{key}", fc.read_bytes(), "video/mp4")
    fc.unlink()
    url = f"{R.DELIVERY}/{key}"
    got = hashlib.sha256(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "curl/8.5.0"}),
                                                timeout=300).read()).hexdigest()
    if got != want:
        sys.exit("public copy does not match")
    text = "\n\n".join([limits["promotion"]["description_line"], summary + f"\n▶ Ride along live, 24/7: {R.STREAM}",
                        limits["channel_blurb"], R.FOOTAGE + "\n" + R.credit(C.songs_for(city, start, LEN), "Trimmed."), hashtags])
    if "AI" in (text + " " + title).replace("-", " ").split():
        sys.exit("Short text mentions AI")
    print(json.dumps({"city": city, "item": item, "title": title, "text": text, "url": url, "due_at": due, "start_s": start,
                      "zoom": zoom, "media_sha256": want, "built_sha256": built, "links_to": R.STREAM, "preview": str(out)},
                     ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
