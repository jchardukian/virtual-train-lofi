#!/bin/bash
# Stream guard for one 8-hour segment (replaces the plain cleanup watcher), 2026-12-02.
#   stream_guard.sh <id> <start UTC>
# Why: on 2026-12-02 the 0000 segment's RTMP push died at 07:57Z (YouTube "broken pipe" while the server was loaded);
# stream_day.sh then printed STREAM ENDED and the cleanup watcher deleted the 22 GB file a minute later, so nothing
# could be resumed and the 24/7 broadcast had no input for 72 minutes.
# This guard: once the segment has started streaming, whenever its ffmpeg push is not running before the segment's end,
# it restarts the push from the current position (-ss) on the same key. Only after the segment's end does it delete
# the stream file, audio and key. Never prints the key.
ID=$1; START=$2
R=/home/user/virtual-train-lofi; F=$R/work/stream/$ID/stream.mp4; KEYF=/var/lib/lofitrain/rtmp_$ID
L=/var/lib/lofitrain/out/stream_$ID.log; G=/var/lib/lofitrain/out/guard_$ID.log
S=$(date -d "$START" +%s); END=$(( S + 28800 - 45 ))   # stream_day stops 45 s before the next slot
until grep -q '^STREAMING' $L 2>/dev/null; do sleep 30; done
echo "guard on $(date -u +%T)" >> $G
while [ $(date +%s) -lt $(( END - 90 )) ]; do
  sleep 20
  pgrep -f "work/stream/$ID/stream.mp4" > /dev/null && continue
  NOW=$(date +%s); [ $NOW -ge $(( END - 90 )) ] && break
  OFF=$(( NOW - S + 30 )); [ $OFF -lt 0 ] && OFF=0
  [ -s "$KEYF" ] && [ -s "$F" ] || { echo "cannot resume: key or file missing $(date -u +%T)" >> $G; break; }
  echo "RESUMED $(date -u +%FT%TZ) at offset $OFF s for $(( END - NOW )) s" >> $G
  nice -n -15 ionice -c2 -n0 ffmpeg -v error -re -ss $OFF -t $(( END - NOW )) -i $F -c:v copy -c:a aac -ar 48000 -ac 2 -b:a 160k -f flv "$(cat $KEYF)" 2>> $G
  echo "resume push ended $(date -u +%T) exit $?" >> $G
done
until [ $(date +%s) -ge $END ] && ! pgrep -f "work/stream/$ID/stream.mp4" > /dev/null; do sleep 30; done
sleep 60
rm -f $F $R/work/stream/$ID/audio.m4a $KEYF
find /tmp -mindepth 1 -maxdepth 1 -name 'tmp*' -mmin +60 -exec rm -rf {} +
echo "cleaned $ID" >> /var/lib/lofitrain/out/cleanup.log
echo "guard done $(date -u +%T)" >> $G
