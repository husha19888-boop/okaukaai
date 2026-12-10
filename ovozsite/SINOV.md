# Ovoz sayti — sinov natijalari (o'z-o'zini tekshirish)

Sana: 2026-12-10. Ommaga chiqarishdan oldin to'liq sinovdan o'tkazildi.

## Avtomatik UI sinovi (Playwright) — `node test_site.cjs`
20/20 o'tdi:
- Birinchi ochilishda ovozli salom-oynasi + greeting.mp3 (200)
- Ovoz tanlash → oyna yopiladi, localStorage'da saqlanadi, qayta yuklashda chiqmaydi
- Namuna iboralar textarea'ni to'ldiradi, belgi hisoblagichi to'g'ri
- Tezlik tugmalari (sekin/oddiy/tez) to'g'ri almashadi
- Bo'sh matnda xato xabari
- Haqiqiy generatsiya: audio + yuklab olish havolasi + "Tayyor"
- Yuqoridagi tugma orqali ovoz almashinadi
- So'rov vaqtida tugma bloklanadi (ikki marta bosishdan himoya)
- Mobil ekranda gorizontal toshish yo'q; maxlength=600

## Backend chekka holatlari (curl)
- >600 belgi → 400 ✓
- Buzuq JSON → 400 ✓
- Noto'g'ri yo'l / GET /api/tts → 404 ✓
- Path traversal (`../server.py`, `..%2f`) → 404 (bloklangan) ✓
- Rate-limit: 60s/20 so'rovdan oshsa → 429 ✓
- Maxsus belgilar (`; $ \` " '`) → xavfsiz generatsiya (injection yo'q; matn faylga yoziladi, subprocess ro'yxat argumenti) ✓

## Ovoz
- Erkak: Vibi Davronbek · Ayol: Vibi Laura (foydalanuvchi tanlovi)
- Vibi uzilsa → Muxlisa zaxira (to'g'ri jins bilan)

## Qoldi (ommaga chiqishdan oldin)
- Hostга joylash (Vibi kaliti env sifatida)
- Ichki brauzer + robot-qo'llanma
- To'lov + noyob kod + E2E
