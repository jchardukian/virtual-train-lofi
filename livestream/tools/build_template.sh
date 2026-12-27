ID=2026-12-22-1600; ST=2026-12-22T22:00:00Z; R=/home/user/virtual-train-lofi; cd $R
systemctl is-active lofi-stream-$ID 2>/dev/null && { echo ALREADY; exit 0; }
find work/stream/t -name '*.mp4' -mmin +1440 -delete 2>/dev/null
curl -sf -H "X-Key: $(cat /etc/lofitrain/key)" https://lofitrain-control.jchardukian.workers.dev/obj/control/pkg/stream.tgz | tar xzf - && echo pkg ok
cat livestream/exclude_$ID.txt
cp livestream/stream_day.sh /usr/local/bin/stream_day_$ID.sh
systemd-run --unit=lofi-stream-$ID --setenv=MINUTES=480 --setenv=TRANS_JOBS=3 bash -c "cd $R && bash /usr/local/bin/stream_day_$ID.sh $ID $ST > /var/lib/lofitrain/out/stream_$ID.log 2>&1"
systemd-run --unit=lofi-guard-$ID /usr/local/bin/lofi-guard.sh $ID $ST
sleep 20; systemctl is-active lofi-stream-$ID lofi-guard-$ID lofi-stream-2026-12-22-0000 citybuild 2>&1; tail -2 /var/lib/lofitrain/out/stream_$ID.log; df -h / | tail -1
