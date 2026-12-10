#!/usr/bin/env bash
# Muxlisa TTS (Asomiddin, erkak) -> mastered narration.
# Foydalanish: muxlisa_tts.sh matn.txt chiqish.wav [speaker: 1=Asomiddin (standart), 0=Maftuna]
# Kalit: okaukaai muhitida network secret (service.muxlisa.uz, x-api-key) — proxy o'zi qo'yadi.
# Narx: ~0.64 so'm/belgi (2026-12-09 o'lchangan).
set -euo pipefail
IN="$1"; OUT="$2"; SP="${3:-1}"
W=$(mktemp -d)
python3 - "$IN" "$W" "$SP" "$(dirname "$0")/talaffuz.tsv" <<'PY'
import json, re, sys, pathlib
src, w, sp = sys.argv[1], pathlib.Path(sys.argv[2]), int(sys.argv[3])
t = pathlib.Path(src).read_text(encoding="utf-8")
t = t.replace("ʻ", "'").replace("’", "'").replace("‘", "'").replace("`", "'")
# talaffuz lug'ati (tools/talaffuz.tsv): inglizcha nomlar o'zbekcha o'qilsin
lug = []
for ln in (pathlib.Path(__file__ if False else sys.argv[4]).read_text(encoding="utf-8").splitlines()):
    if ln.strip() and not ln.startswith("#") and "\t" in ln:
        a, b = ln.split("\t", 1); lug.append((a.strip(), b.strip()))
lug.sort(key=lambda x: -len(x[0]))
for a, b in lug:
    # Claude'da -> Klodda ; Claude -> Klod (so'z chegarasida, katta-kichik harf farqsiz)
    t = re.sub(r"\b" + re.escape(a) + r"'(?=[a-zA-Z])", b, t, flags=re.I)
    t = re.sub(r"\b" + re.escape(a) + r"\b", b, t, flags=re.I)
mapped = {b.split()[0] for _, b in lug}
sents = [s.strip() for s in re.split(r"(?<=[.!?…])\s+|\n+", t) if s.strip()]
sents = [("... " + x) if any(x.split()[0].lower().startswith(m.lower()) for m in mapped) else x for x in sents]
chunks, cur = [], ""
for s in sents:
    if cur and len(cur) + len(s) + 1 > 400:
        chunks.append(cur); cur = s
    else:
        cur = (cur + " " + s).strip()
if cur: chunks.append(cur)
for i, c in enumerate(chunks):
    (w / f"req{i:04d}.json").write_text(json.dumps({"text": c, "speaker": sp}, ensure_ascii=False), encoding="utf-8")
print(len(chunks), "bo'lak,", sum(map(len, chunks)), "belgi")
PY
: > "$W/list.txt"
for r in "$W"/req*.json; do
  o="${r%.json}.wav"
  for try in 1 2 3 4; do
    code=$(curl -s -m 180 -X POST https://service.muxlisa.uz/api/v2/tts \
      -H "Content-Type: application/json" -H "x-api-key: ${MUXLISA_API_KEY:-proxy-injected}" \
      --data-binary @"$r" -o "$o" -w "%{http_code}")
    [ "$code" = 200 ] && break
    echo "HTTP $code (urinish $try): $(head -c 200 "$o")" >&2; sleep $((try*5))
  done
  [ "$code" = 200 ] || { echo "Muxlisa xato, to'xtadim" >&2; exit 1; }
  ffmpeg -v error -y -i "$o" -ar 44100 -ac 1 "${o%.wav}_44.wav"
  ffmpeg -v error -y -f lavfi -i anullsrc=r=44100:cl=mono -t 0.35 "${o%.wav}_gap.wav"
  echo "file '${o%.wav}_44.wav'" >> "$W/list.txt"; echo "file '${o%.wav}_gap.wav'" >> "$W/list.txt"
done
ffmpeg -v error -y -f concat -safe 0 -i "$W/list.txt" -af "silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.12" -c:a pcm_s16le "$W/raw.wav"
bash "$(dirname "$0")/master.sh" "$W/raw.wav" "$OUT"
rm -rf "$W"; echo "tayyor: $OUT"
