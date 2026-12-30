# Current build + stream plan (supersedes the hourly check-in text where they differ) — 2026-11-25 05:20Z

Server 2 (177531685): run7 (paris los_angeles miami las_vegas istanbul hallstatt) -> run8 (chicago, new art)
-> lofi-stream-1126 (livestream/stream_day.sh 2026-11-26 2026-11-26T04:15:00Z; log stream_2026-11-26.log;
prints 'STREAM FILE READY', then waits for /var/lib/lofitrain/rtmp_2026-11-26 and streams at the start time)
-> run9 rebuilds after the stream file is ready (singapore rio san_francisco amsterdam new_orleans cairo seattle san_antonio).
Server 1 (177414097): run6..run9 main list -> run10 rebuilds (kansas_city dubai detroit london anchorage barcelona bangkok charleston boston) -> run11 (vancouver austin san_diego savannah washington_dc nyc).

Stream 1: Wed Nov 25 10:15pm CST = 04:15Z Nov 26, built and sent from SERVER 2.
- When STREAM FILE READY: server 2 PUTs a ~90 s preview + plan.json + music_used.json to control/pkg/; copy plan/music_used to
  work/stream/2026-11-26/ here; send the owner the preview.
- From ~04:05Z Nov 26 poll until live streaming is enabled, run `python3 pipeline/livestream_broadcast.py 2026-11-26 <start>`,
  write the rtmp URL from work/stream/2026-11-26/broadcast.json to server 2 /var/lib/lofitrain/rtmp_2026-11-26 (never print/commit).
- Tell the owner the watch link once live.
Stream 2: Thu Nov 26 7-11pm CST = 01:00Z Nov 27 (day 2026-11-27): stream_day.sh on whichever server is free.
Server 2 is now PERMANENT (owner 2026-11-26, review late Jan 2027). Never delete it.

## Standing rules (owner 2026-11-25: get it right the first time)
1. Nothing is queued until `pipeline/preflight.py <city>` passes ON THE SERVER that will build it (art, music, test render).
2. Every change to a running system is verified by reading back its actual state (running processes, file contents) — never assumed.
3. Waiting systemd jobs read their script once at start: to change a queued list, rewrite the script AND restart the unit, then verify with pgrep.
4. Every sheet is reviewed before release; anything questionable is fixed before it builds, not after.
5. Morning report: facts only — what is done, what is not, the time it will be done.

## Content plan (owner 2026-11-25) — see publish/limits.json content_plan
- Daily until every city is posted (~50 days): 1 city long-form 11:00 CT + 2 Shorts 14:30/20:30 CT, plus 1 livestream.
- After that: if a new city batch exists, keep going with it; otherwise no more 5-min long-forms — Shorts ending with the tunnel + 1 livestream per day.

## 2026-11-25 19:10Z — street speed fix (owner: street row raced past the skyline, sky showing through in SF)
- Renderer: STREET_SPEED 7 px/s (owner: almost the skyline pace of 5); close-ups off at this speed. Every city rebuilds with it.
- Server 1: run10 (paris nyc kansas_city dubai detroit london anchorage barcelona bangkok charleston boston) -> run11 (vancouver austin san_diego savannah washington_dc) -> run12 (chicago miami las_vegas atlanta banff cape_town edinburgh hallstatt hong_kong honolulu istanbul kyoto lake_bled lisbon los_angeles marrakech)
- Server 2: lofi-stream-1126 (stream 1, built from current versions) -> run9 (singapore rio san_francisco amsterdam new_orleans cairo seattle san_antonio) -> run10 (mexico_city minneapolis nashville philadelphia phoenix_sedona pittsburgh portland_maine prague reykjavik salt_lake_city santorini seoul sydney tokyo venice)
- Releases from now on use the slowed versions (KC/Dubai/Detroit rebuild early in server 1 run10).

## Decisions 2026-11-25 19:20Z (owner: figure it out, stop asking)
- Stream 1 runs tonight 10:15pm CST as planned (current versions). After it ends, set its saved VOD to PRIVATE so only the corrected (slow-street) versions become evergreen.
- From stream 2 on, streams use only rebuilt (slow-street) cities; stream_day.sh exclude list = cities not yet rebuilt.
- Scheduled long-forms built at the old speed (amsterdam Nov 26, new_orleans Nov 27, cairo Nov 28, seattle Nov 29, san_antonio Nov 30) are swapped with replace_release.py as each rebuild finishes (server 2 run9), then their Buffer posts edited. Do not ask the owner.
- Every city: render and review a moving clip (not only stills) before release.

## 2026-11-25 19:40Z — quality gates now enforced
- preflight.py checks: art + music present, test render, street speed <= cap, see-through gaps (unless gaps_ok reviewed).
- Renderer: street rows (incl. river rows) and close-ups capped at 32 px/s; the fast blurred tree sweep at section changes is OFF.
- After ANY renderer change: verify on each server that builds already running started after the code file changed (ps lstart vs stat); restart those that didn't.
- Before release: pull the city, watch a 20 s moving clip (pipeline output 720p preview) — not just the sheet.

