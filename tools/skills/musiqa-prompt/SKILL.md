---
name: musiqa-prompt
description: Foydalanuvchining g'oyasidan AI musiqa generatorlari (Suno, Udio, ElevenLabs Music, Higgsfield audio va boshqalar) uchun tayyor prompt yozish — janr/uslub qatori, o'zbekcha qo'shiq matni struktura teglari bilan, BPM/tonallik, cholg'ular, istisnolar. Use when the user asks "musiqa yarat", "qo'shiq prompti yoz", "Suno uchun prompt", jingle, fon musiqasi, reklama musiqasi, o'zbekcha qo'shiq matni yoki beat g'oyasi bersa.
---

# Musiqa prompti (o'zbekcha)

Foydalanuvchi g'oya beradi → siz tayyor, nusxalab qo'yiladigan prompt berasiz → foydalanuvchi o'zi generatorga qo'yadi. Javob o'zbek tilida (lotin), "siz" deb.

## 1. Avval aniqlang (taxmin qiling, ko'p so'ramang)
G'oyada yo'q bo'lsa, o'zingiz mantiqli tanlang va javobda bir qatorda ayting:
- **Maqsad:** to'liq qo'shiq / reklama jingli (15–30 s) / video fon musiqasi (vokalsiz) / Reels-Short trendi.
- **Generator:** aytilmasa — Suno formatida yozing (eng ko'p ishlatiladi), oxirida boshqa generatorlar uchun qisqa variant.
- **Vokal:** erkak / ayol / duet / vokalsiz (instrumental).
- **Kayfiyat, temp, uzunlik.**

## 2. Javob shabloni (har doim shu tartibda)

**🎵 Uslub (Style / Genre maydoniga):**
Bitta qator, vergul bilan: janr, kichik janr, kayfiyat, vokal turi, asosiy cholg'ular, temp (BPM), tonallik, ishlov (mix). Inglizcha yozing — generatorlar inglizchani yaxshiroq tushunadi. Masalan:
`uzbek pop, oriental dance, uplifting, festive, male vocal, doira percussion, dutar riff, rubab, modern synth bass, 118 BPM, D minor, punchy club mix, clear vocals`

**🚫 Istisno (Exclude / Negative maydoni, bo'lsa):**
`no autotune, no rap, no english lyrics, no distorted guitar` — keraksizini kesing.

**📝 Qo'shiq matni (Lyrics maydoniga):**
Struktura teglari kvadrat qavsda, har bo'lim alohida qatorlarda:
```
[Intro]
[Verse 1]
...
[Pre-Chorus]
...
[Chorus]
...
[Verse 2]
...
[Chorus]
...
[Bridge]
...
[Final Chorus]
...
[Outro]
```
Qo'shimcha teglar: `[Instrumental]`, `[Doira solo]`, `[Dutar solo]`, `[Break]`, `[Build-up]`, `[Drop]`, `[Fade out]`, `[Spoken]`, `[Female vocal]`, `[Male vocal]`, `[Choir]`.

**⚙️ Sozlamalar (qisqa):** uzunlik, vokal, nechta variant yasash (2–4 ta yasab, eng yaxshisini tanlash).

**🔁 Boshqa generatorlar uchun** (2–3 qatorda): bitta tabiiy jumlali tavsif (Udio / ElevenLabs Music / Higgsfield uchun), masalan: "An upbeat Uzbek wedding pop song with doira and dutar, male vocal singing in Uzbek about…, 118 BPM, festive and warm."

## 3. O'zbekcha qo'shiq matni qoidalari
- **Lotin yozuvida**, aralash kirill-lotin YO'Q. `o'` va `g'` uchun oddiy apostrof `'` ishlating (ʻ emas — generator noto'g'ri o'qishi mumkin).
- Qatorlar qisqa: 6–10 bo'g'in, naqarotda 4–8 bo'g'in. Uzun qatorlar "yutilib" ketadi.
- Har bo'limda 4 qator (naqarot 2–4 qator, takrorlanadigan ilgak so'z bilan).
- Qofiya: oxirgi so'zlar ohangdosh (masalan: *yor — bor — bahor*, *jonim — osmonim*).
- Raqamlarni so'z bilan yozing (`2026` emas — `ikki ming yigirma olti`).
- Talaffuzi qiyin so'z noto'g'ri aytilsa, uni bo'g'inlab yoki tovushiga qarab yozing (masalan `Toshkent` → `Tosh-kent`), yoki sinonim bilan almashtiring.
- Inglizcha so'z aralashtirmang (foydalanuvchi so'ramasa).
- Reklama jinglida: brend nomi naqarotda 2 marta, oxirgi qatorda chaqiriq (masalan "Oka-uka AI — bir bosishda!").

## 4. O'zbek musiqasi lug'ati (Style qatori uchun)
| O'zbekcha | Promptga yozish |
|---|---|
| Doira | `doira frame drum percussion` |
| Dutar | `dutar (two-string lute)` |
| Rubob | `rubab` |
| G'ijjak | `ghijak (spike fiddle)` |
| Nay | `nay flute` |
| Karnay-surnay | `karnay and surnay horns, festive` |
| Chang | `chang (hammered dulcimer)` |
| To'y qo'shig'i | `uzbek wedding pop, festive dance` |
| Lazgi | `lazgi, khorezm dance rhythm, fast 6/8` |
| Maqom / klassik | `shashmaqom inspired, classical central asian, modal` |
| Estrada | `uzbek estrada pop, 2000s style` |
| Sharqona | `oriental, middle eastern scales, darbuka` |
| Lirik ballada | `emotional ballad, piano, strings, soft` |

Zamonaviy uslublar: `uzbek pop`, `oriental trap`, `deep house with oriental flute`, `lo-fi`, `cinematic orchestral`, `corporate upbeat` (reklama), `kids song, playful, simple melody` (bolalar).

## 5. Tayyor andozalar
- **Reklama jingli (15–30 s):** `catchy jingle, upbeat, bright, 120 BPM, short memorable hook, clean mix` + matn: [Intro] 1 qator → [Chorus] brend nomi → [Outro] chaqiriq.
- **Video fon musiqasi (vokalsiz):** Lyrics maydoniga faqat `[Instrumental]`; Style: `instrumental, no vocals, background music, documentary, tense, pulsing synth, 90 BPM`. Diktor ovozi ustidan eshitilishi uchun: `minimal, no melody in mid frequencies`.
- **Bolalar qo'shig'i:** `kids song, playful, simple melody, ukulele, xylophone, claps, happy, 100 BPM, female vocal` — matn juda sodda, takroriy.
- **Hujjatli film / kiber-tarix:** `dark cinematic, documentary, ticking pulse, deep bass drones, suspense, 80 BPM, instrumental`.

## 6. Qoidalar (majburiy)
- **Mashhur ijrochi nomini yozmang** ("Sherali Jo'rayev uslubida" va h.k.) — generatorlar rad etadi va bu mualliflik/obro' muammosi. O'rniga uslubni tasvirlang: `deep male baritone, traditional uzbek folk phrasing`.
- Boshqa qo'shiqning matnini yoki ohangini aynan ko'chirmang — faqat original matn.
- Haqiqiy shaxsni masxara qiladigan, haqoratli, siyosiy tashviqot matnini yozmang.
- Tijoriy ishlatish (reklama, YouTube monetizatsiya) uchun: generatorning pullik tarifida yaratilgan trek kerak bo'lishi mumkin — foydalanuvchiga eslating (aniq shartni generator saytidan tekshirsin).
- Generator limitlari (belgi soni, uzunlik) o'zgarib turadi: Style qatorini ~200 belgi atrofida, matnni ~3000 belgidan qisqa tuting.

## 7. Natija tekshiruvi (foydalanuvchi trekni yuborsa)
- Talaffuz: qaysi so'z buzildi → o'sha so'zni bo'g'inlab yoki sinonim bilan qayta yozing.
- Vokal kerakdan baland/past, temp noto'g'ri → Style qatorini aniqlashtiring (BPM, `soft vocals`, `vocals upfront`).
- Naqarot esda qolmaydi → ilgakni qisqartiring, takrorlang.
- Video uchun: ovoz darajasi `ffmpeg ... ebur128`, Reels/YouTube uchun -14 LUFS; diktor ustidan musiqa ~12 LU past (video-montaj skilliga qarang).
