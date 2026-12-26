---
name: video-montaj
description: Oka-uka AI kanali uchun professional video montaj qoidalari va o'tgan xatolar ro'yxati — fon musiqasi darajasi, diktor ovozi (Muxlisa Asomiddin), sahna o'tishlari, subtitrlar, Shorts/Reels tizerlar, render va joylash. Har qanday video (Short, Reels, hujjatli film) yasash yoki montaj qilishdan OLDIN o'qing.
---

# Video montaj — Oka-uka AI (o'tgan xatolardan saboqlar)

Har bir video yasashdan oldin shu faylni o'qing va oxiridagi **TEKSHIRUV RO'YXATI**ni bajaring.

> 🎬 PROFESSIONAL EDIT (2026-12-15): kadr almashish, o'tishlar, punch/shake, beat-sync, rang, SFX va qonuniy kadr izlash — `shorts-edit` skill (/root/.claude/skills/shorts-edit, nusxa: tools/skills/shorts-edit). Har Short/Reels'da ishlating.
Asboblar: `/home/user/okaukaai/tools/` (GitHub: husha19888-boop/okaukaai) — skill yo'qolsa ham u yerda bor
(`tools/skills/video-montaj/SKILL.md` nusxasi).

## 1. Diktor ovozi
- ASOSIY OVOZ: Vibi API (ElevenLabs eleven_v4, o'zbekcha, ovoz Davronbek agoC45V78njTIxYzwmSb — foydalanuvchi tanlagan DOIMIY ovoz (2026-12-09), VIBI_VOICE ni o'zgartirmang): `bash tools/tts.sh matn.txt chiqish.wav` (master.sh ichida). Kredit tugasa avtomatik Muxlisa Asomiddin zaxirasiga o'tadi (tools/tts_fallback.log). Balans: `curl -s https://api.vibi.pro/v1/auth/me -H "xi-api-key: proxy-injected"`. Ovozni almashtirish: VIBI_VOICE=voice_id.
  Narx ~0,64 so'm/belgi. Kalit proksida (`x-api-key: proxy-injected`).
- Rad etilgan (QAYTA TAKLIF QILMA): ElevenLabs, Higgsfield Mark, Sardor (zaxiradan tashqari), Chatterbox, Seed-VC,
  F5-TTS, Muxlisa+ovoz konversiya klon — hammasi aksentli/robotga o'xshaydi.
- Raqam, yil, qisqartma, xorijiy nomlarni diktor matnida o'zbekcha talaffuzda yozing
  ("bir ming to'qqiz yuz sakson sakkizinchi yil", "Sert", "Vonnakray", "Uay Kombinator").
- 60+ sahnali filmda TTS sekin (~15 s/sahna): 2 parallel oqim ishlating (bittasi teskari tartibda, `.lock` fayl bilan).

## 2. Subtitrlar
- XATO bo'lgan: subtitrda TTS talaffuzi chiqib qolgan ("Sert", "Vonnakray"). Endi `build.py` dagi `SUB_FIX`
  lug'ati to'g'ri yozuvga almashtiradi (CERT, WannaCry...). Yangi talaffuz so'zi qo'shsangiz — `SUB_FIX` ga ham qo'shing
  (yoki `scenes.py` da `SUB_FIX = {...}`).
- Subtitr: pastda, qora yarim shaffof fon, ≤2 qator, ≤95 belgi bo'lak.

## 3. Fon musiqasi (ENG KO'P XATO SHU YERDA BO'LDI)
- Faqat o'zimiz yaratgan musiqa: `cbvenv/bin/python tools/music_doc.py out.wav SONIYA BPM SEED [short]`.
- XATO 1: musiqa faqat past basslardan (40–165 Hz) iborat edi → TELEFONDA ESHITILMADI. Musiqada 220–1000 Hz
  (pad, arpedjio) va yuqori "tiq" bo'lishi shart.
