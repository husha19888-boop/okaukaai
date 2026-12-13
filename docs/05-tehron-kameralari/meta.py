import json, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
plan = json.load(open("plan.json"))
from scenes import S
def ts(x): x = int(x); return f"{x//60:02d}:{x%60:02d}"
ch = ["00:00 Kirish"] + [f"{ts(sc['start'])} {S[sc['i']]['p']['n']}: {S[sc['i']]['p']['title']}" for sc in plan if S[sc['i']]['v'] == "chapter"]
title = "Tehronning o'z kameralari: Isroil sun'iy intellekt bilan Xomanaiyni qanday kuzatdi? | Kiber-tarix"
desc = f"""2026-yil 28-fevral, ertalab soat 08:10. Isroil zarbasida Eronning Oliy rahbari Ali Xomanaiy halok bo'ldi. Financial Times va Associated Press tekshiruvlariga ko'ra, bunga yillar oldin tayyorgarlik boshlangan: Tehronning yo'l kameralari 2021-yildan beri buzib kirilgan, sun'iy intellekt esa qo'riqchilarning «hayot tarzi xaritasi»ni tuzgan. Nazorat uchun qurilgan tizim qanday qilib egasiga qarshi ishladi — va bu oddiy odamlar uchun qanday saboq?

⚠️ Muhim: bu ma'lumotlarning ko'pi nomi oshkor qilinmagan manbalarga tayanadi; Isroil ularni rasman tasdiqlamagan. Eron prezidenti Masud Pezeshkian o'ldirilmagan — u 2025-yil iyunidagi zarbada yarador bo'lgan. Xakerlik usullari o'rgatilmaydi — maqsad: kiberxavfsizlik saboqlari.

⏱ Bo'limlar
{chr(10).join(ch)}

📚 Manbalar
• Financial Times, Isroil Tehron yo'l kameralarini buzgani haqida tekshiruv (2026-yil mart) — Times of Israel qayta bayoni: https://www.timesofisrael.com/report-israel-hacked-tehran-traffic-cameras-to-track-khamenei-ahead-of-assassination/
• Associated Press, "Iran built a vast camera network to control dissent. Israel turned it into a targeting tool" (2026-03-23): https://www.securityweek.com/iran-built-a-vast-camera-network-to-control-dissent-israel-turned-it-into-a-targeting-tool/
• Calcalist: https://www.calcalistech.com/ctechnews/article/syimwdmfzl
• CNN, "What we know about the death of Iranian supreme leader Khamenei" (2026-02-28): https://www.cnn.com/2026/02/28/middleeast/ayatollah-khamenei-iran-killed-airstrike-intl-latam
• NPR (2026-02-28): https://www.npr.org/2026/02/28/nx-s1-5730158/israel-iran-strikes-trump-us
• Jerusalem Post, Isroil–AQSh «CyberDome» mashg'uloti (2026-yil dekabr): https://www.jpost.com/israel-news/defense-news/article-917046
• Ynet / Recorded Future, Eron xakerlari va sun'iy intellekt: https://www.ynetnews.com/tech-and-digital/article/rk7qg4ml7e

🎥 Kadrlar: "Night Walk in Tehran City — Tajrish" — 4K Tour, CC BY 3.0, Wikimedia Commons (xiralashtirilgan, rangi o'zgartirilgan). Grafika va musiqa — Oka-uka AI.

🔔 Obuna bo'ling — «Kiber-tarix» seriyasida haqiqiy kiberhujumlar tarixi.

#kibertarix #kiberxavfsizlik #suniyintellekt #Eron #Isroil #Tehron #kamera #xaker #ozbekcha #okaukaai"""
tags = ["Tehron kameralari", "Xomanaiy", "Eron", "Isroil", "sun'iy intellekt", "kiberxavfsizlik", "kiber-tarix",
        "8200", "kuzatuv kameralari", "xaker", "kiberurush", "hujjatli film", "o'zbekcha", "Oka-uka AI", "2026"]
json.dump(dict(title=title, description=desc, tags=tags), open("youtube.json", "w"), ensure_ascii=False, indent=1)
print(title, len(title)); print(len(desc), "belgi")
