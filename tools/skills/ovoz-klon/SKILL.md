---
name: ovoz-klon
description: Foydalanuvchining o'z ovozini aksentsiz, tabiiy o'zbek tilida klonlash va diktor/jurnalist sifatida chiroyli qilish. Matn → (Chatterbox Uzbek, ovoz klonlash) → professional mastering → video uchun tayyor WAV/MP3. "Ovozimni ishlat", "mening ovozimda o'qit", "ovoz klon", "diktor ovozi", Oka-uka AI videolari uchun ovoz kerak bo'lganda ishlat. Sardor (edge-tts) faqat zaxira.
---

# ovoz-klon: aksentsiz o'zbekcha ovoz klonlash

## Nega shu usul
- **Sardor (edge-tts) + ovoz konversiyasi (Seed-VC, kNN-VC)** sinab ko'rildi: foydalanuvchi ikkalasida ham **aksent** eshitdi.
  - Sardorning o'zi aksentli.
  - Seed-VC'ning kontent kodlovchisi o'zbekcha q, g', x, o' tovushlarini buzadi.
- **Chatterbox Uzbek** (`Abduqayum/uzbek-tts-natural-speech-chatterbox`, MIT):
  - 30 soatlik o'zbekcha audiokitob ovozida o'rgatilgan;
  - nutqni to'g'ridan-to'g'ri o'zbek tilida yaratadi;
  - **referens wav'dan ovozni klonlaydi**.
  - Natijada talaffuz o'zbekcha, tembr foydalanuvchiniki.

## 2026-12-09 ASOSIY OVOZ (YAKUNIY): Muxlisa AI — Asomiddin
Foydalanuvchi tanladi. Aksentsiz, asl o'zbekcha dvigatel. Buyruq:
  bash scripts/muxlisa_tts.sh matn.txt chiqish.wav [1=Asomiddin | 0=Maftuna]
(nusxasi: /home/user/okaukaai/tools/muxlisa_tts.sh). API: POST https://service.muxlisa.uz/api/v2/tts,
JSON {"text","speaker"}, header x-api-key (okaukaai muhitida network secret, proksi qo'yadi: "proxy-injected"
yozish kifoya), javob WAV 22050 Hz. Skript ≤400 belgili bo'laklarga bo'ladi va master.sh beradi.
Narx: ~0,64 so'm/belgi (o'lchangan: 272 belgi = 173 so'm). Oyiga ~275 000 belgi ≈ 175 000 so'm.
Raqam/qisqartma/inglizcha so'zlarni o'zbekcha so'z bilan yozing.
RAD ETILGANLAR (aksent yoki robot): Higgsfield Mark (seed_audio/minimax/seed_speech/elevenlabs),
Muxlisa+Seed-VC (ovozga o'girish), F5-TTS Uzbek (mrmuminov, + litsenziya CC BY-NC), Chatterbox, MMS, Sardor.
Foydalanuvchining shaxsiy klonini aksentsiz qilish uchun yagona real yo'l: Muxlisa'dan maxsus ovoz buyurtmasi
(xat: /home/user/muxlisa-xat.md) yoki foydalanuvchi o'zi o'qiydi + master.sh.

## 2026-12-08 natija (MUHIM)
Foydalanuvchi Chatterbox Uzbek natijalarini (A/B/C/D) rad etdi: "robotligi bilinadi, o'xshamaydi, chala gapiradi".
Bepul CPU modellari bu foydalanuvchi uchun YETARLI EMAS. Ustuvorlik tartibi:
1) foydalanuvchining o'z yozuvi (prep_ref.sh tozalash + master.sh), 2) ElevenLabs (agar foydalanuvchi o'zi obuna bo'lib, API kalitni xavfsiz forma orqali bersa),
3) zaxira: Sardor + master.sh. Chatterbox faqat foydalanuvchi yana so'rasa.