- XATO 2: musiqa juda past (volume 0.22 + ratio 6 ducking). To'g'ri darajalar (ebur128 bilan O'LCHANG):
  - Hujjatli film: diktor ≈ -16,5 LUFS, musiqa (ducking bilan) ≈ -28 LUFS → **~12 LU past**. `volume=0.27`, `sidechaincompress=threshold=0.05:ratio=4:attack=30:release=500`.
  - Shorts/Reels: musiqa **~8 LU past**, `music_doc.py ... 96 SEED short` (ritm 1-soniyadan, intro yo'q), `volume=0.42`, `ratio=3`.
  - Musiqa 5 LU dan yaqin bo'lsa — diktorni bosib ketadi (sinab ko'rilgan: 0.55 juda baland).
- XATO 3: Shorts tizerni filmdan kessangiz, film musiqasining sekin introsi (3 s fade, ritm 23-soniyada) tizerga tushadi.
  Tizer uchun ovozni QAYTA miksla: `voice.wav` bo'lagi + short musiqa + boshida zarba (impact) + o'tishlarda whoosh.
- Yakuniy: `loudnorm=I=-14:TP=-1.5`.
- O'lchash: `ffmpeg -nostats -i f.wav -af ebur128 -f null - 2>&1 | grep "I:.*LUFS" | tail -1`.

## 4. Kadr o'tishlari va harakat
- Shablon: `tools/kiber-tarix-shablon/render.py` — har sahna:
  - bob/sarlavha: glitch (gorizontal bo'laklar + RGB siljish) + 0,18 s oq chaqnash + whoosh;
  - boshqalar navbat bilan: o'ngdan siljib kirish / chapga chiqish, yoki zoom (0,93→1, chiqishda 1→1,06);
  - fon uzluksiz (global vaqt), sekin kamera yaqinlashuvi 3,5%, yengil grain, vinyetka, skan chizig'i.
- Har sahnada kamida bitta harakatlanuvchi element (matn paydo bo'lishi, chiziq chizilishi, tarmoq tugunlari).
- Sahna 4–15 s; 2 s dan qisqa sahna qilmang.

## 5. Shrift va grafika xatolari
- Inter shriftida "▸" belgisi YO'Q (to'rtburchak chiqdi) → "•" yoki "—" ishlating. Emoji ham chiqmaydi.
- Uzun matn karta chetidan chiqib ketgan → har doim `fit()` / `wrap()` bilan o'lchang.
- ffmpeg drawtext'da apostrof (') filtrni buzadi → typografik ’ ishlating (TO’LIQ).
- Render oldidan har vizual turdan 1 kadr (stills) chiqarib, KO'Z BILAN tekshiring.

## 6. Render va hajm
- 1920x1080, 24 fps; sahnalar 4 parallel jarayonda; yakuniy: `-crf 24 -maxrate 650k -bufsize 1300k -tune stillimage`
  → 15 daqiqa ≈ 90 MB. GitHub cheklovi 100 MB, Windsor upload 100 MB — 95 MB dan oshirmang.
- Musiqani almashtirish uchun videoni qayta render qilmang: `-map 0:v -c:v copy` bilan faqat audio almashtiring.
- `rm` da o'zgaruvchi ishlatmang (`rm -f $D/*` bloklanadi) → `"${D:?}"/*` yoki aniq yo'l.

## 7. Joylash (Windsor)
- YouTube: Windsor jamoasiga **kuniga 1 ta upload**, limit 00:00 Pacific = **13:00 Toshkent**da yangilanadi.
  Hujjatli film kunlari (juft sanalar, 13:17) YouTube limiti filmga ketadi → o'sha kuni Short faqat Instagram'ga,
  YouTube uchun faylni foydalanuvchiga SendUserFile bilan yuboring.
- Windsor ma'lumot tarixi: faqat oxirgi 30 kun (trial).
- Video URL: `https://raw.githubusercontent.com/husha19888-boop/okaukaai/main/videos/NN-nom.mp4`.
- Yozuvchi amallar oldidan PushNotification ("ruxsat so'ralsa Разрешить").

## 8. Faktlar
- Har fakt 2+ ochiq/rasmiy manbadan; aniq bo'lmagan raqamni "taxminan" yoki oraliq bilan bering
  (masalan, Morris zarar bahosi: 100 ming–10 mln $). Manbalarni tavsifga yozing.

## 9. Ilmoq uslubi (2026-12-10, Instagram skip-rate tahlilidan)
- ISHLAYDI (past skip): dahshatli/kutilmagan SAVOL yoki tahdid birinchi 1 soniyada.
  Misollar: "Akangizning ovozi qo'ng'iroq qilib pul so'rasa-chi?" (skip 0.389),
  "Kompyuter siz uchun ishlasa-chi?" (skip 0.456).
- ISHLAMAYDI (yuqori skip ~0.83): "dars #1", "dars #2" kabi ketma-ket/darslik uslubidagi
  kirish — tomoshabin ilmoqqa qiziqmaydi. "Claude darsi #2" → skip 0.813.
- XULOSA: har Shortni savol/tahdid/va'da bilan boshlang, "dars"/"qism" so'zini
  birinchi kadrda ishlatmang (mavzuni savolga aylantiring:
  "dars 2: boshlash" emas, "AI'dan foydalanishni 2 daqiqada qanday boshlaysiz?").

### Kuchli ilmoq qoidasi (2026-12-18, foydalanuvchi: "Hook kuchli bo'lsin qolgan videolarda")
- 1-soniyada: ekranda katta (≥230 px) 2–4 so'zli zarba matni + diktorning BIRINCHI gapi shu da'vo bilan boshlanadi. Salom, kanal nomi, "bugun ... haqida" kabi kirish YO'Q.
- Formulalar (eng yaxshi natijalar): kutilmagan raqam/qarama-qarshilik ("1 HARF = ~1 MLRD $", "10 dollarga to'xtatdi"), to'g'ridan-to'g'ri ogohlantirish ("BU HAVOLANI BOSMANG!"), sir-savol ("Nega 23 yoshli talaba internetni o'chirdi?"), "siz"ga murojaat ("Akangizning ovozi pul so'rasa-chi?").
- Javobni ilmoqda bermang — ochiq halqa; javob videoning ~2/3 qismida. 1,5–3 s da ikkinchi zarba (raqam, kadr, ovoz effekti).
- Yozishdan oldin 3 ta ilmoq varianti yozing (≤12 so'z), eng aniq va kutilmaganini tanlang. Sarlavha va muqova (thumb_offset) shu va'dani takrorlasin.
- ILMOQDAN KEYIN OBUNA ESLATMASI (2026-12-18, foydalanuvchi: "Hookdan keyin obuna bo'lishni eslatib ket"): ilmoq gapidan so'ng (~3–6 s) diktor bitta qisqa gap aytadi, masalan "Oxirigacha ko'ring va kanalga obuna bo'ling." (≤1,5 s, ilmoq bilan asosiy hikoya orasida). Ekranda shu paytda ~2 s qizil "OBUNA BO'LING" tugmasi + bosilish animatsiyasi (qo'ng'iroqcha/kursor), kichik "click" sfx. Oxirgi kadrdagi obuna chaqiruvi ham qoladi.

## TEKSHIRUV RO'YXATI (joylashdan oldin)
1. [ ] Stills kontakt varag'ini ko'rdim — matn chiqib ketmagan, belgilar to'g'ri.
2. [ ] Diktor ≈ -16 LUFS; musiqa film uchun ~12 LU, Shorts uchun ~8 LU past (O'LCHADIM).
3. [ ] Shorts/Reels: musiqa va ritm 1-soniyadan; birinchi kadrda katta ilmoq matni; 1-gap = ilmoq (kirishsiz), 3 variantdan tanlangan.
4. [ ] Subtitrda talaffuz-yozuv emas, to'g'ri imlo.
5. [ ] Hajm < 95 MB; davomiylik to'g'ri; oxirida 2 s fade.
6. [ ] YouTube limiti (bugun ishlatilganmi?) tekshirildi.
7. [ ] Yangi xato topilsa — SHU FAYLGA qo'shing va GitHub nusxasini yangilang.

## 7. Talaffuz (Muxlisa TTS)
- AVTOMATIK: tools/muxlisa_tts.sh endi tools/talaffuz.tsv lug'atini qo'llaydi (Claude→Klod, YouTube→Yutub, Reels→Rils ...),
  qo'shimchalarni ham (Claude'da→Klodda) va shunday so'z bilan boshlangan gapga yumshoq kirish qo'shadi. Matnni oddiy yozing.
  Yangi inglizcha so'z chiqsa — talaffuz.tsv ga qo'shing (TAB bilan ajratilgan).
- Inglizcha nomlarni TTS matnida o'zbekcha yozing, subtitrda esa asl yozuv qolsin (s*.txt = subtitr, t*.txt = TTS):
  Claude → Klod, Claude'da → Klodda, Claude'ga → Klodga, Claude Code → Klod Kod.
  ("Claude" asl holida "Slaudi" bo'lib o'qilgan — 2026-12-09 xato.)
- GAPNI INGLIZCHA NOM BILAN BOSHLAMANG: Muxlisa gap boshidagi birinchi undoshni kesadi ("Klod..." -> "lod"). Oldiga so'z qo'ying: "Sun'iy intellekt Klod bilan...", "Shundan so'ng Klod...". Tekshiruv: gap boshida 50 ms ichida peak > 0.5 bo'lsa — kesilgan.
- Tayyor ovozni faster-whisper (voice/cbvenv) bilan qaytarib eshitib tekshiring.

## 8. Botga odam olib kelish — HAR BIR video uchun majburiy (2026-12-09, foydalanuvchi tasdiqlagan)
- **Oxirgi kadr (2–3 s)**: "🎁 Bepul ovoz sinovi — Telegram: @okauka_ai_bot" (katta, o'qiladigan; emoji glif emas — matn yoki o'zimiz chizgan belgi).
- **Instagram caption** oxirida: "🎁 Bepul o'zbekcha diktor ovozi sinovi: Telegram'da @okauka_ai_bot (havola profilda)" + "Izohga OVOZ deb yozing — havolani javobda yuboramiz 👇".
- **YouTube tavsifi** 1–2-qatorida: "🎁 Bepul o'zbekcha diktor ovozi sinovi va AI video xizmatlari: https://t.me/okauka_ai_bot?start=yt".
- Havola manba belgilari: YouTube `?start=yt`, Instagram `?start=ig`, Telegram guruhlari `?start=tg` (bot.log'da `src=` — qaysi kanal odam olib kelayotganini ko'rish uchun).
- **Asosiy @oka_uka_ai sahifasida har 3-video** — xizmat namoyishi (bepul ovoz sinovi / "AI reklama qanday yasaladi" / NAMUNA reklama), oxirida bot chaqiruvi.
- Joylagandan keyin Instagram'da birinchi izohni o'zimiz yozamiz (create_comment) — bot chaqiruvi bilan.
- Izohlarda "OVOZ", "VIDEO", "narx", "qanday", "bot" so'zlari bo'lsa — reply_to_comment: "Telegram'da @okauka_ai_bot → «Bepul ovoz sinovi» 🎁 (havola profilda)". Bir odamga bir marta.
- Bot imkoniyatlari: bepul ovoz sinovi (1 marta, ≤200 belgi), do'st taklif qilish — ikkalasiga 20% kupon, /stat (admin).
- **Telegram kanal @okauka_ai_kanal** (bot admin): har bir yangi video Instagram/YouTube'ga chiqqach, kanalga ham joylanadi:
  `cd bot && /tmp/claude-0/s/206373103397/scratchpad/botvenv/bin/python kanal_post.py "<b>ilmoq</b>\n\n2–3 jumla" ../videos/NN-nom.mp4` (≤50 MB; HTML; ostida avtomatik "🎁 Bepul ovoz sinovi" tugmasi). Uzun film (>50 MB) uchun: tizer reel + YouTube havolasi (`--tugma "🎬 To'liq film|https://youtu.be/ID"`). Kanalga kuniga 1–3 post, takrorlamang (bot/kanal_posted.txt ga fayl nomini yozing).

## Ochiq manbali haqiqiy kadrlar (2026-12-13)
- Manbalar: NASA (images-api.nasa.gov, public domain) va Wikimedia Commons (faqat PD/CC0/CC BY/CC BY-SA). Har kadr pastida va tavsifda muallif + litsenziya yozilsin.
- Commons 429 beradi: API'ga sekin murojaat qiling; katta asl fayl o'rniga `upload.wikimedia.org/wikipedia/commons/thumb/<h>/<hh>/<fayl>/1920px-<fayl>` (h = md5(fayl nomi)).
- NASA videolarida ichiga yozilgan inglizcha subtitr va logotip bor: kadrni soniyama-soniya ko'rib, yozuvsiz oraliqni tanlang; vertikal kesimda logotip chetda qoladi. Ffmpeg -ss bilan birinchi 2–3 kadrni tashlang.
- Haqiqiy shaxslar yuzi bor kadrni boshqa voqeaga bog'lab ishlatmang.
- Hech bir kadr qotmasin: video — sekin zoom; foto — Ken Burns (siljish + zoom); o'tish — surilish + chaqnash.
- (2026-12-18) S.mp4 (Ames superkompyuter) 30/132/150/170 s da odamlar ko'rinadi, A.mp4 300 s+ — NASA yakuniy slayd (logotip, ijtimoiy tarmoqlar). Xavfsiz: S 74/82/104/112/122/192, A 140/206. (2026-12-19) S 92 dan ~1 s keyin odam o'tadi — 92 ni ishlatmang. NASA video oxirida slayd bor — oxirgi 20 s ni ishlatmang.
- Donador (grain) shovqin qo'shilsa, yakuniy kodlashni crf 24 + maxrate 6M bilan qiling (aks holda 200+ MB).

## Saboqlar (2026-12-13, Tehron kameralari)
- Ko'cha videolarida tasodifiy o'tkinchilar bor: fon uchun gblur sigma≥12 (film) / ≥9 (Short), yuz tanilmasin. Nishon, "UY MANZILI", tarmoq nuqtalari kabi belgilarni ODAM ustiga qo'ymang — faqat yo'l/mashina/bino kadri ustiga.
- Oddiy arxiv videoni voqea kunining kamera yozuvi qilib ko'rsatmang (soxta sana/vaqt belgisi YO'Q) — "ILLYUSTRATIV KADR" deb yozing.
- Short renderda kadrlarni xotiraga to'liq yuklamang (16 GB ham yetmaydi) — oqim bilan o'qing (shorts/06-tehron/render.py vclip klassi).
- GitHub fayl chegarasi 100 MB: 7 daqiqalik film uchun crf 26 + maxrate 1500k (~89 MB).
- Wikimedia upload serveri 429 beradi: kam so'rov, uzun pauza; video uchun ffmpeg -ss bilan faqat kerakli bo'laklarni yuklang.

## YANGI FORMAT (2026-12-26, foydalanuvchi: "hook yo'q, qiziq fakt yo'q, natija yo'q") — 3D MULTFILM SHORT
- NASA kosmos kadrlari + grafika formati TO'XTATILDI (mavzuga mos kelmaydi, ko'rish 3–19 ta). Endi har bir Short — Zack D. Films uslubidagi 3D multfilm: odamlar, buyumlar, voqea sahnalari kod bilan (three.js).
- Dvigatel: /root/.claude/skills/zach-d-films (kit: /root/.claude/kit). Namuna loyiha: shorts/17-bankomat-bolalar/engine (src/shots.js — sahnalar, human.js — kid/banker opsiyalari: shirt, pants, shoes, hair, noBeard; ATM, qog'oz, qulf, stol propslari).
- Ish tartibi: ssenariy (9 gap, ~45–50 s) → tools/tts.sh har gap → atempo 1.08 → timing.json (starts, caps) → shots.js (har 3–6 s yangi kadr, yuzlar subtitr zonasidan tepada) → `GL=swiftshader node render.mjs stills ...` ko'z bilan tekshirish → `node render.mjs video silent.mp4 30` (~0.8 s/kadr, ~20 daqiqa) → post.py (ilmoq matni tepada, obuna tugmasi, yakuniy chaqiruv, musiqa+sfx) → videos/NN.
- Mavzu tanlash: tor "kiber" emas — ODAMLARNI HAYRATLANTIRADIGAN haqiqiy voqea (bolalar, oddiy odam, kutilmagan burilish), pul/xakerlik/firibgarlik atrofida. Ilmoq = ziddiyat + ochiq savol ("bankomatni buzdi — lekin 1 dollar ham olmadi. Nega?").
- Kamera: kadrga boshlar sig'sin (fov 34–38, masofa 2.8–3.6 m keng planda); bank/stol sahnalarida yon tomondan (x≈-3).