## 2026-11-25 21:40Z — SINGLE LAYER (owner): one picture per city, ~40-50% sky, no street row, no close-ups
- pipeline/single_layer.py converted all 55 configs (backups *.two_layer.json). All rebuild.
- Server 1: unit lofi-build-single (log lofi-build-single.log): kansas_city dubai detroit amsterdam new_orleans cairo seattle san_antonio san_francisco chicago london anchorage barcelona bangkok charleston boston vancouver austin san_diego savannah washington_dc paris nyc miami las_vegas atlanta banff
- Server 2: lofi-stream-1126 (tonight) then lofi-build-single: singapore rio cape_town edinburgh hallstatt hong_kong honolulu istanbul kyoto lake_bled lisbon los_angeles marrakech mexico_city minneapolis nashville philadelphia phoenix_sedona pittsburgh portland_maine prague reykjavik salt_lake_city santorini seoul sydney tokyo venice
- Tonight's stream uses the old two-layer versions; make its VOD private after it ends.
- Swap scheduled long-forms (amsterdam..san_antonio) to single-layer versions as they finish.

## GO-LIVE CHECKLIST (mandatory, every stream) — owner 2026-11-26: double check everything
Before the public start time:
1. Stream file: ffprobe shows h264 1920x1080 30fps AND aac 48000 Hz stereo; silencedetect finds no gap > 3 s.
2. Watch 3 random 20 s clips from the file (incl. one tunnel): picture right, music audible.
3. 20 minutes before start: run a PRIVATE test broadcast for 2 minutes from the same server/command; API must show
   streamStatus active, health good, NO configurationIssues (audio sample rate, resolution, bitrate). Then end it and delete it.
4. Create the public broadcast; start; within 2 minutes re-check API health has no configurationIssues.
5. Only then tell the owner it is live, with the link.
If any step fails: fix it before the start time, never after.

## Streams from Sat Nov 28: three 8-hour streams per day, 24/7 (owner-approved, both servers kept)
Slots CST: 8am-4pm, 4pm-12am, 12am-8am. Each needs its own file (~7-8 h build) — build each one at least 12 h ahead,
alternate servers. Thu Nov 26 7pm stream and Fri Nov 27 streams: 8 h each from the rebuilt cities as available.

## Next phase (owner 2026-11-26): plan the next 50 cities + more songs — WAIT one week: review ~Sun Dec 6 with a performance summary first
Only after: all 55 final cities built and checked, daily releases running hands-off, the three daily streams running
24/7 without intervention for at least a day. Then bring the owner a short plan: proposed 50 cities (variety of
regions, seasons, times of day; no repeats), art cost estimate (~$1.10 per city in OpenAI images, needs the owner's
approval of the total), song plan (structured songs via pipeline/el_song.py, ElevenLabs credits remaining, needs the
owner's OK), build time on the two servers.
- Owner changed this: run everything for a week first. On ~Sun Dec 6 send a one-week summary (views, watch time,
  subscribers, best/worst cities, Short title styles, stream titles/times by viewers) before any new-cities plan.

## Promotion (owner approved all three, 2026-11-26)
- Card: pipeline/promo_card.py burns the 'Departing daily' card into the UPLOADED long-form (last 10 s) and Shorts
  (last 4 s); release_city.py and replace_release.py do it automatically. Built city files and streams stay clean.
- Description line (first line of every long-form description AND every Shorts caption in Buffer):
  "Departing daily: live train rides around the world, 24/7 → youtube.com/@LofiTrainPOV/streams"
- End screens: owner adds in YouTube Studio (no API): Subscribe + playlist "Live Train Rides 🚆 24/7 Lofi"
  (PLbQ1U8WIvfRE). livestream_broadcast.py adds every new broadcast to that playlist.

## Automated stream schedule (set up 2026-11-26)
Slots CST: Fri Nov 27 8am-4pm and 4pm-12am, then from Sat 12am: 12am-8am, 8am-4pm, 4pm-12am every day (24/7).
Stream id = <date>-<HHMM CST> (e.g. 2026-11-27-0800). Scheduled task "Stream slot" fires at 05:25/13:25/21:25 UTC:
 1. go-live for the slot starting at the next :00 UTC (if one is planned): GO-LIVE CHECKLIST above, then
    pipeline/livestream_broadcast.py <id> <start UTC> and write /var/lib/lofitrain/rtmp_<id> on the building server
    (never print it); health check; message the owner the link only when the stream is healthy (first few days; later
    only problems).
 2. start the build for the slot 16 h later (>= 12 h ahead): even slot index = server 1, odd = server 2 (slot index =
    hours since 2026-11-27T14:00Z / 8). Exclude file = every city not in publish/stream_ok.json; rebuild stream.tgz if
    pipeline/livestream_build.py changed. Unit lofi-stream-<id>: MINUTES=480 TRANS_JOBS=2 nice -n 10 stream_day.sh.
 3. clean up the stream that ended: delete work/stream/<id>/ on its server (keep the VOD on YouTube, public, evergreen),
    delete /var/lib/lofitrain/rtmp_<id>; prune work/stream/t files older than 3 days.
Lessons 2026-11-26 (first slot build):
- A 4K city build uses ~7 GB of the 7.7 GB RAM: NEVER run a stream build next to one. Before starting a stream build
  on a server, stop that server's city build units (waiters first, then the running one) and queue every city not yet
  rebuilt (no control/built/<c>.json) on the OTHER server, after its current queue.
- Each stream build runs a private copy: cp livestream/stream_day.sh /usr/local/bin/stream_day_<id>.sh and run that
  (stream_day.sh re-extracts stream.tgz over the repo copy at start; a running bash must never have its file replaced).
  The 2026-11-27-0800 run on server 1 still uses the repo path: do NOT change livestream/stream_day.sh before it ends
  (2026-11-27T22:00Z).
- Every stream gets a cleanup watcher (unit lofi-cleanup-<id>) that deletes work/stream/<id>/stream.mp4, audio.m4a and
  /var/lib/lofitrain/rtmp_<id> 1 min after 'STREAM ENDED' (a 22 GB file per stream; server disk is ~75 GB).
- Timing (server 2, 8 h stream): prep ~10 min/city if not cached, transitions ~34/h with 3 jobs, audio ~2.3 h,
  assemble (full re-encode at 6 Mbps) ~2.5 h.
- Before livestream_broadcast.py: fetch control/pkg/<id>_plan.json and <id>_music_used.json into work/stream/<id>/
  (the description is built from them). Python requests to the Worker need a 'User-Agent: curl/8.5.0' header.
- Private test broadcasts need recordFromStart True (new channels may not disable recording).
- 2026-11-27: Ubuntu's daily unattended upgrade (06:16Z/06:30Z) restarted our systemd-run units through needrestart:
  stream 2 stopped 2.5 h early, a city build was OOM-killed, the 0800 stream build restarted. Disabled on BOTH servers:
  unattended-upgrades.service, apt-daily.timer, apt-daily-upgrade.timer; needrestart set to list-only
  (/etc/needrestart/conf.d/99-lofitrain.conf). Any new server needs the same before it runs anything.
- 2026-11-27: a trickling download hung stream prep for 2 h (urllib timeout is per read). get() now uses curl with
  --max-time 900 and 4 attempts. Never list server processes with full arguments (ps args / --forest): the agent's
  own curl carries the control key; list by name only (pgrep -c, ps -o comm).
- 2026-11-27 ~10:00Z: server 2's downloads THROUGH THE WORKER dropped to ~30 KB/s (server 1: 74 MB/s; server 2's general
  internet: 87 MB/s). Before starting a stream build on a server, time one 90 MB part download through the Worker; if it
  is under 5 MB/s, build that slot on the other server, or start it with only the rides already in work/stream/v
  (exclude everything else) and a stream_day copy without the stream.tgz download line. The 1600 build ran that way.
