import json, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
plan = json.load(open("plan.json"))
from scenes import S
def ts(x): x = int(x); return f"{x//60:02d}:{x%60:02d}"
ch = ["00:00 Kirish"] + [f"{ts(sc['start'])} {S[sc['i']]['p']['n']}: {S[sc['i']]['p']['title']}" for sc in plan if S[sc['i']]['v'] == "chapter"]
title = "Internetni to'xtatgan 23 yoshli talaba: Morris qurti (1988) | Kiber-tarix"
desc = f"""1988-yil 2-noyabr kechasi bir aspirant yozgan kichik dastur bir kechada ~6 000 kompyuterni — o'sha paytdagi internetning qariyb o'ndan birini — ishdan chiqardi. Bu Morris qurtining haqiqiy hikoyasi: qanday boshlandi, nega nazoratdan chiqdi, sud nima dedi va bugun bizni qanday himoya qilishni o'rgatdi.

Hammasi rasmiy va ochiq manbalarga asoslangan. Xakerlik usullari o'rgatilmaydi — maqsad: kiberxavfsizlik saboqlari.

⏱ Bo'limlar
{chr(10).join(ch)}

📚 Manbalar
• GAO (AQSh Hisob palatasi), "Computer Security: Virus Highlights Need for Improved Internet Management", IMTEC-89-57, iyun 1989 — https://www.gao.gov/assets/imtec-89-57.pdf
• United States v. Morris, 928 F.2d 504 (2d Cir. 1991)
• E. H. Spafford, "The Internet Worm Program: An Analysis", Purdue texnik hisoboti, 1988
• M. Eichin, J. Rochlis, "With Microscope and Tweezers: An Analysis of the Internet Virus of November 1988", MIT, 1989
• J. Shoch, J. Hupp, "The Worm Programs — Early Experience with a Distributed Computation", Communications of the ACM, 1982
• Lawrence Livermore National Laboratory: "1988 Morris worm: the internet's first cyberattack"
• Cornell universiteti: "The Morris Worm" (Cornellians)
• CAIDA: Code-Red (2001) va Sapphire/Slammer (2003) tahlillari

🔔 Obuna bo'ling — «Kiber-tarix» seriyasida har ikki kunda yangi haqiqiy voqea.
Keyingi film: WannaCry.

#kibertarix #kiberxavfsizlik #xaker #internet #tarix #ozbekcha #okaukaai"""
tags = ["Morris qurti", "Morris worm", "kiberxavfsizlik", "xaker", "xakerlar tarixi", "kiber-tarix", "internet tarixi",
        "kompyuter virusi", "hujjatli film", "o'zbekcha", "Oka-uka AI", "1988", "kiberhujum", "parol xavfsizligi"]
json.dump(dict(title=title, description=desc, tags=tags), open("youtube.json", "w"), ensure_ascii=False, indent=1)
print(title); print(len(desc)); print(desc[:1500])