## Fayllar
| Yo'l | Nima |
|---|---|
| `/home/user/voice/ref/ovoz.ogg` | Foydalanuvchining asl diktofon yozuvi (3:19). **Maxfiy: ommaviy joyga yuklama.** |
| `/home/user/voice/ref/ref_natural.wav` | 12 s namuna **tabiiy pauzalari bilan** (klon uchun; ref12.wav pauzasiz edi — so'zlar qo'shilib, ezilib chiqdi, ISHLATMA) |
| `/home/user/voice/chatterbox-finetuning/` | Chatterbox toolkit va modellar (`pretrained_models/`, `uz/`) |
| `/home/user/voice/cbvenv/` | Python muhiti (torch 2.6, chatterbox-tts 0.1.2) |
| `scripts/prep_ref.sh` | Yangi yozuvni tozalash va namuna kesish |
| `scripts/synth.py` | Matn → foydalanuvchi ovozi |
| `scripts/master.sh` | Diktor ishlovi: EQ iliqlik/aniqlik, de-esser, kompressor, −16 LUFS |

## Ish tartibi
1. **Matn.**
   - Lotin yozuvida bo'lsin, apostroflar `'` belgisi bilan.
   - Raqamlar, yillar va qisqartmalar SO'Z bilan yozilsin: "2017" → "ikki ming o'n yettinchi", "AI" → "ey-ay" yoki "sun'iy intellekt".
   - Jumlalar qisqa bo'lsin, 15 so'zgacha. Diktor ritmi uchun vergul va nuqtalar to'g'ri qo'yilsin.
2. **Sintez:**
   ```bash
   S=/root/.claude/skills/ovoz-klon/scripts
   /home/user/voice/cbvenv/bin/python $S/synth.py --text-file matn.txt --ref /home/user/voice/ref/ref_natural.wav --out raw.wav --exaggeration 0.55 --cfg 0.45
   ```
   - `--exaggeration`: emotsiya. 0.4 xotirjam diktor, 0.6–0.7 jonli Shorts.
   - `--cfg`: 0.3–0.5. Pastroq qiymat sekinroq va salmoqliroq o'qitadi.
   - CPU'da taxminan 5–10 soniya hisoblash har 1 soniya nutq uchun. Uzun hujjatli filmni bo'laklab, fonda (`run_in_background`) ishlat.
3. **Mastering:** `bash $S/master.sh raw.wav final.wav`, keyin videoga ulanadi (`-af apad` va loudnorm allaqachon qilingan).
4. **Tekshir:**
   - Uzunlik matnga mos bo'lsin. Har jumla kesilmaganini tekshir: Chatterbox ba'zan jumla oxirini yutadi, unda `--seed`ni o'zgartirib, o'sha jumlani qayta sintez qil.
   - Captionlar uchun so'z vaqtlarini whisper bilan qayta ol.
5. **Zaxira** (model ishlamasa): Sardor `uz-UZ-SardorNeural`, `rate=-6%`, `pitch=-2Hz`, keyin `master.sh`. Ish to'xtamasin.

## Yangi muhitda tiklash
1. `pip install -r chatterbox-finetuning/requirements.txt` ni alohida venv'da bajar.
2. `ResembleAI/chatterbox` repozitoriyasidan `ve.safetensors`, `t3_cfg.safetensors`, `s3gen.safetensors`, `conds.pt` fayllarini va `grapheme_mtl_merged_expanded_v1.json` → `tokenizer.json` ni `pretrained_models/` ga yukla.
3. Uzbek modelidan `t3_finetuned_merged.safetensors` ni `uz/` ga yukla.
4. HF xostlari `okaukaai` muhitida ochiq; xet uchun `HF_HUB_DISABLE_XET=1` qo'y.

## Qoidalar
- Faqat **foydalanuvchining o'z ovozi**, uning roziligi bilan. Boshqa real odam ovozini klonlama.
- YouTube'da sintetik ovoz uchun "Altered or synthetic content" belgisini kerak bo'lsa qo'y.
- Ovoz yozuvi (`ovoz.ogg`) ommaviy repo yoki hostingga yuklanmaydi.
