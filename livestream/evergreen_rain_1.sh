systemctl stop lofi-evergreen-rain-1; sleep 2; systemctl reset-failed lofi-evergreen-rain-1 2>/dev/null
cat > /usr/local/bin/lofi-evergreen-rain-1.sh <<'EOS'
#!/bin/bash
renice -n 19 $$ >/dev/null; ionice -c3 -p $$
# second evergreen of the week (owner 2026-11-29: twice a week): rainy-night city lights. Server 1, lowest priority;
# starts only after the 2026-12-08-0000 segment file is built. Never prune work/stream/t (2026-12-06 lesson).
ID=evergreen-rain-1; R=/home/user/virtual-train-lofi; cd $R; KEY=$(cat /etc/lofitrain/key); U=https://lofitrain-control.jchardukian.workers.dev/obj
until grep -q "STREAM FILE READY" /var/lib/lofitrain/out/stream_2026-12-08-0000.log 2>/dev/null; do sleep 300; done
C="london seattle hong_kong bangkok edinburgh vancouver singapore nyc seoul"
python3 pipeline/livestream_build.py prep $C && python3 pipeline/livestream_build.py plan $ID $C --minutes 240 && \
python3 pipeline/livestream_build.py trans $ID && python3 pipeline/livestream_build.py audio $ID || { echo "EVERGREEN FAILED"; exit 1; }
until [ $(df --output=avail -B1G / | tail -1) -ge 16 ]; do echo "waiting for disk $(date -u +%T)"; sleep 300; done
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
chmod +x /usr/local/bin/lofi-evergreen-rain-1.sh; systemctl reset-failed lofi-evergreen-rain-1 2>/dev/null; systemd-run --unit=lofi-evergreen-rain-1 -p CPUWeight=10 -p IOWeight=10 /bin/bash -c '/usr/local/bin/lofi-evergreen-rain-1.sh > /var/lib/lofitrain/out/evergreen-rain-1.log 2>&1' >/dev/null 2>&1
sleep 5; systemctl is-active lofi-evergreen-rain-1; df -h / | tail -1
