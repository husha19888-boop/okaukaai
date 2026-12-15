---
name: shorts-edit
description: Professional Shorts/Reels/TikTok montaj (edit) — kadr almashish ritmi, o'tishlar (whip, zoom, flash, glitch), punch-in, shake, speed ramp, beat-sync, rang (grade), sound design (whoosh/impact/riser), retention tuzilmasi va QONUNIY ochiq kadrlarni (Wikimedia Commons, NASA) izlab topish. Use when making or editing a vertical short video, "edit qil", "montaj", "chiroyli edit", "kadr almashishi", "o'tishlar", "video izlab top", "footage", "b-roll", "beat sync", "dinamik montaj".
---

# Shorts Edit — professional vertikal montaj

Maqsad: 9:16 videoda tomoshabinni **birinchi soniyadan oxirigacha** ushlab turish.
Bu skill `video-montaj` (ovoz, musiqa darajalari, Oka-uka qoidalari) bilan birga ishlatiladi — o'sha fayldagi
TEKSHIRUV RO'YXATI ham majburiy.

Asboblar (`scripts/`):
| Fayl | Nima qiladi |
|---|---|
| `footage_search.py` | Wikimedia Commons + NASA'dan faqat PD/CC0/CC BY/CC BY-SA video/rasm qidiradi, yuklaydi |
| `edit.py` | JSON montaj ro'yxati → 1080x1920 video: 9:16 kesish, punch/zoom/shake/Ken Burns, 13 o'tish turi, rang, musiqa + ovoz ducking + avtomatik SFX |
| `sfx.py` | O'zimiz yaratadigan whoosh, swoosh_rev, impact, riser, click, glitch (litsenziyasiz) |
| `beats.py` | Musiqa BPM va beat vaqtlari → kesish nuqtalari |

```bash
SK=/root/.claude/skills/shorts-edit/scripts      # yo'q bo'lsa: /home/user/okaukaai/tools/skills/shorts-edit/scripts
python3 $SK/sfx.py all sfx
python3 $SK/footage_search.py commons "server room" --type video --n 8
python3 $SK/footage_search.py nasa "rocket launch" --type video --n 5
python3 $SK/footage_search.py get "<url>" raw/01.webm
python3 $SK/beats.py mus.wav 2
python3 $SK/edit.py edl.json out.mp4
```

---

## 1. Retention tuzilmasi (har Short shu skeletda)
| Vaqt | Vazifa | Montaj |
|---|---|---|
| 0–1 s | **ILMOQ**: savol/tahdid/natija + harakat | punch-in yoki shake, katta matn, impact SFX, intro/logo YO'Q |
| 1–3 s | Va'da: "oxirida bilasiz…" / muammo | tez kesishlar (0,6–1,2 s) |
| 3–70% | Asosiy qism: har 1,5–3 s yangi vizual | whip/zoom o'tishlar, b-roll, grafika |
| 70–90% | Burilish / eng qiziq fakt | flash + impact, sekinlashish (speed ramp) |
| oxirgi 2 s | CTA + loop | "Obuna bo'ling", oxirgi kadr birinchisiga ulanadi (loop) |

Qoidalar:
- **Bir xil kadr 3 soniyadan ortiq turmasin** (Shorts uchun). Uzun film uchun 4–8 s.
- Har kesishda **nimadir o'zgarsin**: masshtab (keng→yaqin), burchak, rang, harakat yo'nalishi.
- Matn bir kadrda 1–3 so'z (katta), subtitr pastki 1/3 da, xavfsiz zona: yuqori 220 px va pastki 380 px ga
  muhim narsa qo'ymang (Instagram/YouTube UI yopadi).
- Loop: oxirgi gap birinchi gapga ulanib ketsa (masalan oxiri "…va shuning uchun" → boshi "SMS kodni so'rashdimi?"),
  qayta ko'rishlar oshadi.

