# Kiber-tarix #5: Tehron kameralari (2021–2026). v = vizual, p = ekrandagi ma'lumot, t = diktor matni, bg = fon kadri.
# Faktlar: Financial Times (2026-03), Associated Press (2026-03-23), CNN/NPR (2026-02-28), Recorded Future, Jerusalem Post (2026-12).
# Xabarlarning ko'pi nomi oshkor qilinmagan manbalarga tayanadi — matnda shunday deb aytiladi.
HUD = "KIBER-TARIX · TEHRON KAMERALARI"

SUB_FIX = {
    "Faynenshl Tayms": "Financial Times",
    "Assoshieyted Press": "Associated Press", "Sakkiz ming ikki yuzinchi bo'linmasi": "8200-bo'linmasi", "Brus Shnayer": "Bruce Schneier",
    "Rekorded Fyuchur": "Recorded Future", "Sayber Doum": "CyberDome", "Paster": "Pasteur", "okauka ai bot": "@okauka_ai_bot",
}

S = [
 # ---------- ILMOQ ----------
 dict(v="big", bg="tw_600", p=dict(top="28-FEVRAL, 2026 · 08:10", big="TEHRON, KUNDUZI", sub="Eronning Oliy rahbari yashaydigan qo'rg'onga zarba"),
  t="Ikki ming yigirma oltinchi yil, yigirma sakkizinchi fevral. Ertalab soat sakkizu o'n daqiqa. Tehron. Isroil samolyotlari Eronning Oliy rahbari Ali Xomanaiy yashaydigan qo'rg'onga zarba beradi."),
 dict(v="big", bg="tw_60", p=dict(top="ASOSIY QUROL", big="SHAHARNING O'Z KAMERALARI", sub="xabarlarga ko'ra — yillar davomida buzib kirilgan yo'l kameralari"),
  t="Bu zarbaga yillar oldin tayyorgarlik boshlangan edi. Jahon matbuoti xabariga ko'ra, asosiy qurollardan biri bomba emas, Tehronning o'z ko'cha kameralari bo'lgan."),
 dict(v="big", bg="tw_240", p=dict(top="SAVOL", big="QANDAY QILIB?", sub="kameralar · sun'iy intellekt · telefon tarmog'i"),
  t="Nazorat uchun qurilgan kameralar qanday qilib o'z egasiga qarshi ishladi? Bunda sun'iy intellektning o'rni qanday bo'lgan? Bugun shu haqida gaplashamiz."),
 dict(v="title", bg="fires", p=dict(series="KIBER-TARIX", title="TEHRON KAMERALARI", sub="Kuzatuv tizimi egasiga qarshi ishlagan voqea · 2021–2026"),
  t="Bugun «Kiber-tarix» seriyasida. Ma'lumotlar Faynenshl Tayms, Assoshieyted Press va boshqa nashrlarning tekshiruvlariga asoslangan. Ularning ko'pi nomi oshkor qilinmagan manbalarga tayanadi va Isroil buni rasman tasdiqlamagan. Shuni yodda tutib tomosha qiling."),

 # ---------- 1-BOB ----------
 dict(v="chapter", bg="tw_420", p=dict(n="1-BOB", title="Ko'zlar shahri"),
  t="Avval bu kameralar nima uchun o'rnatilganini tushunib olaylik."),
 dict(v="big", bg="traffic", p=dict(top="TEHRON", big="MINGLAB KAMERA", sub="yo'llar · chorrahalar · metro"),
  t="So'nggi yillarda Eron hukumati poytaxtda juda katta kuzatuv tarmog'ini qurdi. Ko'chalar, chorrahalar va metroda minglab kameralar o'rnatildi."),
 dict(v="list", bg="tw_780", p=dict(title="Kameralar nima uchun kerak edi", items=["Yo'l harakatini nazorat qilish", "Metroda yuzni tanish tizimi", "Ro'mol qoidasini buzganlarni aniqlash", "Norozilik namoyishlarini kuzatish"]),
  t="Rasmiy maqsad yo'l harakati xavfsizligi edi. Lekin Assoshieyted Press yozishicha, metrodagi kameralar yuzni tanish orqali majburiy ro'mol qoidasini buzgan ayollarni aniqlash uchun ham ishlatilgan. Tarmoq norozilikni nazorat qilish vositasiga aylangan."),
 dict(v="quote", bg="tw_960", p=dict(q="Eron dissidentlarni nazorat qilish uchun ulkan kamera tarmog'ini qurdi. Isroil uni nishonga olish vositasiga aylantirdi.", src="Associated Press, 2026-yil mart"),
  t="Assoshieyted Press tekshiruvining sarlavhasi hammasini aytib beradi: Eron norozilarni nazorat qilish uchun ulkan kamera tarmog'ini qurdi. Isroil esa uni nishonga olish vositasiga aylantirdi."),

 # ---------- 2-BOB ----------
 dict(v="chapter", bg="tw_1140", p=dict(n="2-BOB", title="Jim kirib olish"),
  t="Endi bu tarmoqqa qanday kirilganiga o'tamiz."),
 dict(v="timeline", bg="tw_60", p=dict(time="2021-yildan", ev="Kameralar qayta-qayta buzib kiriladi", note="AP: deyarli barcha yo'l kameralari nazorat ostida"),
  t="Assoshieyted Press xabariga ko'ra, Tehron kameralari ikki ming yigirma birinchi yildan boshlab qayta-qayta buzib kirilgan. Bir manbaning aytishicha, shahardagi deyarli barcha yo'l kameralari nazorat ostiga olingan."),
 dict(v="net", bg="tw_240", p=dict(label="tasvirlar → Isroildagi serverlarga", infected=0.85),
  t="Kameralardan olingan tasvirlar Isroildagi serverlarga uzatilgan. Kuzatilayotgan shahar esa buni bilmagan."),
 dict(v="timeline", bg="tw_420", p=dict(time="2025-yil", ev="Eronlik siyosatchi ogohlantiradi", note="«kameralar Isroil tomonidan buzilgan»"),
  t="Ikki ming yigirma beshinchi yilda eronlik yuqori lavozimli bir siyosatchi kameralar Isroil tomonidan buzilganini ochiq aytib ogohlantirgan. Ammo, AP ma'lumotiga ko'ra, bu ogohlantirishlar yetarlicha jiddiy qabul qilinmagan."),
 dict(v="doc", bg="tw_600", p=dict(head="TEXNIK TAFSILOT", title="Qanday buzilgan?", body=["Usul ommaga oshkor qilinmagan.", "", "Biz buzish usulini ataylab", "tushuntirmaymiz — maqsad ogohlantirish."]),
  t="Kameralar aynan qanday buzilgani ommaga oshkor qilinmagan. Biz ham buzish usullarini ataylab tushuntirmaymiz. Bizning maqsadimiz o'rgatish emas, ogohlantirish."),

 # ---------- 3-BOB ----------
 dict(v="chapter", bg="tw_780", p=dict(n="3-BOB", title="Sun'iy intellekt ishga tushadi"),
  t="Endi eng muhim qismga keldik. Sun'iy intellekt."),
 dict(v="big", bg="tw_960", p=dict(top="MUAMMO", big="YUZLAB KAMERA, MILLIONLAB KADR", sub="odam buni ko'rib chiqishga ulgurmaydi"),
  t="Yuzlab kameradan har kuni millionlab kadr keladi. Buning hammasini odamlar ko'rib chiqishga ulgurmaydi. Aynan shu yerda sun'iy intellekt ishga tushadi."),
 dict(v="profile", bg="tw_1140", p=dict(name="8200-bo'linma", rows=["Isroil armiyasining razvedka bo'linmasi", "Signallarni ushlash va ma'lumot tahlili", "FT: ishning asosiy qismini bajargan"]),
  t="Faynenshl Tayms xabariga ko'ra, ishning asosiy qismini Isroil armiyasining Sakkiz ming ikki yuzinchi bo'linmasi bajargan. Ular Eron rahbariyati haqida yig'ilgan ma'lumotlarni saralash uchun o'zlari ishlab chiqqan sun'iy intellekt vositalari va algoritmlaridan foydalangan."),
 dict(v="list", bg="traffic", p=dict(title="Algoritm tuzgan profillar", items=["Uy manzillari", "Navbatchilik jadvali", "Ishga boradigan yo'llari", "Kimni qo'riqlashi", "Mashinasini qayerga qo'yishi"]),
  t="Asosiy nishon rahbarlarning o'zi emas, ularning qo'riqchilari bo'lgan. Algoritmlar har bir qo'riqchi uchun profil tuzgan: uy manzili, navbatchilik jadvali, ishga boradigan yo'li va kimni qo'riqlashi. Xabarlarga ko'ra, bitta kamera hatto qo'riqchilar mashinasini qayerga qo'yishini ham ko'rsatib turgan."),
 dict(v="big", bg="tw_60", p=dict(top="NATIJA", big="«HAYOT TARZI XARITASI»", sub="qachon, qayerda, kim bilan — har kuni"),
  t="Shu tariqa Oliy rahbar va uning qo'riqchilari uchun «hayot tarzi xaritasi» yaratilgan: qachon qayerga borishi, qaysi soatlarda faol bo'lishi va kim bilan yurishi."),
 dict(v="quote", bg="tw_240", p=dict(q="Ilgari kamerani buzish ishning faqat yarmi edi. Sun'iy intellekt bilan esa ko'p narsani avtomatik qilish mumkin.", src="Bruce Schneier, xavfsizlik mutaxassisi (AP)"),
  t="Taniqli xavfsizlik mutaxassisi Brus Shnayer buni shunday izohlagan: ilgari kamerani buzish ishning faqat yarmi edi, chunki odam qayerdaligini baribir insonlar aniqlashi kerak edi. Sun'iy intellekt bilan esa ko'p narsani avtomatik qilish mumkin."),

 # ---------- 4-BOB ----------
 dict(v="chapter", bg="tw_420", p=dict(n="4-BOB", title="Birinchi sinov"),
  t="Bu tizim birinchi marta yigirma oltinchi yildan oldin sinovdan o'tgan."),
 dict(v="timeline", bg="tw_600", p=dict(time="2025-yil iyun", ev="12 kunlik urush", note="AP: kameralar orqali Xavfsizlik kengashi yig'ilishi kuzatilgan"),
  t="Ikki ming yigirma beshinchi yil iyun oyida o'n ikki kunlik urush bo'ldi. Assoshieyted Press xabariga ko'ra, o'shanda Isroil Tehron kameralari yordamida Eron Oliy milliy xavfsizlik kengashining yig'ilishini kuzatib, unga zarba bergan."),
 dict(v="big", bg="tw_780", p=dict(top="O'SHA ZARBADA", big="PREZIDENT YARADOR BO'LDI", sub="Masud Pezeshkiyon — tirik qoldi"),
  t="O'sha zarbada Eron prezidenti Masud Pezeshkiyon yarador bo'lgan, lekin tirik qolgan. Bu muhim aniqlik: kameralar orqali kuzatilib halok bo'lgan shaxs prezident emas, Oliy rahbar edi."),

 # ---------- 5-BOB ----------
 dict(v="chapter", bg="tw_960", p=dict(n="5-BOB", title="28-fevral"),
  t="Va ikki ming yigirma oltinchi yil, yigirma sakkizinchi fevral keladi."),
 dict(v="timeline", bg="tw_1140", p=dict(time="Zarbadan oldin", ev="Inson manbasi joyni tasdiqlaydi", note="FT: Markaziy razvedka boshqarmasi (CIA) manbasi"),
  t="Faynenshl Tayms yozishicha, kameralardan tashqari Amerika Markaziy razvedka boshqarmasining inson manbasi ham Oliy rahbar o'sha kuni qayerda bo'lishini tasdiqlagan."),
 dict(v="list", bg="tw_60", p=dict(title="Telefonlar «band»", items=["Paster ko'chasi atrofida", "~12 ta mobil aloqa minorasi", "qo'ng'iroqlar «band» bo'lib ko'ringan", "ogohlantirish yetib bormagan"]),
  t="Yana bir tafsilot: Paster ko'chasi atrofidagi o'nga yaqin mobil aloqa minorasining ishi buzilgan. Qo'ng'iroq qilinganda telefonlar band bo'lib ko'ringan. Shu tufayli qo'riqchilarga ogohlantirish yetib bormagan."),
 dict(v="timeline", bg="fires", p=dict(time="08:10", ev="Qo'rg'onga zarba", note="kunduzi · qo'rg'onga 30 ga yaqin bomba"),
  t="Ertalab soat sakkizu o'n daqiqada zarba beriladi. Odatdan tashqari, bu kunduzi bo'lgan. Xabarlarga ko'ra, qo'rg'onga o'ttizga yaqin bomba tashlangan."),
 dict(v="big", bg="tw_240", p=dict(top="1-MART", big="ERON TASDIQLADI", sub="Oliy rahbar Ali Xomanaiy halok bo'lgani rasman e'lon qilindi"),
  t="Avvaliga Eron rasmiylari bu xabarni rad etdi. Ammo bir mart kuni erta tongda Eron davlat ommaviy axborot vositalari Oliy rahbar Ali Xomanaiy halok bo'lganini tasdiqladi."),
 dict(v="big", bg="tw_420", p=dict(top="QURBONLAR", big="OILA A'ZOLARI HAM", sub="Eron davlat matbuoti: qizi, kuyovi, nevarasi va kelini"),
  t="Eron davlat matbuoti xabariga ko'ra, zarbada uning oila a'zolari, jumladan qizi, kuyovi, nevarasi va kelini ham halok bo'lgan. Urush ikki tomonda ham ko'plab qurbonlarga olib keldi."),

 # ---------- 6-BOB ----------
 dict(v="chapter", bg="tw_600", p=dict(n="6-BOB", title="Kiberurush davom etadi"),
  t="Bu voqea kiberurushning tugashi emas edi."),
 dict(v="big", bg="tw_780", p=dict(top="JAVOB", big="ERON XAKERLARI HAM SI ISHLATADI", sub="Recorded Future: hujumlarga sun'iy intellekt qo'shilmoqda"),
  t="Rekorded Fyuchur tadqiqotchilari xabariga ko'ra, Eron bilan bog'liq xakerlar ham o'z hujumlariga sun'iy intellektni qo'sha boshlagan. Ularning nishoni G'arbdagi muhim infratuzilmalar, ya'ni suv, energetika va sanoat tizimlari."),
 dict(v="timeline", bg="tw_960", p=dict(time="2026-yil dekabr", ev="«CyberDome» mashg'uloti", note="Isroil va AQSh: SI birinchi marta asosiy rolda"),
  t="Ikki ming yigirma oltinchi yil dekabrida Isroil va Amerika «Sayber Doum» nomli qo'shma kiber mashg'ulot o'tkazdi. Birinchi marta unda sun'iy intellekt ham hujum, ham himoyada asosiy rol o'ynagan."),

 # ---------- SABOQLAR ----------
 dict(v="chapter", bg="tw_1140", p=dict(n="SABOQLAR", title="Bu biz uchun nimani anglatadi?"),
  t="Endi eng muhim savol. Bu voqea oddiy odamlar va kompaniyalar uchun nimani anglatadi?"),
 dict(v="lesson", bg="tw_60", p=dict(n="1", title="Har bir kamera — kompyuter", tip="internetga ulangan har qanday kamera buzilishi mumkin"),
  t="Birinchi saboq. Internetga ulangan har bir kamera aslida kichik kompyuterdir. Uni ham buzish mumkin. Uyingizdagi yoki do'koningizdagi kamera ham bundan mustasno emas."),
 dict(v="lesson", bg="tw_240", p=dict(n="2", title="Parolni o'zgartiring, yangilang", tip="zavod paroli · eski dastur — ochiq eshik"),
  t="Ikkinchi saboq. Kamera va routerning zavoddan kelgan parolini albatta o'zgartiring va dasturini muntazam yangilab turing. Eski dastur va standart parol ochiq eshik degani."),
 dict(v="lesson", bg="tw_420", p=dict(n="3", title="Ma'lumot — kuch", tip="kim, qayerda, qachon — bu ma'lumot qurolga aylanishi mumkin"),
  t="Uchinchi saboq. Sun'iy intellekt davrida mayda ma'lumotlar ham birlashib, kuchli qurolga aylanadi. Odam qachon, qayerda va kim bilan bo'lishi kabi ma'lumotlar qimmatli. Ularni ehtiyot qiling."),
 dict(v="quote", bg="fires", p=dict(q="Nazorat uchun qurilgan tizim eng zaif nuqtaga aylandi.", src="Kiber-tarix"),
  t="Bu voqeaning eng achchiq sabog'i shu: xalqni nazorat qilish uchun qurilgan tizim davlatning o'zi uchun eng zaif nuqtaga aylandi."),
 dict(v="end", bg="tw_600", p=dict(next="Obuna bo'ling — keyingi «Kiber-tarix» filmi tez orada"),
  t="Bu «Kiber-tarix» seriyasi edi. Video foydali bo'lsa, layk bosing va kanalga obuna bo'ling. Fikringizni izohlarda yozing. Keyingi filmda yana bir haqiqiy kiberhujum tarixini ko'rib chiqamiz."),
]
