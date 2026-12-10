# Ovoz ilovasini internetga chiqarish (Railway) — qisqa qo'llanma

Maqsad: ovoz serverini jonli qilish, so'ng botdagi «📱 Qurilma ulash» kodi bilan
telefon + kompyuterni bitta hisobga ulab sinab ko'rish.

Men (Claude) hech qachon kalit/parol ko'rmayman — pastdagi maxfiy qiymatlarni
**siz** Railway panelida kiritasiz.

## 1) Ovoz serveri uchun yangi Railway xizmati
- Railway'da shu repo (`husha19888-boop/okaukaai`) dan **yangi service** qo'shing
  (bot xizmati bilan yonma-yon, aynan shu loyihada bo'lsa qulay).
- Build: Dockerfile, yo'l `ovozsite/Dockerfile` (repo ildizidan — `railway.json` shuni ko'rsatadi).
- **Volume** ulang: mount yo'li `/data` (akkauntlar/juftlash bazasi shu yerda saqlanadi).
- **Networking → Generate Domain** bilan ochiq manzil oling (masalan `https://ovoz-xxxx.up.railway.app`).

### Ovoz serveri muhit o'zgaruvchilari (Variables)
| Nomi | Qiymati |
|------|---------|
| `VIBI_API_KEY` | Vibi (ElevenLabs proksi) kalitingiz — **ASOSIY** TTS uchun |
| `MUXLISA_API_KEY` | Muxlisa kaliti — ixtiyoriy (zaxira TTS) |
| `PAIR_ADMIN_TOKEN` | uzun tasodifiy maxfiy satr (bot bilan **bir xil** bo'lishi shart) |
| `ACCOUNT_DB` | `/data/account.db` |

> `PAIR_ADMIN_TOKEN` uchun uzun tasodifiy satr o'ylab toping (masalan 30+ belgi,
> harf+raqam). Uni hech kimga bermang; faqat ikkala Railway xizmatiga qo'yasiz.

## 2) Bot xizmatiga 2 ta o'zgaruvchi qo'shing
Mavjud **bot** service'iga Variables bo'limida:
| Nomi | Qiymati |
|------|---------|
| `OVOZ_API_URL` | 1-bosqichda olingan ovoz domeni, masalan `https://ovoz-xxxx.up.railway.app` |
| `PAIR_ADMIN_TOKEN` | ovoz serveridagi bilan **aynan bir xil** |

(`OVOZ_APP_URL` ni qo'ymasangiz, avtomatik `OVOZ_API_URL/hisob` bo'ladi.)

Ikkala xizmat ham `main` branch'dan avtomatik qayta deploy bo'ladi.

## 3) Sinov (telefon + kompyuter)
1. Telegram botda **«📱 Qurilma ulash»** ni bosing → 8 belgili kod keladi.
2. Telefoningizda ovoz ilovasini oching (`OVOZ_APP_URL`), «Hisob va qurilmalar» →
   kodni kiriting → **Ulandi ✓**.
3. Kompyuterda ham o'sha sahifani ochib, **xuddi shu kod** bilan ulang.
4. Bir qurilmada ovozni (ayol/erkak) o'zgartiring → ikkinchisida yangilansa — sinxron ishlayapti.
5. «Mening qurilmalarim» da bittasini o'chirib ko'ring — u darhol uzilishi kerak.

## Tekshiruv
- Server tirikligi: `https://<ovoz-domen>/salomat` → `{"holat":"ishlayapti"}`.
- Kod kelmasa: bot va ovoz xizmatida `PAIR_ADMIN_TOKEN` bir xilligini,
  `OVOZ_API_URL` to'g'riligini tekshiring.
- TTS ishlamasa: `VIBI_API_KEY` to'g'ri va kredit borligini tekshiring.

## Xavfsizlik eslatmasi
- Hali bu **beta** — ommaga keng tarqatmaymiz (foydalanuvchi talabi: avval mukammal).
- `PAIR_ADMIN_TOKEN` faqat ichki (bot→server) — tashqariga chiqmaydi.
- Qurilma tokenlari bazada xeshlanadi; parol saqlanmaydi.
