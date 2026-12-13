#!/usr/bin/env bash
cd /home/user/okaukaai/docs/05-tehron-kameralari
TTS=/home/user/okaukaai/tools/tts.sh
ok=0; fail=0
run_one(){
  local f="$1"; local n="${f%.txt}"; local wav="${n}.wav"
  [ -s "$wav" ] && return 0
  if bash "$TTS" "$f" "$wav" >>"tts/_log.txt" 2>&1 && [ -s "$wav" ]; then echo "OK $wav"; else echo "FAIL $wav"; fi
}
export -f run_one; export TTS
ls tts/*.txt | sort | xargs -P 2 -I{} bash -c 'run_one "{}"'
echo "=== natija ==="
done=$(ls tts/*.wav 2>/dev/null | wc -l); echo "tayyor wav: $done / 37"
grep -c "muxlisa" /home/user/okaukaai/tools/tts_fallback.log 2>/dev/null || true
