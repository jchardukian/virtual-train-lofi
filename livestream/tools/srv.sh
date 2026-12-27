#!/bin/bash
# srv.sh <1|2> <id> <script file>: run a script on a server through the R2 control mailbox (Cloudflare API)
A=996bde0f0a713c4b8497a53be1c55bf9; R="https://api.cloudflare.com/client/v4/accounts/$A/r2/buckets/lofitrain-archive/objects"
[ "$1" = 1 ] && { C=cmd.json; O=out; } || { C=cmd2.json; O=out2; }
T=$(mktemp); python3 -c "import json,sys;print(json.dumps({'id':sys.argv[1],'script':open(sys.argv[2]).read()}))" "$2" "$3" > $T
curl -s -X PUT -H "Authorization: Bearer dummy" --data-binary @$T "$R/control/$C" >/dev/null; rm $T
for i in $(seq 120); do if curl -sf -H "Authorization: Bearer dummy" "$R/control/$O/$2.log" -o /tmp/srv_$2.log && grep -q '^EXIT' /tmp/srv_$2.log; then cat /tmp/srv_$2.log; exit 0; fi; sleep 15; done; echo TIMEOUT; exit 1
