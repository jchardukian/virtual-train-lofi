#!/bin/bash
# On a stream server: build one day's ~4 h stream and send it to YouTube at the scheduled time.
#   stream_day.sh <day> <start UTC, e.g. 2026-11-26T04:15:00Z>
# Needs control/pkg/stream.tgz (pipeline code + approved music) and /var/lib/lofitrain/rtmp_<day> (written by the agent
# after it creates the broadcast; holds the stream key, never logged). Logs to /var/lib/lofitrain/out/stream_<day>.log.
set -uo pipefail
DAY=$1; START=$2; R=/home/user/virtual-train-lofi; cd $R
# 2026-12-03: the build shares the server with its live push: build at the lowest priority
renice -n 19 $$ >/dev/null; ionice -c3 -p $$
K=$(cat /etc/lofitrain/key); U=https://lofitrain-control.jchardukian.workers.dev/obj/control/pkg
curl -sf -H "X-Key: $K" $U/stream.tgz | tar xzf - || { echo "no stream package"; exit 1; }
CITIES=$(ls cities/illustrated/*.json | xargs -n1 basename | sed 's/.json//' | grep -vE '^(denver_v1|tokyo_v1|street_lines|alps|denver)$|\.two_layer$')
# cities whose fixed version is not built yet stay out of this stream (one name per line)
[ -f livestream/exclude_$DAY.txt ] && CITIES=$(echo "$CITIES" | grep -vxF -f livestream/exclude_$DAY.txt)
python3 pipeline/livestream_build.py prep $CITIES
python3 pipeline/livestream_build.py plan $DAY $CITIES --minutes ${MINUTES:-480}
python3 pipeline/livestream_build.py trans $DAY
python3 pipeline/livestream_build.py audio $DAY
# the finished file is ~22 GB; the server's previous stream file is only deleted when that stream ends
# 2026-11-30: assembling needs ~31 GB at its peak (exact-cut pieces ~9 GB + the 22 GB file). Keep only this plan's
# transitions (others are rebuilt when a later plan needs them), then wait for 33 GB free.
python3 -c "
import json,os,glob
o=json.load(open('work/stream/$DAY/plan.json'))['order']; keep={f'{a}__{b}.mp4' for a,b in zip(o,o[1:])}
for f in glob.glob('work/stream/t/*.mp4'):
    if os.path.basename(f) not in keep: os.remove(f)"
until [ $(df --output=avail -B1G / | tail -1) -ge ${ASSEMBLE_FREE_GB:-33} ]; do echo "waiting for disk $(date -u +%T)"; sleep 300; done
python3 pipeline/livestream_build.py assemble $DAY || { echo "ASSEMBLE FAILED"; exit 1; }
python3 -c "import sys;sys.path.insert(0,'pipeline');import stream_thumbnail as T;T.make('work/stream/$DAY/stream.mp4','/tmp/thumb_$DAY.jpg')" && curl -sf -X PUT -H "X-Key: $K" --data-binary @/tmp/thumb_$DAY.jpg https://lofitrain-control.jchardukian.workers.dev/obj/control/pkg/thumb_$DAY.jpg
for f in plan.json music_used.json; do curl -sf -X PUT -H "X-Key: $K" --data-binary @work/stream/$DAY/$f https://lofitrain-control.jchardukian.workers.dev/obj/control/pkg/${DAY}_$f; done
rm -f work/stream/cut/*.mp4                     # exact-cut pieces are only needed to assemble (~8 GB)
echo "STREAM FILE READY"
# wait for the key and the start time
until [ -s /var/lib/lofitrain/rtmp_$DAY ]; do sleep 30; done
# owner 2026-11-29: one continuous 24/7 broadcast fed by both servers in turn on the same stream key. Two pushers on one
# key would clash, so each slot connects 30 s before its start and stops 15 s before the next one connects: the
# handover is ~15 s of buffering for viewers, the broadcast itself never ends.
T=$(( $(date -d "$START" +%s) - 30 )); while [ $(date +%s) -lt $T ]; do sleep 1; done
LEN=$(ffprobe -v error -show_entries format=duration -of csv=p=0 work/stream/$DAY/stream.mp4 | cut -d. -f1)
PLAY=$(( 28800 - 15 < LEN ? 28800 - 15 : LEN ))   # ends 45 s before the next slot, which connects 30 s before it: 15 s gap
# 2026-12-03 (owner saw skips/glitches): the push must never starve, so it runs at top CPU/IO priority, and it stops at
# the slot's wall-clock end even if it fell behind, so it can never overlap the next server's push on the same key.
renice -n -15 $$ >/dev/null; ionice -c2 -n0 -p $$
DEADLINE=$(( $(date -d "$START" +%s) + 28800 - 45 ))
echo "STREAMING $(date -u +%FT%TZ) for $PLAY s"
timeout $(( DEADLINE - $(date +%s) )) ffmpeg -v error -re -t $PLAY -i work/stream/$DAY/stream.mp4 -c:v copy -c:a aac -ar 48000 -ac 2 -b:a 160k -f flv "$(cat /var/lib/lofitrain/rtmp_$DAY)"
echo "STREAM ENDED $(date -u +%FT%TZ) exit $?"
