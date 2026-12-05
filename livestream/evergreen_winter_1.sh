cat > /usr/local/bin/lofi-evergreen-winter-1.sh <<'EOS'
#!/bin/bash
# first 4-hour evergreen video (growth plan 2026-12-03): winter/rain cities only; lowest priority; never touches the live push
renice -n 19 $$ >/dev/null; ionice -c3 -p $$
# server 2 window (disk): after the 2026-12-05-0000 file is deleted and the 2026-12-05-1600 file is built; done before the next assembly (~06:00Z Dec 6)
sleep 60; while systemctl is-active -q lofi-guard-2026-12-05-0000 || ! grep -q "STREAM FILE READY" /var/lib/lofitrain/out/stream_2026-12-05-1600.log 2>/dev/null; do sleep 120; done
ID=evergreen-winter-1; R=/home/user/virtual-train-lofi; cd $R; KEY=$(cat /etc/lofitrain/key); U=https://lofitrain-control.jchardukian.workers.dev/obj
curl -sf -H "X-Key: $KEY" -A curl/8.5.0 $U/control/pkg/stream.tgz | tar xzf -
C="prague nyc detroit seoul hallstatt minneapolis philadelphia reykjavik anchorage banff london san_antonio venice"
python3 pipeline/livestream_build.py prep $C && python3 pipeline/livestream_build.py plan $ID $C --minutes 240 && \
python3 pipeline/livestream_build.py trans $ID && python3 pipeline/livestream_build.py audio $ID && \
{ until [ $(df --output=avail -B1G / | tail -1) -ge 20 ]; do echo "waiting for disk $(date -u +%T)"; sleep 300; done; } && \
python3 pipeline/livestream_build.py assemble $ID || { echo "EVERGREEN FAILED"; exit 1; }
rm -f work/stream/cut/*.mp4
F=work/stream/$ID/stream.mp4; ffprobe -v error -show_entries format=duration -of csv=p=0 $F
# upload straight from the file (2026-12-04: a split copy filled the disk); delete only after every part and the hash are in
N=$(( ($(stat -c %s $F) + 94371839) / 94371840 )); SHA=$(sha256sum $F | cut -d' ' -f1); ok=1
for i in $(seq 0 $((N-1))); do n=$(printf %03d $i); d=0
  for t in 1 2 3 4 5; do dd if=$F bs=90M skip=$i count=1 iflag=fullblock 2>/dev/null | curl -sS -f -X PUT -H "X-Key: $KEY" --data-binary @- $U/evergreen/$ID/stream.mp4.part$n -o /dev/null && { d=1; break; }; sleep 20; done
  [ $d = 1 ] || ok=0; done
echo $SHA | curl -sf -X PUT -H "X-Key: $KEY" --data-binary @- $U/evergreen/$ID/SHA256 -o /dev/null || ok=0
for f in plan.json music_used.json; do curl -sf -X PUT -H "X-Key: $KEY" --data-binary @work/stream/$ID/$f $U/evergreen/$ID/$f -o /dev/null; done
echo "parts $N sha $SHA"
[ $ok = 1 ] && { rm -f $F work/stream/$ID/audio.m4a; echo "EVERGREEN UPLOADED"; } || echo "EVERGREEN UPLOAD FAILED"
EOS
chmod +x /usr/local/bin/lofi-evergreen-winter-1.sh; systemctl reset-failed lofi-evergreen-winter-1 2>/dev/null; systemd-run --unit=lofi-evergreen-winter-1 -p CPUWeight=10 -p IOWeight=10 /bin/bash -c '/usr/local/bin/lofi-evergreen-winter-1.sh > /var/lib/lofitrain/out/evergreen-winter-1.log 2>&1' >/dev/null 2>&1
sleep 5; systemctl is-active lofi-evergreen-winter-1; df -h / | tail -1