- 2026-11-27: tunnel_transition.py never deleted its temp dir (~70 MB each; 7-17 GB per server). Fixed (rmtree).
  Cleaning /tmp: NEVER `find /tmp -maxdepth 1 -name 'tmp*'` (it matches /tmp itself and deletes it); use
  `find /tmp -mindepth 1 -maxdepth 1 -name 'tmp*' ...`. /tmp was deleted on both servers by that and recreated (1777).

## 2026-11-27 evening: streams were stuck on old rides
- Stream prep reused any ride already in work/stream/v, so cities rebuilt at 5x / 3 min kept streaming their old 5-minute ride
  (the 1600 and 0000 streams on Nov 27 are mostly old rides). Fixed: prep now stores the archive master's sha next to each ride
  (v/<city>.sha) and refetches when the archive holds a different master. The first build after the fix refetches every ride once.
- Worker downloads are fast again (20:50Z test: server 2 ~3 MB/s, server 1 ~0.7 MB/s), so normal stream.tgz refresh + fetching works;
  time a download before each build anyway and fall back to cached rides only if it is slow again.
- City builds on server 2 take ~25 min each (Detroit 1509 s).
- 2026-11-27 ~21:50Z lessons:
  * The agent loop on a server can take 2-3 minutes per pass (it re-uploads every log). A second PUT to cmd.json/cmd2.json
    before the first command was picked up REPLACES it silently (the private test broadcast got lost that way). Have each
    command PUT a control/out<n>/<id>.start marker first and wait for it before sending the next command.
  * Opening paintings: the renderer scales them to 2200 px wide and crops ~13% top and bottom; the window frame hides a bit
    more, so the top ~16% of the painting is never seen. 36 of 46 openings had towers/spires/peaks/palms crossing that line
    (Anchorage, Atlanta, Austin and Detroit made it into builds). Removed from 36 configs; kept: cape_town, edinburgh,
    istanbul, lake_bled, las_vegas, reykjavik, salt_lake_city, san_diego, singapore, sydney. Check any new opening this way.
  * stream_ok cut to 13 cities whose openings are fine; re-add each city after its rebuild passes the in-motion check.
  * stream_day.sh now waits for >= 25 GB free before assembling (the previous stream file on that server is only deleted
    when that stream ends).
  * City rebuild queue: server 1 unit lofi-build-q1x (47 cities, waits for its 0000 stream file). The 05:25Z slot run must
    move what is left to server 2 AFTER server 2's 2026-11-28-0800 STREAM FILE READY (its assembly waits for disk until ~06:01Z).
- 2026-11-27 23:50Z: the plan step ignored the exclude list (it used every ride in work/stream/v), so excluded cities
  (old Dubai on Fri 8am, Detroit/Kansas City/... in the Fri 4pm and Sat 12am files) still aired. Fixed: stream_day.sh passes
  the stream list to `plan`, which logs "plan cities: ... | missing: ...". Check that line in every stream log.
- 2026-11-28 03:50Z: Hallstatt 3-min passes for streams (sky ~55%), but the church sprite shows twice in one window at
  times; consider an art touch-up (one church) before its own daily release.
