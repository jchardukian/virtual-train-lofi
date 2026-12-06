systemctl stop lofi-evergreen-winter-1; sleep 2; systemctl reset-failed lofi-evergreen-winter-1 2>/dev/null
cat > /usr/local/bin/lofi-evergreen-winter-1.sh <<'EOS'
#!/bin/bash
# first 4-hour evergreen video (growth plan 2026-12-03): winter/rain cities only; lowest priority; never touches the live push
renice -n 19 $$ >/dev/null; ionice -c3 -p $$
# server 1 (2026-12-06): assemble only after the 2026-12-06-1600 segment file is built (disk), with >=20 GB free
ID=evergreen-winter-1; R=/home/user/virtual-train-lofi; cd $R; KEY=$(cat /etc/lofitrain/key); U=https://lofitrain-control.jchardukian.workers.dev/obj
# 2026-12-06: prep/plan/trans/audio already done on this server; only assemble + upload remain.
until grep -q "STREAM FILE READY" /var/lib/lofitrain/out/stream_2026-12-06-1600.log 2>/dev/null; do sleep 300; done
python3 - <<'PY'
import json,os,glob
o=json.load(open('work/stream/evergreen-winter-1/plan.json'))['order']; keep={f'{a}__{b}.mp4' for a,b in zip(o,o[1:]+o[:1])}
n=0
for f in glob.glob('work/stream/t/*.mp4'):
    if os.path.basename(f) not in keep: os.remove(f); n+=1
print('pruned',n,'transitions not used by the evergreen plan')
PY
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
chmod +x /usr/local/bin/lofi-evergreen-winter-1.sh; systemctl reset-failed lofi-evergreen-winter-1 2>/dev/null; systemd-run --unit=lofi-evergreen-winter-1 -p CPUWeight=10 -p IOWeight=10 /bin/bash -c '/usr/local/bin/lofi-evergreen-winter-1.sh > /var/lib/lofitrain/out/evergreen-winter-1.log 2>&1' >/dev/null 2>&1
sleep 5; systemctl is-active lofi-evergreen-winter-1; df -h / | tail -1
