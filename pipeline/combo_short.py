#!/usr/bin/env python3
"""Two-city Short: city A, the 'next stop' tunnel, city B (owner 2026-12-30: instead of re-running released cities,
combine two cities into one Short with the tunnel transition and the subscribe sign).

  python3 pipeline/combo_short.py <cityA> <cityB> "<B display name>" "<B where>" <due ISO with offset> "<title>" "<summary>" "<hashtags>"

No new art: both masters come from the private archive. Each city shows a part of its ride that its own Shorts did
not (season_short.pick_third against the Shorts at 2 s and SHORT2_START). The pieces are joined at 1080p with
pipeline/tunnel_transition.py, with the tunnel's title card redrawn to fit the vertical crop, then cut to 9:16 with
the build's exact vertical settings and given the subscribe card. Prints the Buffer payload like season_short.py.
"""
import hashlib, json, pathlib, secrets, subprocess, sys, tempfile, urllib.request

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
import release_city as R          # noqa: E402
import season_short as S          # noqa: E402
import tunnel_transition as T     # noqa: E402

TAIL, HEAD = 10.8, 10.6           # seconds of A before the tunnel, of B after it -> 25.0 s Short
CX, CW = 656 + 304, 560           # vertical crop centre / usable width at 1080p (crop 608 wide at x=656)


def vertical_title_card(self, name, where):
    """the tunnel's NEXT STOP card, sized to sit inside the 9:16 crop"""
    s = self.s
    im = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    size = 96
    while size > 40:
        f2 = ImageFont.truetype(T.FONT + "InterDisplay-SemiBold.otf", int(size * s))
        if d.textlength(name, font=f2) <= CW * s:
            break
        size -= 4
    f1 = ImageFont.truetype(T.FONT + "Inter-Medium.otf", int(30 * s))
    f3 = ImageFont.truetype(T.FONT + "Inter-Regular.otf", int(32 * s))
    while d.textlength(where, font=f3) > CW * s and f3.size > 18:
        f3 = ImageFont.truetype(T.FONT + "Inter-Regular.otf", f3.size - 2)
    cx, cy = int(CX * s), int(self.H * 0.47)
    for txt, f, y, col in (("N E X T   S T O P", f1, cy - int(100 * s), (246, 196, 120, 255)),
                           (name, f2, cy, (255, 238, 205, 255)), (where, f3, cy + int(84 * s), (225, 215, 195, 235))):
        w = d.textlength(txt, font=f)
        d.text((cx - w / 2, y - f.size * 0.6), txt, font=f, fill=col)
    ln = int(56 * s)
    d.line((cx - ln, cy - int(64 * s), cx + ln, cy - int(64 * s)), fill=(246, 196, 120, 200), width=max(1, int(2 * s)))
    a = np.asarray(im).astype(np.float32)
    glow = cv2.GaussianBlur(a[..., 3], (0, 0), 14 * s) / 255 * 0.55
    return a[..., 2::-1].copy(), a[..., 3:] / 255, glow[..., None]


def master(city):
    D = ROOT / f"output/cities/{city}/illustrated"
    R.fetch_shorts(city, D)
    m = D / f"{city}_illustrated_master.mp4"
    if not m.exists() or R.sha(m) != next(l.split()[0] for l in (D / "SHA256SUMS").read_text().splitlines() if "_master.mp4" in l):
        subprocess.run(["pipeline/fetch_master.sh", city], cwd=ROOT, check=True, stdout=sys.stderr)
    w = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width", "-of", "csv=p=0", str(m)],
                           capture_output=True, text=True, check=True).stdout.strip())
    s2 = float((D / "SHORT2_START").read_text()) if (D / "SHORT2_START").exists() else 100.0
    start, _ = S.pick_third(m, [2.0, s2], w // 1920)
    return m, start


def cut(m, start, dur, out):
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{start:.2f}", "-i", str(m), "-t", f"{dur:.2f}",
                    "-vf", "scale=1920:1080:flags=lanczos", "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", str(out)], check=True)


