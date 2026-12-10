#!/usr/bin/env bash
# Bulut akkaunt API regressiya testi (server.py). Ishga: bash test_api.sh
set -u
cd "$(dirname "$0")"
PORT=${PORT:-8791}; export PAIR_ADMIN_TOKEN="test-admin-secret"
[ -f account.db ] && mv account.db account.db.bak
pkill -f "server.py $PORT" 2>/dev/null; sleep 0.5
python3 server.py $PORT > /tmp/acc_srv.log 2>&1 & SRV=$!
sleep 1.5
B="http://127.0.0.1:$PORT"; FAIL=0
jget(){ python3 -c "import sys,json;print(json.load(sys.stdin).get('$1',''))"; }
chk(){ [ "$1" = "$2" ] && echo "  OK  $3" || { echo " XATO $3 (kutilgan=$2 bo'ldi=$1)"; FAIL=1; }; }

chk "$(curl -s -o /dev/null -w '%{http_code}' -X POST $B/api/internal/new-code -H 'X-Pair-Admin: wrong' -d '{"tid":5001}')" 403 "noto'g'ri admin -> 403"
CODE=$(curl -s -X POST $B/api/internal/new-code -H 'X-Pair-Admin: test-admin-secret' -d '{"tid":5001,"username":"ali"}' | jget code)
chk "${#CODE}" 8 "kod uzunligi 8"
T1=$(curl -s -X POST $B/api/pair -d "{\"code\":\"$CODE\",\"device_name\":\"Telefon\"}" | jget token)
T2=$(curl -s -X POST $B/api/pair -d "{\"code\":\"$CODE\",\"device_name\":\"Kompyuter\"}" | jget token)
chk "$([ -n "$T1" ] && [ "$T1" != "$T2" ] && echo ha)" ha "bitta kod -> 2 farqli token"
N=$(curl -s $B/api/devices -H "Authorization: Bearer $T1" | python3 -c "import sys,json;print(len(json.load(sys.stdin)['devices']))")
chk "$N" 2 "2 qurilma ro'yxatda"
chk "$(curl -s -X POST $B/api/sync -H "Authorization: Bearer $T1" -d '{"ciphertext":"S_v1","version":1}' | jget saqlandi)" True "sinxron v1 saqlandi"
chk "$(curl -s $B/api/sync -H "Authorization: Bearer $T2" | jget ciphertext)" S_v1 "boshqa qurilma o'qidi (sinxron)"
chk "$(curl -s -X POST $B/api/sync -H "Authorization: Bearer $T2" -d '{"ciphertext":"X","version":0}' | jget saqlandi)" False "eski version rad"
chk "$(curl -s -o /dev/null -w '%{http_code}' $B/api/devices)" 401 "auth yo'q -> 401"
DID1=$(curl -s $B/api/devices -H "Authorization: Bearer $T2" | python3 -c "import sys,json;print([d['id'] for d in json.load(sys.stdin)['devices'] if d['name']=='Telefon'][0])")
chk "$(curl -s -X POST $B/api/devices/revoke -H "Authorization: Bearer $T2" -d "{\"device_id\":\"$DID1\"}" | jget ochirildi)" True "qurilma revoke"
chk "$(curl -s -o /dev/null -w '%{http_code}' $B/api/devices -H "Authorization: Bearer $T1")" 401 "revoke'dan keyin token1 -> 401"
chk "$(curl -s -o /dev/null -w '%{http_code}' $B/api/devices -H "Authorization: Bearer $T2")" 200 "token2 hali ishlaydi"
chk "$(curl -s -X POST $B/api/pair -d '{"code":"ZZZZZZZZ"}' | jget kod_holati)" invalid "noto'g'ri kod -> invalid"

kill $SRV 2>/dev/null; rm -f account.db; [ -f account.db.bak ] && mv account.db.bak account.db
echo ""; [ $FAIL -eq 0 ] && echo "HAMMASI O'TDI" || echo "XATOLAR BOR"
exit $FAIL