- 2026-11-28 ~14:50Z: owner saw the videos as "kinda shaky". Measured: the scenery moved in whole-pixel steps (1, 1, 0.35 px
  per frame at 1080p, a stutter 10x a second) plus a deliberate up-and-down "train bob" (~4.6 px range). Fixed in
  illustrated_city.py: sub-pixel scrolling (strip_s/over_s, premultiplied column blend) for backdrop, bands, landmarks and
  sky; bob off by default ("bob": true in a config turns it back on). Measured after: dx std 0.06 px (was 0.31), dy 0.
  Every city needs a re-render to get it; publish/smoothness_before_after.mp4 shows the difference.
  Rollout: built markers cleared for all 55; server 1 unit lofi-build-q1z rebuilds all 55 smooth (scheduled releases first:
  seattle san_antonio amsterdam dubai detroit austin anchorage, then the 21 never rebuilt, then the rest). Swap each
  scheduled video (replace_release.py + both Buffer posts) as its smooth build passes; Seattle publishes Nov 29 17:00Z.
  The next slot runs move the remaining queue between servers as usual.
  Owner 2026-11-28 ~15:00Z: "get all the cities finished so we can have the new live streams all done and then work on
  the smooth ride after". Queue is now lofi-build-q1w: the 22 never-rebuilt cities first (they get the smooth renderer, no
  extra time), THEN the smooth redo of the other 33 and the swaps of the 7 scheduled videos.

## NEXT (owner 2026-11-28 ~16:00Z): growth research as soon as all 55 cities are done and in the streams
"Analyze other popular channels in this space ... figure out how to make the channel more successful and engaging ...
more viewers and subscribers ... figure out how we replicate the success of these other channels."
Study: Lofi Girl, Chillhop Music, Lofi Records, College Music + train-window / rainy-window / cozy-ambience / train POV
channels. Compare titles, thumbnails, stream format/length/chat, Shorts, upload cadence/times, playlists/channel page,
branding (mascot/recognisable look), community features. Include our own numbers (merges with the Dec 6 review).
Deliver a short ranked report (impact on views/subs, effort); owner decides branding/mascot/money items; apply the rest.
- 2026-11-29 00:40Z: owner: "Should never have the same thumbnail twice in a row for all videos" (Sat 8am + 4pm streams both
  got Detroit-at-night: the best-scoring frame always won). stream_thumbnail.make now picks from each planned city's own
  ride file (v/<city>.mp4), skipping cities used in the last 6 stream thumbnails (archive control/pkg/thumb_history.json,
  seeded with detroit). Sat 4pm thumbnail replaced with Honolulu. Daily long-forms/Shorts are a different city each day.
- FOUND 2026-11-29: stream files have ~1.3% fewer video frames than the plan (Sat 4pm: 854,646 frames = 28,488 s of video
  vs 28,845 s of audio; ~5 s lost per ride piece in the concat). So the video ends ~6 min before the music; investigate
  pieces()/assemble and fix before relying on the city timeline.
- FIXED 2026-11-29 ~01:30Z: the video/audio gap came from the concat demuxer: cutting a ride with outpoint before a tunnel
  clip dropped ~20 frames per join (with or without concatdec_select tricks). assemble() now pre-cuts every piece to its exact
  frames (exact_piece, cached in work/stream/cut by city/frame range/ride version, ~60 MB each) and joins whole files; it
  refuses a file whose video is >2 s shorter than its audio. Local test: 10,762 of 10,764 planned frames. Sun 12am file was
  already assembling with the old code (its last ~6 min freeze); Sun 8am onward has the fix.
- 2026-11-29 09:50Z: Sun 8am file is the first with exact pieces: video 28,801 s = audio 28,801 s (fix confirmed). The cut
  cache took 8.4 GB and stale transitions (older than their rides) ~5 GB on server 1 (6.5 GB free with a city build
  starting). Cleared both; stream_day.sh now deletes work/stream/cut after assembling. Stale-transition cleanup:
  remove t/a__b.mp4 when it is older than v/a.mp4 or v/b.mp4 (it would be rebuilt anyway).

## REBUILD QUEUES (2026-11-30 20:55Z; owner asked why cities are still building, wants them done sooner)
- Server 1: lofi-build-q1h works the remaining smooth-renderer rebuilds from the start of the list.
- Server 2: lofi-build-q2m works the same list from the END, starting once stream_2026-12-01-0000 is READY.
  control/built/<c>.json makes each server skip what the other finished; they meet in the middle.
- Slot runs: before starting a stream build on a server, stop that server's city build unit as usual (RAM). Requeue its
  unfinished cities only if the other server's queue doesn't already cover them (q1h/q2m together cover the whole list).
- 2026-12-01: Seattle and New Orleans openings cut off building tops: openings removed, rebuilt (q2s Seattle done+passed; q2t New
  Orleans after q2m). OPEN: New Orleans loop join shows a vertical edge in the sunset glow (far_0_seam.png ~190 px in): fix before its next use.
  DONE 2026-12-02 (art fixed, rebuilds q1m tokyo / q1n new_orleans / q1o los_angeles on server 1 after its 1600 file): Tokyo far_0.png was cropped through the Skytree (no upper deck/antenna; art row 0 is opaque at col 345), so
  the tower's top is cut off in the window. Out of streams until the art is extended (paint the top) and the scale/base
  rechecked for ~45% sky.
  OPEN: Los Angeles loop join (~90 s into the ride) shows a tone change/step in the mountains; soften in the same art pass.
  Release cities (Dubai Dec 2, Detroit Dec 3, Austin Dec 4, Anchorage Dec 5) are first in q1j (server 1) and q2u (server 2).