def songs_for(city, start, dur):
    u = json.loads((ROOT / "data/music/used.json").read_text())[city]
    titles, dur_a = u["titles"], u.get("durations_s", [999])[0]
    return titles[:1] if start + dur <= dur_a - 4 else titles[1:] if start >= dur_a else titles


def main():
    a, b, bname, bwhere, due, title, summary, hashtags = sys.argv[1:9]
    limits = json.loads((ROOT / "publish/limits.json").read_text())
    tmp = pathlib.Path(tempfile.mkdtemp())
    mA, sA = master(a)
    mB, sB = master(b)
    print(f"{a} from {sA:.0f} s, {b} from {sB:.0f} s", file=sys.stderr)
    # tunnel_transition uses the last TAIL s of A before its FADE, and B from FADE on
    cut(mA, sA, TAIL + T.FADE + 0.2, tmp / "a.mp4")
    cut(mB, sB, HEAD + T.FADE + 0.2, tmp / "b.mp4")
    T.Tunnel.title_card = vertical_title_card
    sys.argv = ["tunnel_transition.py", str(tmp / "a.mp4"), str(tmp / "b.mp4"), str(tmp / "h.mp4"), "--next", bname,
                "--where", bwhere, "--tail", str(TAIL), "--head", str(HEAD), "--countdown", "0", "--crf", "14"]
    T.main()
    D = ROOT / f"output/combos"
    D.mkdir(parents=True, exist_ok=True)
    out = D / f"{a}__{b}_vertical.mp4"
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(tmp / "h.mp4"), "-t", str(S.LEN),
                    "-filter_complex", "[0:v]crop=608:1080:656:0,scale=1080:1920:flags=lanczos,fade=t=in:d=0.5,"
                    "fade=t=out:st=24.3:d=0.7[v];[0:a]afade=t=in:d=0.5,afade=t=out:st=24:d=1,loudnorm=I=-16:TP=-1.5:LRA=11,"
                    "alimiter=limit=0.6:level=false,aresample=48000[a]", "-map", "[v]", "-map", "[a]", "-c:v", "libx264",
                    "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
                    "-movflags", "+faststart", str(out)], check=True)
    subprocess.run(["rm", "-rf", str(tmp)])
    subprocess.run(["pipeline/fix_peak.sh", str(out)], cwd=ROOT, check=True, stdout=sys.stderr)
    if subprocess.run([sys.executable, "pipeline/audio_gate.py", str(out)], cwd=ROOT, stdout=subprocess.DEVNULL).returncode:
        sys.exit("audio gate failed")
    built = R.sha(out)
    fc = R.carded(out, short=True)
    want = R.sha(fc)
    key = f"{secrets.token_hex(12)}/{a}__{b}_short.mp4"
    R.cf("PUT", f"lofitrain-delivery/objects/{key}", fc.read_bytes(), "video/mp4")
    fc.unlink()
    url = f"{R.DELIVERY}/{key}"
    got = hashlib.sha256(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "curl/8.5.0"}),
                                                timeout=300).read()).hexdigest()
    if got != want:
        sys.exit("public copy does not match")
    songs = list(dict.fromkeys(songs_for(a, sA, TAIL + T.FADE) + songs_for(b, sB, HEAD + T.FADE)))
    text = "\n\n".join([limits["promotion"]["description_line"], summary + f"\n▶ Ride along live, 24/7: {R.STREAM}",
                        limits["channel_blurb"], R.FOOTAGE + "\n" + R.credit(songs, "Trimmed."), hashtags])
    if "AI" in (text + " " + title).replace("-", " ").split():
        sys.exit("Short text mentions AI")
    print(json.dumps({"city": f"{a}+{b}", "item": "combo_short", "title": title, "text": text, "url": url, "due_at": due,
                      "start_s": [sA, sB], "media_sha256": want, "built_sha256": built, "links_to": R.STREAM,
                      "preview": str(out)}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