## 2. Kesish turlari (qachon qaysi)
- **Hard cut** — eng ko'p. Ritmda, gap tugashida yoki beatda.
- **J-cut** — keyingi kadrning OVOZI oldinroq boshlanadi (0,2–0,5 s). Tabiiy oqim.
- **L-cut** — oldingi ovoz yangi kadr ustida davom etadi. Suhbat/izoh uchun.
- **Match cut** — shakl/harakat mos keladi (aylana → aylana, qo'l harakati davomi). Eng "professional" ko'rinadi.
- **Jump cut** — bir kadrda vaqt sakraydi; tezlik va energiya beradi (gapiruvchi bosh uchun).
- **Smash cut** — sokin → keskin baland (impact SFX bilan). Hazil yoki shok uchun.
- **Cutaway / b-roll** — gap haqidagi narsani ko'rsatish ("bank" desa — bank binosi/karta).

## 3. O'tishlar (edit.py `trans`)
| Nom | Effekt | Qachon | Avto SFX |
|---|---|---|---|
| `cut` | to'g'ridan-to'g'ri | standart, beatda | — |
| `whip_left/right/up` | tez surilish (smooth) | mavzu ichida energiya | whoosh |
| `zoom_in` | kadr ichiga sho'ng'ish | "ichkariga qaraymiz", tafsilotga | swoosh_rev |
| `flash` | oq chaqnash | burilish, shok fakt | impact |
| `glitch` | gorizontal bo'laklar | kiber/xaker mavzu | glitch |
| `pixel` | pikselizatsiya | "raqamli", maxfiy ma'lumot | glitch |
| `circle` | doira ochilishi | yangi bo'lim | whoosh |
| `blur` | gorizontal xiralik | tez harakat | whoosh |
| `slide_left` | surish | ro'yxat/qadamlar | whoosh |
| `fade`/`dissolve` | sekin | hissiy, sokin joy (Shorts'da kam!) | — |
| `dip_black` | qora orqali | bo'lim yoki vaqt o'tishi | — |
- O'tish davomiyligi: Shorts 0,15–0,3 s; film 0,3–0,6 s. Uzun o'tish = sekin video.
- Bitta videoda 2–4 xil o'tish yetadi; hammasini aralashtirish — havaskorlik belgisi.

## 4. Kadr ichidagi harakat (edit.py `move`)
- `punch` — 1,15→1,0 tez zarba (kadr boshida) + juda sekin yaqinlashish. Ilmoq va muhim so'zlarda.
- `slowzoom` — 1,0→1,08. Rasm va sokin kadrlar "tirik" ko'rinadi. **Hech bir kadr qotib turmasin.**
- `zoomout` — 1,12→1,02. Ochilish/kontekst.
- `shake` — so'nuvchi titrash. Portlash, shok, "xaker hujumi".
- `kb_left/kb_right` — Ken Burns gorizontal siljish (rasm va keng kadr uchun).
- `speed` — 1,5–2,0 tez (zerikarli harakatni qisqartirish), 0,5 sekin (muhim lahza). **Speed ramp**: bitta harakatni
  ikki klipga bo'ling: 2,0 → 0,5 (keskin sekinlashish) — burilish nuqtasida juda ta'sirli.
- `focus` — 16:9 manbadan 9:16 kesishda ob'ekt qayerda ([x,y] 0..1). Odam/ob'ekt kadrdan chiqib ketmasin!

## 5. Beat-sync
1. `beats.py mus.wav 2` — har 2 beatda kesish nuqtalari.
2. Klip `dur` larini shu oraliqlarga moslang (o'tish `tdur` ni hisobga oling: xfade ustma-ust tushadi).
3. Eng kuchli zarbaga (drop) `flash` + `impact` yoki `punch`.
- 96–128 BPM Shorts uchun qulay; 120 BPM da har 2 beat = 1,0 s kadr.

## 6. Rang (edit.py `grade`)
- `punchy` — kontrast + to'yinganlik (umumiy, telefonda yaxshi).
- `cyber` — ko'k/binafsha soyalar (kiber, xaker, tun).
- `teal_orange` — kino uslubi (odamlar, shahar).
- `warm` — iliq, oilaviy, mahalla.
- `bw` — tarixiy/arxiv, eslash.
- Turli manbadan olingan kadrlarni BIR XIL grade bilan birlashtiring — video yaxlit ko'rinadi.

## 7. Sound design (montajning yarmi — ovoz)
- Har o'tishga mos SFX (edit.py `sfx: auto`): whoosh (surilish), impact (flash/shok), glitch (raqamli), riser (burilishdan
  oldin 1–2 s), click (matn/belgi paydo bo'lishi).
- SFX diktordan ~9 dB past; musiqa diktordan ~8 LU past (Shorts). Ducking: edit.py avtomatik (sidechain).
- Burilishdan oldin 0,3–0,5 s **jimlik** (musiqani o'chirish) → keyin impact: eng kuchli urg'u.
- Yakuniy: `loudnorm I=-14` (video-montaj skill).

## 8. Kadr izlash (QONUNIY) — footage_search.py
Ruxsat etilgan manbalar (tarmoqda ochiq):
- **Wikimedia Commons** — `commons` (video .webm/.ogv, rasm). Skript faqat PD/CC0/CC BY/CC BY-SA qaytaradi.
  CC BY / BY-SA: **muallif + litsenziya** kadr pastida (kichik matn) va tavsifda MAJBURIY.
- Commons API ba'zan **429 (Too many requests)** beradi (umumiy IP): skript o'zi 15–60 s kutib qayta urinadi.
  Baribir bo'lmasa — 10 daqiqa keyin bitta so'rov yuboring yoki NASA'dan oling. Ketma-ket ko'p so'rov YUBORMANG;
  asl faylni emas, skript beradigan 720p transkod (video) / 1280px thumb (rasm) URL'ni yuklang.
- **NASA** — `nasa` (Public domain; NASA logotipini reklama/tasdiq sifatida ishlatmang).
- Tarmoqda YOPIQ (ishlatib bo'lmaydi): Pexels, Pixabay, Mixkit, Coverr, YouTube. Foydalanuvchi o'zi yuklasa — mumkin.
- TAQIQ: boshqa ijodkorlarning videolari, filmlar, TV, TikTok/Reels kesmalari, Content ID'ni aylanib o'tish,
  litsenziyasi noaniq fayllar.
Qidiruv maslahatlari:
- Inglizcha so'z bilan qidiring: "server room", "hacker keyboard", "city night timelapse", "bank card", "smartphone",
  "data center", "earth from space", "rocket launch", "crowd street", "police car".
- `duration` 5–60 s va `size` ≥ 1280 kenglikdagini tanlang; webm → `ffmpeg -i x.webm -c:v libx264 -crf 18 x.mp4`.
- Yuklashdan oldin `thumb` rasmini ko'ring; ichida subtitr/logotip/suv belgisi bo'lsa — `focus` bilan kesing yoki tashlang.
- Haqiqiy odam yuzi bo'lsa — uni boshqa voqeaga bog'lamang (tuhmat xavfi); kerak bo'lsa `boxblur` bilan xiralashtiring.
- Har ishlatilgan kadrni `MANBALAR.txt` ga yozing: sarlavha, muallif, litsenziya, sahifa URL.

## 9. Ish tartibi (har Short)
1. Ssenariy → ovoz (video-montaj: Vibi Davronbek) → `silencedetect` bilan gap vaqtlari.
2. Har gapga vizual reja: qaysi kadr (b-roll / grafika / matn), harakat, o'tish.
3. `footage_search.py` bilan 5–10 kadr toping, yuklang, `thumb` ni tekshiring.
4. `sfx.py all sfx`; musiqa (video-montaj: music_doc.py) → `beats.py`.
5. `edl.json` yozing → `edit.py` → kontakt varag'i: `ffmpeg -i out.mp4 -vf "fps=2,scale=120:-1,tile=8x3" -frames:v 1 sheet.jpg` — KO'Z BILAN tekshiring.
6. Matn/subtitr qatlami (PIL yoki captions skill) ni ustiga qo'ying: `overlay` (shaffof PNG ketma-ketlik yoki ASS subtitr).
7. Ovoz darajalarini ebur128 bilan o'lchang, < 95 MB, joylang.

## 10. Professional va havaskor farqi (tekshiruv)
- [ ] Birinchi kadrda harakat + katta matn, logo/intro yo'q.
- [ ] Hech bir kadr 3 s dan ortiq qotib turmaydi; rasmlarda Ken Burns/zoom.
- [ ] O'tishlar 2–4 turdan, har biri SFX bilan; fade/dissolve deyarli yo'q.
- [ ] Kesishlar gap oxirida yoki beatda (so'z o'rtasida emas).
- [ ] Bir xil grade; ob'ekt 9:16 kadrdan chiqib ketmagan (`focus`).
- [ ] Matnlar xavfsiz zonada; subtitr imlosi to'g'ri.
- [ ] Oxirida CTA va loop.
- [ ] Barcha begona kadrlar PD/CC, muallif yozilgan.
