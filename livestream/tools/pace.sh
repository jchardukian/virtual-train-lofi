# pace.sh <id>: push ffmpeg read rate vs real time (never prints command lines)
ID=__ID__; F=/home/user/virtual-train-lofi/work/stream/$ID/stream.mp4
for p in $(pgrep ffmpeg); do tr '\0' ' ' < /proc/$p/cmdline | grep -q -- "-re .*$ID/stream.mp4" && P=$p; done
[ -z "$P" ] && { echo "no push ffmpeg for $ID"; exit 0; }
need=$(python3 -c "import subprocess,os;d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','$F'],capture_output=True,text=True).stdout);print(os.path.getsize('$F')/d/1e6)")
a=$(awk '/^rchar/{print $2}' /proc/$P/io); sleep 60; b=$(awk '/^rchar/{print $2}' /proc/$P/io)
python3 -c "r=($b-$a)/60/1e6;n=$need;print(f'push reads {r:.3f} MB/s, real time needs {n:.3f} MB/s -> {r/n:.2f}x')"
