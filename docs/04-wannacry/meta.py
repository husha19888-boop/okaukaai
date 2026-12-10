import json, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
plan = json.load(open("plan.json"))
from scenes import S
def ts(x): x = int(x); return f"{x//60:02d}:{x%60:02d}"
ch = ["00:00 Kirish"] + [f"{ts(sc['start'])} {S[sc['i']]['p']['n']}: {S[sc['i']]['p']['title']}" for sc in plan if S[sc['i']]['v'] == "chapter"]
title = "150 davlat, 1 kun, 10 dollar: WannaCry hujumini kim to'xtatdi? | Kiber-tarix"
desc = f"""🎁 Bepul o'zbekcha diktor ovozi sinovi va AI video xizmatlari: https://t.me/okauka_ai_bot?start=yt

2017-yil 12-may. Bir necha soat ichida 150dan ortiq davlatda ~200 000 kompyuter qulflanadi: kasalxonalar, zavodlar, temir yo'llar to'xtaydi. WannaCry to'lov dasturi uch yuz dollar talab qiladi. Uni to'xtatgan odam esa — atigi 10 dollar sarflagan 22 yoshli tadqiqotchi. Bu hujum qanday boshlandi, nega shunchalik tez tarqaldi, rasmiy hujjatlar kimni aybladi va bugun bizni nima himoya qiladi?

Hammasi rasmiy va ochiq manbalarga asoslangan. Xakerlik usullari o'rgatilmaydi — maqsad: kiberxavfsizlik saboqlari.

⏱ Bo'limlar
{chr(10).join(ch)}

📚 Manbalar
• AQSh Adliya vazirligi (DOJ), "North Korean Regime-Backed Programmer Charged..." (Park Jin Hyok), 2018-yil 6-sentyabr — https://www.justice.gov/opa/pr/north-korean-regime-backed-programmer-charged-conspiracy-conduct-multiple-cyber-attacks-and
• DOJ jinoiy arizasi (to'liq matn, PDF) — https://www.justice.gov/opa/press-release/file/1092091/download
• UK National Audit Office, "Investigation: WannaCry cyber attack and the NHS", 2017 — https://www.nao.org.uk/reports/investigation-wannacry-cyber-attack-and-the-nhs/
• Microsoft Security Bulletin MS17-010 (2017-yil mart) — https://learn.microsoft.com/en-us/security-updates/securitybulletins/2017/ms17-010
• US-CERT / CISA ogohlantirishi TA17-132A — https://www.cisa.gov/news-events/alerts/2017/05/12/indicators-associated-wannacry-ransomware
• Marcus Hutchins (MalwareTech), "How to Accidentally Stop a Global Cyber Attacks", 2017 — https://malwaretech.com/2017/05/how-to-accidentally-stop-a-global-cyber-attacks.html
• Europol matbuot bayonotlari (2017-may)

⚠️ Eslatma: AQSh Adliya vazirligi hujjati — rasmiy AYBLOV, sud hukmi emas. Shimoliy Koreya ayblovni rad etgan.

🔔 Obuna bo'ling — «Kiber-tarix» seriyasida yangi haqiqiy voqealar.
Keyingi film: Stuxnet.

#kibertarix #WannaCry #kiberxavfsizlik #xaker #ransomware #tolovdasturi #internet #tarix #ozbekcha #okaukaai"""
tags = ["WannaCry", "Vonnakray", "kiberxavfsizlik", "ransomware", "to'lov dasturi", "xaker", "xakerlar tarixi",
        "kiber-tarix", "Lazarus", "Park Jin Hyok", "NHS", "EternalBlue", "hujjatli film", "o'zbekcha",
        "Oka-uka AI", "2017", "kiberhujum", "Marcus Hutchins"]
json.dump(dict(title=title, description=desc, tags=tags), open("youtube.json", "w"), ensure_ascii=False, indent=1)
print(title); print(len(desc), "belgi")