- Check each finished city in motion and swap scheduled releases (Dubai Dec 2, Detroit Dec 3, Austin Dec 4, Anchorage Dec 5).

- 2026-12-01: while a server streams AND builds a stream file, its lofi-agent can take 10-15 min to pick up a command.
  Wait up to 20 min for out/<id>.log before treating it as a problem (check the broadcast health directly meanwhile).

- 2026-12-02: a 'scrub' PUT to cmd.json (after a key/test command) REPLACED a build command that was still waiting to
  be picked up, so the 1600 build never started (caught and resent 06:10Z). Only scrub right after your own command's
  log appears, and never while another of your commands for that server is pending.

- 2026-12-02 OUTAGE 07:57-09:09Z (72 min): server 1's push for 2026-12-02-0000 died ("broken pipe" from YouTube while
  the server was at 7/7 GB RAM building the next segment); STREAM ENDED, then the cleanup watcher deleted the file, so it
  could not be resumed. Filled until 13:59Z with lofi-fill (the plan's rides, video copied, its music).
  FIX: livestream/stream_guard.sh (/usr/local/bin/lofi-guard.sh on both servers) REPLACES lofi-cleanup-<id>: it restarts
  the push from the current offset whenever it stops before the segment's end, and only deletes the file after the end.
  Every slot run: start lofi-guard-<id> (systemd-run --unit=lofi-guard-<id> /usr/local/bin/lofi-guard.sh <id> <start UTC>)
  instead of lofi-cleanup-<id>.

- 2026-12-02 ~20:00Z: ALL CITIES DONE. Every city rebuilt with the smooth renderer and checked in motion; Tokyo,
  New Orleans and Los Angeles art fixed (rebuilt q1m/q1n/q1o, checked). stream_ok = every final city.
  Note: an archive fetch can fail verification once (transient download); retry before suspecting the upload.

- 2026-12-03 STREAM REVIEW (owner asked): live 2026-12-02-1600 checked end to end. Visuals: 36 frames across 8 h all
  single-layer, no cut-offs, cards consistent; route 51 cities x3-4, no repeats within 2 rides; 182 songs/95 tracks, no song
  twice in a row; no clipping (max peak -1.6 dBFS); median -18 dBFS. FIXED in livestream_build.py (takes effect from the
  next stream build, 2026-12-03-1600 at the 05:25Z slot): (1) songs varied by ~5-8 dB -> each song levelled to the same
  gated RMS before mixing (tested: within 0.4 dB); (2) 'next stop' cards one style (city + state/country) incl. Anchorage
  (was "Anchorage and the Alaska Railroad"), Hong Kong, Kyoto, Tokyo, Paris, Singapore (were blank), Sedona/Portland/NYC/
  DC; old cards into those cities are rebuilt once (CARD_RENAMED); (3) credits use the official titles ("Siren's Song");
  (4) description route says "Portland, Maine". Note: Vancouver's art is grey/overcast by design (looks flat next to the rest).

- 2026-12-03 01:00Z OWNER SAW SKIPS/GLITCHY SOUND on the live stream. The 8-h file was fine (checked frames around the
  skip); the PUSH was starving: the streaming server was also building the next segment (load 7-10, RAM 6/7 GB), so the
  -re push stalled and fell ~5 min behind real time -> viewers' players rebuffered and skipped. YouTube's API health
  still said "good", so health checks alone cannot catch this.
  FIX: stream_day.sh now builds at nice 19/ionice idle and pushes at nice -15/ionice best-effort 0, and the push stops at
  the slot's wall-clock end (timeout) so a late push can never overlap the next server on the same key; the guard's
  resume push is also nice -15. Segments built before the fix get lofi-prio-<id> (renice the push when it starts) and
  lofi-deadline-<id> (pkill at the slot end). Slot runs: also check the push keeps up (position vs wall clock).

## GROWTH PLAN (owner 2026-12-03: "fine with anything that grows the channel"; report: reports/Lofi Train POV growth plan.md)
Applied 2026-12-03:
- Titles: "<Scene> 🚆 Lofi Train Window | Chill Beats to Study & Relax" (scene from the city config: "Snowy Evening in
  Prague"; meta "scene" overrides). All 16 released/scheduled long-forms retitled via the API. No "Chillhop" (a label).
- Stream music: unchanged, Purrple Cat + the owner's 15 ElevenLabs songs (owner 2026-12-03: "I like those songs, leave them
  in; you don't need the AI disclosure, I already figured that part out"). Do not raise AI disclosure again.
- 4-hour evergreen: first one (13 winter/rain cities) building on server 2 as lofi-evergreen-winter-1 -> archive
  evergreen/evergreen-winter-1/ (parts + SHA256 + plan/music). Upload with chapters (city per ride) + winter title;
  then twice a week (Sun + Wed), themed (winter, rain, night/sleep 8-10 h edition next).
- Theme playlists (publish/limits.json playlists: winter, rain, sunset, night) created 2026-12-03 with all 16 city videos;
  add every new release to the matching ones (by its title scene word: Snowy/Winter, Rainy, Sunset/Sunrise, Night/Evening).
Next (operator): one Short a day from Dec 9 (short_1 only; keep short_2 files for TikTok/Reels later); playlists by
theme (Winter, Rainy, Night, Sunset; Japan & Asia, Europe, USA); make each daily ride visibly distinct; train/rain sound
bed under the music; 2027 seasonal calendar (Christmas content uploaded Oct-Nov).
Needs the owner later (money/branding): commissioned/owned music, a recurring character/event, Spotify release, Discord,
TikTok account in Buffer, second "night train / sleep" stream, fan funding.

## OWNER NOTIFICATIONS (2026-12-05)
Owner: "I don't want anymore notifications at all for the 4 hour check unless it's important or info I need to know."
Scheduled checks and slot runs end with NO text. Only message the owner for a problem that could not be fixed
(stream off-air, a slot or release will be missed) or a decision only they can make. Routine fixes are not reported.

## 24/7 CONTINUOUS STREAM (owner 2026-11-29 ~14:20Z: "Let's do the 24/7 continuous stream")
- One public broadcast that never auto-stops + one reusable stream key (publish/live247.json). Both servers keep building
  8-hour files in the same alternating slots (06:00/14:00/22:00Z) and push them into the SAME key in turn.
- pipeline/livestream_broadcast.py <id> <start> now defaults to 24/7 mode: first call creates the broadcast; each slot
  updates its description (that file's route + music credits) and thumbnail (thumbnail picker never repeats the last 6
  cities) and writes broadcast.json with the ingestion URL (never printed). --separate = old one-broadcast-per-slot mode.
- Handover: stream_day.sh connects 30 s before its slot and plays 28,785 s, so the previous server stops 15 s before the
  next connects (two pushers on one key clash). Viewers see ~15 s of buffering; the broadcast stays live.
- First 24/7 slot: Sun 4pm CT (2026-11-29T22:00Z, server 2). The Sun 4pm and Mon 12am files were started with the old
  timing (connect 60 s early, play the whole file): a one-off timer on server 2 (lofi-handover-1600) stops the 4pm player
  at 05:58:45Z; the Mon 12am one ends 13:59:01Z and the next (new timing) connects 13:59:30Z.
- If a slot has no file, the broadcast shows "offline" for that slot but stays up: fix the build; never create a second
  24/7 broadcast unless live247.json's broadcast is complete/revoked (the script handles that).
- Owner also wants: a 4-hour evergreen long-form TWICE A WEEK (cut from a finished 8-hour stream file) + the daily 3-min city
  long-form + 2 Shorts. Live VODs over 12 h are not kept by YouTube, so these 4-hour uploads are the evergreen videos.
- 2026-11-29 15:10Z: Vancouver smooth rebuild FAILS: far_0_seam.png's earlier keying cut the misty mountains into lace
  (floating outlined fragments). Tried: solid-below-ridge mask (good mountains, but loop join step), end-crop (short loop,
  repeats ~2.6x per ride), eased ridge ends (bridges valleys with the painting's own pale clouds: visible outline). Needs a
  hand-traced ridge mask on far_0.png (RGB is intact under the alpha). Out of streams until fixed; not scheduled for release.
  Seoul: fixed (far_0_crop.png, nosearch), rebuild queued on server 2.
- 2026-11-29 ~20:55Z BUG FOUND + FIXED: the smooth-motion helpers (strip_s/over_s, deployed 2026-11-28 ~14:55Z) multiplied the
  layer colours by alpha again, but layers are stored premultiplied -> a dark outline on every soft/semi-transparent edge
  (Seattle's Rainier, Vancouver's mist "lace", Pittsburgh's tower edges, Seoul's far range). Fixed in illustrated_city.py
  (verified: Seattle still matches the old renderer, mean diff 1.9/255, no outline). Vancouver's ORIGINAL art is fine with
  the fix (my far_0_solid* experiments are unused). 24 cities were rendered with the bug: markers cleared, all 55 queued
  on server 2 (lofi-build-q2f2) with the fixed renderer: vancouver pittsburgh, then the 24, then the old-renderer ones:
  vancouver pittsburgh amsterdam nashville nyc paris philadelphia phoenix_sedona portland_maine prague reykjavik rio salt_lake_city san_antonio san_diego san_francisco santorini savannah seattle seoul singapore sydney tokyo venice washington_dc  anchorage atlanta austin banff bangkok barcelona boston cairo cape_town charleston chicago detroit dubai edinburgh hallstatt hong_kong honolulu istanbul kansas_city kyoto lake_bled las_vegas lisbon london los_angeles marrakech mexico_city miami minneapolis new_orleans 
  The slot run moves what is left to the other server as usual. Buggy rides stay in streams until replaced (outlines are
  thin; removing 22 cities would gut the stream). Seattle's public video is the OLD renderer (no outline).
- 2026-11-29 23:45Z: Mon 12am assembly FAILED because my disk cleanup (rm work/stream/cut/*) ran while it had just started
  using those pieces. The new video-length guard caught it. Resumed at the assemble step only
  (/usr/local/bin/stream_day_2026-11-30-0000_resume.sh). RULE: never clear work/stream/cut while an assemble is running
  (check `pgrep -f "livestream_build.py assemble"`). City queues must wait for 'STREAM FILE READY' only (not ASSEMBLE
  FAILED): q1f started city builds on the failure; replaced by lofi-build-q1g.
- 2026-11-30 01:50Z: an assembly peaks at ~31 GB (cut pieces ~9 GB + 22 GB file); the 25 GB wait was too low. stream_day.sh
  now prunes work/stream/t to the plan's own transitions and waits for 33 GB. The Mon 8am build on server 2 was started with
  the old copy: at the 05:25Z slot run, after the 4pm file is deleted, prune server 2's t/ to the 0800 plan's transitions.

## Evergreen upload lesson (2026-12-04)
evergreen-winter-1 built fine, but its upload `split` copied the 11 GB file into /tmp, filled server 2's disk, and
truncated the last part. The script counted only curl failures, so it deleted the source anyway, leaving an empty
SHA256. Fix (livestream/evergreen_winter_1.sh): upload each 90 MiB range straight from the file with dd|curl
(part000…), retry each part up to 5 times, write SHA256 first-class, and delete the source only if every part and the
hash were uploaded. The rebuild waits for the 2026-12-04-0800 segment file so the live builds keep priority.
Pace-check note: measure the push ffmpeg itself (pgrep -x ffmpeg + cmdline match), never the `timeout` wrapper;
a 60 s sample can read ~0.9x on low-bitrate stretches, so confirm with a 2–3 min sample before acting.

## Evergreen disk window (2026-12-05)
Each server peaks at baseline (~28 GB) + the segment it is streaming (22 GB) + the next segment's assembly (22 GB);
a 4-hour evergreen (11 GB file + ~4 GB cut files + its transitions) does NOT fit beside both. Run an evergreen build
only on a server right after its streaming segment's file is deleted (guard done), finishing before that server's
next assembly (~7 h later). Prune work/stream/t transitions not used by the pending plan when disk runs short.
Lesson 2026-12-05: never prune work/stream/t while a build (stream or evergreen) is between its trans and assemble
steps — trans skips transitions that already exist, so deleting them afterwards breaks audio/assemble
("could not convert string to float"). Prune only right before starting a new build, by age (>24 h).

## REACH FOCUS (owner 2026-12-06)
"Wait on the next 50 cities. Fine dropping the 3 min daily videos. Focus on getting out to more viewers."
- From Dec 11: no daily long-form. Each day = one already-built, unreleased city as two Shorts (14:30 and 20:30 CT),
  both linking to the 24/7 stream: `python3 pipeline/release_city.py <city> <date> --shorts-only` (fetches the
  verticals from lofitrain-archive), check the vertical contact sheets in motion, create both Buffer posts, log them.
- Log each city before running the next one: the Short 2 title rotation counts logged cities.
- Short 2 titles rotate "by Train" / "Window Seat" / "Ride Through" / "Train Window" ("Lofi Train to" and plain "Lofi" dropped: 5-14 views).
- 38 built cities are unreleased (archive) = runway to mid-January with no new builds. Winter/snow cities first in December.
- Data 2026-12-06: Shorts 30-230 views each; 3-min long-forms 0-14; 8-hour uploads 0-6. Only Shorts reach people.
- Owner 2026-12-06: extra Buffer channels cost money (not approved); the Analytics API is not available (the token has
  no analytics scope). Instead `python3 pipeline/views_snapshot.py` once a day (any 4-hour check; it skips if today's
  file exists) and compare days to pick titles, cities and post times. Commit publish/views/.

## CHANNEL PAGE (2026-12-09)
Owner flagged 4 subscribers on ~2.8K views (Shorts ~150-230 views each; the 24/7 stream itself only 28 views total).
Done: channel description (with live link + ?sub_confirmation=1 link), channel keywords, unsubscribed trailer = NemBUBJWEZc,
subscribe watermark (channel avatar, top-right, from 15 s) on long-form + live. All via the YouTube Data API, free.
Shorts card (owner 2026-12-09 "approved"): pipeline/promo_card.py --short now shows a red SUBSCRIBE pill + "A new city every day, live 24/7"
in the last 4 s (long-form keeps "Departing daily"). The 14 Shorts scheduled Dec 9-15 were re-carded and their Buffer posts recreated
(Buffer edit_post can't swap media without upload_asset, which needs a permission this connector lacks: recreate with URL, then delete the old post).

## 2026-12-12 updates (owner)
- NO evergreen long-forms any more: only the 24/7 stream and Shorts.
- City quality rebuilds (sharper 4x art, grades for washed-out cities, San Diego bridge, Vancouver mountains/seam) run on both servers as the `citybuild` unit (/root/rb_runner.sh, log /root/citybuild.log): one city at a time, only while no stream build is in its build phase, MemoryMax 4.5G, OOMScoreAdjust 1000. On 2026-12-12 a parallel 4K render OOM-killed a stream build; if that ever happens again stop citybuild and restart the stream build first.
- Stream music: guitar songs weighted 2x; data/music/stream_pool.json drops bell/chime-led and heavy-crackle tracks and adds 9 clean guitar tracks. New music files go to the servers separately (the stream package limit is ~100 MB).
- Search: 24/7 title/description lead with searched phrases (pipeline/livestream_broadcast.py); views_snapshot.py also tags new Shorts; weekly pipeline/search_rank.py.

## 2026-12-14 owner: Spotify / original-music distribution PARKED
Revisit only when the channel reaches 1,000 subscribers (the 4-hour check sends one reminder then). Study: docs/MUSIC_DISTRIBUTION_STUDY.md. Do not raise it before then.
- 2026-12-14 14:55Z: Hallstatt (server rebuild 2026-12-14) FAILS the in-motion check: its strip is the painting plus its mirror image
  (kaleidoscope V-shaped peaks, thin seam line at the centre) = visible loop join. Removed from publish/stream_ok.json, so it is
  excluded from builds from 2026-12-15-0800 on. A real fix needs a second non-mirrored painting (paid image generation = owner OK).
- 2026-12-15 owner approved the winter push ("1 and 2 are approved"): (1) a third "season" Short per snowy city, cut by
  pipeline/season_short.py from a part of the ride its two Shorts did not show, posted 08:30 CT Dec 16-24 (release_log
  item "season_short"); (2) the 24/7 broadcast uses a Christmas title + lead from 1 to 26 Dec (livestream_broadcast.seasonal(),
  re-applied at every slot handover, standard title again from 27 Dec) and the stream thumbnail prefers a snowy city
  1 Dec - 6 Jan (stream_thumbnail._winter). Not every city is snowy; the owner said that is fine.

## Subscribe popup in the 24/7 stream (owner 2026-12-16)
Owner: "add a subscriber popup to the live stream every once in a while maybe every 15-20 min". `livestream_build.py
assemble` burns a small SUBSCRIBE panel ("New train rides every day, live 24/7", promo_card.stream_card) into the stream
file, bottom-left inside the window, for 8 s (fades in/out) every 18 min (SUB_EVERY / SUB_FIRST / SUB_SHOW). A popup that
would land on a 'next stop' countdown or tunnel (±15 s) is skipped. If the popup step fails the build carries on without
it. Fonts ship in assets/fonts (Inter, OFL) because the stream servers lack them; the package list includes
pipeline/promo_card.py and those fonts. First stream with it: build 2026-12-16-1600 (on air Dec 16 22:00Z).

## Agent tooling after a container reset (2026-12-21)
- work/secrets/control_key is not in the repo; a fresh container has none. The servers are driven without it through the
  R2 bucket lofitrain-archive via the Cloudflare API (proxy injects the token): livestream/tools/srv.sh <1|2> <id> <script>
  writes control/cmd.json / cmd2.json and polls control/out/ / out2/. Health: python3 livestream/tools/h247.py.
- The RTMP URL for rtmp_<id> comes from the liveStreams API (cdn.ingestionInfo of publish/live247.json stream_id); send it
  base64 inside the command script, never print it. plan.json / music_used.json for the description: cat them from the
  server into work/stream/<id>/ before livestream_broadcast.py. stream.tgz: download the current one from R2, swap the
  exclude file, re-upload (work/music_el is only in the package, not in the repo).
- 2026-12-22 Buffer connector change: create_post no longer takes a video URL. First upload_asset(url=<r2.dev vertical>)
  for each Short, then attach {video:{id:<asset id>}}. (Needed the owner to remove and re-add the Buffer connector.)
- 2026-12-22 owner: "do the snowy winter shorts in january". One winter Short per day at 08:30 CT from the 9 snowy cities
  (pipeline/season_short.py --round N: each round cuts a part of the ride no earlier Short showed). Round 2 = Jan 1-9
  (scheduled, release_log item winter_short_2), round 3 = Jan 10-18 (winter_short_3). All 18 scheduled 2026-12-22.
- 2026-12-28 incident (stream stayed on air): the Dec 28 06Z run started the 22Z build on server 2 (wrong: Dec 28 22Z is
  index 94, even -> server 1). Two builds on server 2 made 2026-12-28-0800's assembly 8 h long; it was not ready at 14Z.
  Fix used: server 1 replayed its 0000 file from 13:59:15 (lofi-bridge, hard link kept from the guard's delete) and
  stopped on an R2 flag (control/bridge_stop) that server 2 set when its file was ready; server 2 held its key until
  40 s after the flag (handover 14:15Z, health good throughout). Then: server 1 pushes the 0000 file again as slot
  2026-12-28-1600 (/usr/local/bin/lofi-push.sh = stream_day's push part), and the server 2 build becomes slot
  2026-12-29-0000 (lofi-rename on server 2 renames work/stream/2026-12-28-1600 when its file is ready, starts
  lofi-stream/lofi-guard-2026-12-29-0000). Rule: compute the build server from the index every time, never by
  alternation from memory; the template's last status line must show the previous unit on that server inactive.
- 2026-12-28 savannah: short_2 vertical failed the check (floating track across the sky, ~75% sky, garbled buildings);
  not released. Washington DC took its Jan 5 place. Savannah needs a fix of that part before release.

## 2026-12-30 owner: two-city Shorts, Savannah/SLC fixed, no new cities until mid-January
- All built cities are released (last: Rio Jan 14). Owner: no new cities until mid-January; instead of re-running
  cities, post TWO-CITY Shorts: city A, the next-stop tunnel, city B (pipeline/combo_short.py; subscribe card on all).
- Savannah and Salt Lake City fixed with pipeline/zoom_short.py (bottom-anchored zoom drops the empty sky / floating
  viaduct span). Each ride only had one good window, so each got ONE Short (SLC Jan 15, Savannah Jan 16) and the
  day's other slot is a combo.
- Scheduled combos Jan 15-21 (see release_log item combo_short). The san_diego and san_francisco masters in the
  archive FAIL verification (fetch_master.sh) - re-archive them before using either.
- combo_short.py stdout starts with tunnel_transition's "wrote ..." line; parse the JSON from the first "{".
- Locally needs opencv-python-headless and work/illus/frame.png (= assets_illustrated/chicago/frame.png).
