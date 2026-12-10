# OKA-UKA AI — Ovoz ilovasi dizayn eslatmalari

Bu fayl — kodda emas, balki qarorlar va talablarni esda tutish uchun.
Ommaga chiqarishdan oldin hammasi mukammal bo'lishi kerak (foydalanuvchi talabi).

## Ovozlar (yakuniy)
- Faqat 2 ta doimiy ovoz: erkak **Davronbek** (`agoC45V78njTIxYzwmSb`),
  ayol **Laura** (`GZ4PpFJV8ikEGUtBrjK7`). Klonlash yo'q, har doim shu ikki ovoz.
- Ilova ochilganda bir marta so'raydi: "ayol ovozmi, erkak ovozmi" — tanlov saqlanadi.

## Noyob kod + qurilmalar (MUHIM — foydalanuvchi aniq aytdi)
Talab: **bitta Telegram hisobi bir vaqtda ham kompyuterga, ham telefonga**
ulangan bo'lishi mumkin. Shuning uchun:

- **Hisob (account) = Telegram user ID.** Obuna/to'lov, ovoz tanlovi, sozlamalar
  shu hisobga bog'lanadi — qurilmaga emas.
- **Har bir qurilma = alohida sessiya (device session).** Bitta hisobda bir nechta
  qurilma bo'lishi mumkin (kompyuter + telefon + boshqa). Har birining o'z sessiya
  tokeni/kaliti bo'ladi.
- **Juftlash (pairing):**
  - Bot `/start` da hisob uchun kod beradi.
  - Foydalanuvchi kodni qurilmadagi ilovaga kiritadi → shu qurilma uchun yangi
    sessiya ochiladi va hisobga bog'lanadi.
  - Bir xil kod bilan (yoki yangi kod so'rab) **ikkinchi qurilmani ham** (telefon/kompyuter)
    juftlash mumkin. Ya'ni "bitta programma, bitta kod 2 marta ishga tushsa" ham,
    "kompyuterga 1 kod, telefonga 1 kod" ham ishlashi kerak — ikkalasi ham bitta hisobga boradi.
  - Kod qisqa muddatli (xavfsizlik uchun), lekin juftlash oynasida bir nechta
    qurilmani ulashga yetadi.
- **Qurilmani boshqarish:** foydalanuvchi "mening qurilmalarim" ro'yxatini ko'ra olsin,
  bittasini alohida o'chira (revoke) olsin — boshqasiga tegmasdan.
- E2E kalitlari **har qurilma uchun alohida** bo'ladi, shunda bir qurilmani o'chirish
  boshqasini ochib qo'ymaydi.

## Xavfsizlik / maxfiylik (halol)
- Parol / Google-login / obuna sotib olishni foydalanuvchining O'ZI kiritadi —
  men hech qachon parol yozmayman, hisobga kirmayman, pul sarflamayman.
- "Yaratgan ham ko'ra olmaydi" kafolati faqat E2E yoqilganda halol bo'ladi.
  Robot yo'riqchi ko'rsatayotganda jonli sahifa serverdan o'tadi, lekin saqlanmaydi.
- "100% buzib bo'lmaydi" deb va'da bermaymiz; "bank darajasidagi himoya" deymiz.

## Robot yo'riqchi
- Sayt ichida ham ishlaydi (brauzer.html namunasi tayyor).
- Tashqi (haqiqiy) saytlarda yo'riq — keyingi bosqich, server tomonda Playwright kerak.
- Maxfiy maydonlar (parol) 🔒 bilan belgilanadi, faqat foydalanuvchi kiritadi.
