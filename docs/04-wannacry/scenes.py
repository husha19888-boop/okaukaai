# Kiber-tarix #4: WannaCry (2017). Har sahna: v = vizual turi, p = ekrandagi ma'lumot, t = diktor matni.
# Diktor matnida raqam va xorijiy nomlar o'zbekcha talaffuzda yozilgan (TTS uchun); subtitrda SUB_FIX to'g'rilaydi.
HUD = "KIBER-TARIX · WANNACRY"

# subtitr uchun: TTS talaffuzi -> to'g'ri yozuv
SUB_FIX = {
    "Vonnakray": "WannaCry", "Eternalblu": "EternalBlue", "Shadou Brokers": "Shadow Brokers",
    "Maykrosoft": "Microsoft", "Vindous": "Windows", "Bitkoin": "Bitcoin",
    "Malver-Tek": "MalwareTech", "Markus Xatchins": "Marcus Hutchins", "Pak Jin Xyok": "Park Jin Hyok",
    "Reno": "Renault", "Soni": "Sony", "okauka ai bot": "@okauka_ai_bot",
}

S = [
 # ---------- ILMOQ (birinchi 15 soniya) ----------
 dict(v="big", p=dict(top="12-MAY, 2017", big="DUNYO QULFLANDI", sub="kasalxonalar · zavodlar · temir yo'llar — 150 davlat"),
  t="Ikki ming o'n yettinchi yil, o'n ikkinchi may. Bir necha soat ichida yuz ellikdan ortiq davlatda kompyuter ekranlari birdan qizarib ketadi. Kasalxonalar, zavodlar va temir yo'llar birin-ketin to'xtaydi."),
 dict(v="term", p=dict(lines=["!! Ooops, your files have been encrypted!", "", "Payment raised in:  23:59:47", "Files lost in:       06:23:59", "", "Send $300 in Bitcoin to continue"]),
  t="Har bir ekranda bir xil xabar: sizning fayllaringiz shifrlab qo'yildi. Qaytarib olish uchun uch yuz dollar talab qilinadi — Bitkoin orqali. Ekranda esa vaqt sanog'i ketyapti."),
 dict(v="net", p=dict(label="~200 000 kompyuter · 150+ davlat", infected=0.5),
  t="Bir kun ichida taxminan ikki yuz mingdan ortiq kompyuter zararlanadi. Hujum yuz ellikka yaqin davlatga yetib boradi. Bu tarixdagi eng keng tarqalgan to'lov dasturlaridan biri edi."),
 dict(v="big", p=dict(top="KIM TO'XTATDI?", big="22 YOSHLI YIGIT", sub="…atigi 10 dollarga — boshlagan kuch esa yillar o'tib ma'lum bo'ldi"),
  t="Uni kim to'xtatdi? Yirik kompaniyami? Davlat kibero'rdusimi? Yo'q. Uni bir xonada o'tirgan yigirma ikki yoshli yigit, atigi o'n dollarga to'xtatdi. Boshlagan kuch esa yillar o'tib ma'lum bo'ldi."),
 dict(v="title", p=dict(series="KIBER-TARIX", title="WANNACRY", sub="Dunyoni qulflagan hujum · 2017"),
  t="Bugun «Kiber-tarix» seriyasida ikki ming o'n yettinchi yildagi Vonnakray hujumi haqida gaplashamiz. Hammasi rasmiy hujjatlar, sud ayblovi va davlat hisobotlariga asoslangan. Videoni oxirigacha ko'ring — oxirida bugun ham sizni himoya qiladigan saboqlar bor."),

 # ---------- 1-BOB ----------
 dict(v="chapter", p=dict(n="1-BOB", title="O'g'irlangan qurol"),
  t="Avval hujum qayerdan boshlanganini tushunib olaylik."),
 dict(v="big", p=dict(top="2017, APREL", big="SIZIB CHIQQAN QUROL", sub="«Shadow Brokers» guruhi maxfiy xakerlik vositalarini e'lon qiladi"),
  t="Ikki ming o'n yettinchi yil, aprel oyi. «Shadou Brokers» nomli guruh internetga bir to'plam maxfiy xakerlik vositalarini tashlaydi. Ularning aytishicha, bu vositalar Amerika razvedkasiga tegishli bo'lgan."),
 dict(v="doc", p=dict(head="SIZIB CHIQQAN VOSITA", title="EternalBlue", body=["Windows tizimidagi fayl almashish", "xizmatidagi zaiflikdan foydalanadi", "", "(texnik tafsilotlar ataylab aytilmaydi)"]),
  t="To'plamdagi eng xavfli vositalardan biri «Eternalblu» deb atalardi. U Vindous tizimidagi fayl almashish xizmatidagi bir zaiflikdan foydalanib, kompyuterga masofadan kirish imkonini berardi. Biz texnik tafsilotlarni ataylab aytmaymiz — maqsad o'rgatish emas, ogohlantirish."),
 dict(v="big", p=dict(top="BIR OY OLDIN", big="MICROSOFT TUZATGANDI", sub="MS17-010 yangilanishi — 2017-yil mart"),
  t="Eng achinarlisi shuki, bu zaiflik oldindan ma'lum edi. Maykrosoft kompaniyasi uni ikki ming o'n yettinchi yilning martida, ya'ni hujumdan bir oy oldin tuzatgan va yangilanish chiqargan edi."),
 dict(v="quote", p=dict(q="Davo allaqachon tayyor edi. Lekin millionlab kompyuterlar uni o'rnatmagan edi.", src="Kiber-tarix"),
  t="Ya'ni davo allaqachon tayyor edi. Ammo millionlab kompyuterlar, ayniqsa eski Vindous tizimlari, bu yangilanishni o'rnatmagandi. Aynan shu e'tiborsizlik ochiq eshik bo'lib qoldi."),

 # ---------- 2-BOB ----------
 dict(v="chapter", p=dict(n="2-BOB", title="12-may, juma"),
  t="Va o'sha juma kuni keladi."),
 dict(v="timeline", p=dict(time="12-may, tong", ev="Ispaniya va Britaniyada birinchi signallar", note="qurt o'zi tarqalardi — hech kim bosishi shart emas"),
  t="O'n ikkinchi may, juma tongi. Dastlabki signallar Ispaniya va Britaniyadan keladi. Vonnakray oddiy virusdan farq qilardi: u o'zi tarqalardi. Bitta zararlangan kompyuter yetarli edi — qolganiga qurt o'zi o'tib ketardi."),
 dict(v="net", p=dict(label="Qurt tarqalmoqda…", infected=0.7),
  t="Bir necha soat ichida hujum butun dunyoga yoyiladi. Zararlangan bitta kompyuter o'sha tarmoqdagi barcha himoyalanmagan kompyuterlarni ketma-ket qulflay boshlaydi."),
 dict(v="list", p=dict(title="Zarar ko'rganlar", items=["Britaniya sog'liqni saqlash tizimi (NHS)", "Ispaniya — yirik aloqa kompaniyasi", "Germaniya temir yo'llari", "Renault zavodlari (Fransiya)", "Rossiya — banklar va idoralar"]),
  t="Qurbonlar ro'yxati hayratlanarli edi: Britaniya kasalxonalari, Ispaniyaning yirik aloqa kompaniyasi, Germaniya temir yo'l tizimi, Fransiyadagi Reno avtomobil zavodlari, Rossiyadagi banklar va davlat idoralari."),
 dict(v="term", p=dict(lines=["Send $300 to Bitcoin address", "", "if not paid in 3 days  -> $600", "if not paid in 7 days  -> files deleted"]),
  t="To'lov talabi hammaga bir xil edi: uch yuz dollar. Uch kun ichida to'lanmasa — olti yuz dollar. Bir hafta ichida to'lanmasa, fayllaringiz butunlay o'chiriladi, deb qo'rqitilardi."),

 # ---------- 3-BOB ----------
 dict(v="chapter", p=dict(n="3-BOB", title="Kasalxonalar to'xtadi"),
  t="Hujumning eng og'ir zarbasi Britaniya kasalxonalariga tushdi."),
 dict(v="big", p=dict(top="BRITANIYA · NHS", big="236 TARMOQDAN 81 TASI", sub="qo'shimcha ~595 oilaviy shifokor amaliyoti zarar ko'rdi"),
  t="Britaniya milliy sog'liqni saqlash tizimida ikki yuz o'ttiz oltita mahalliy tarmoqdan sakson birtasi zarar ko'rdi. Bundan tashqari, taxminan besh yuz to'qson beshta oilaviy shifokor amaliyoti ham ishdan chiqdi."),
 dict(v="big", p=dict(top="OQIBAT", big="~19 000 QABUL BEKOR", sub="operatsiyalar kechiktirildi, bemorlar boshqa kasalxonaga yo'naltirildi"),
  t="Rasmiy tekshiruvga ko'ra, taxminan o'n to'qqiz mingga yaqin bemor qabuli bekor qilindi. Ba'zi operatsiyalar kechiktirildi, tez yordam mashinalari boshqa kasalxonalarga yo'naltirildi."),
 dict(v="doc", p=dict(head="MILLIY AUDIT BOSHQARMASI · 2017", title="Investigation: WannaCry & the NHS", body=["Hech qanday bemor ma'lumoti", "o'g'irlanmagan", "", "«Oddiy xavfsizlik choralari bilan", "oldini olish mumkin edi»"]),
  t="Britaniya Milliy audit boshqarmasining hisobotida ikkita muhim xulosa bor edi. Birinchisi: hujumda hech qanday bemor ma'lumoti o'g'irlanmagan. Ikkinchisi: bu hujumning oldini oddiy xavfsizlik choralari bilan olish mumkin edi."),
 dict(v="quote", p=dict(q="Hech kim to'lovni to'lamadi — lekin uzilishning asl narxini hech kim hisoblay olmadi.", src="Milliy audit boshqarmasi, 2017 (mazmuni)"),
  t="Hisobotda yana aytilishicha, kasalxonalarning hech biri to'lovni to'lamagan. Ammo xizmatlar uzilishining asl narxini, ya'ni bekor qilingan qabullar, qo'shimcha mehnat va tiklash xarajatlarini aniq hisoblashning iloji bo'lmagan."),

 # ---------- 4-BOB ----------
 dict(v="chapter", p=dict(n="4-BOB", title="10 dollarlik to'xtatish"),
  t="Va mana, hikoyadagi eng kutilmagan burilish."),
 dict(v="profile", p=dict(name="Markus Xatchins (MalwareTech)", rows=["Britaniyalik kiberxavfsizlik tadqiqotchisi", "O'sha paytda 22 yosh", "Uyida ishlab, qurt kodini tahlil qilardi"]),
  t="O'sha kuni Markus Xatchins ismli yigirma ikki yoshli britaniyalik tadqiqotchi uyida o'tirib, Vonnakray kodini tahlil qilardi. U internetda «Malver-Tek» taxallusi bilan tanilgan edi."),
 dict(v="big", p=dict(top="KODNING ICHIDA", big="G'ALATI DOMEN NOMI", sub="ro'yxatdan o'tmagan, ma'nosiz uzun internet-manzil"),
  t="Kodni o'rganar ekan, u g'alati bir narsani payqadi: dastur ichida uzun va ma'nosiz bir internet-manzil, ya'ni domen nomi yozilgan edi. Qizig'i, bu manzil hali hech kim tomonidan ro'yxatdan o'tkazilmagandi."),
 dict(v="timeline", p=dict(time="12-may, kunduzi", ev="Xatchins o'sha domenni ~10 dollarga ro'yxatdan o'tkazadi", note="maqsad: hujum trafigini kuzatish edi"),
  t="Xatchins o'sha domenni atigi o'n dollarga ro'yxatdan o'tkazadi. Uning maqsadi oddiy edi: zararlangan kompyuterlar qayerga ulanayotganini kuzatmoqchi bo'lgan."),
 dict(v="big", p=dict(top="KUTILMAGAN NATIJA", big="TARQALISH TO'XTADI", sub="o'sha domen «to'xtatish tugmasi» bo'lib chiqdi"),
  t="Ammo ajoyib narsa yuz berdi. Domen ishga tushishi bilan qurtning tarqalishi keskin sekinlashdi. Ma'lum bo'lishicha, dastur o'sha manzil javob bermasa tarqalaveradigan, javob bersa to'xtaydigan qilib yozilgan edi."),
 dict(v="quote", p=dict(q="Men domenni hujumni kuzatish uchun oldim. Uning «to'xtatish tugmasi» ekanini keyin bildim.", src="Markus Xatchins (mazmuni)"),
  t="Xatchinsning o'zi keyinchalik aytganidek, u bu domen «to'xtatish tugmasi» ekanini oldindan bilmagan. U shunchaki hujumni kuzatmoqchi bo'lgan va tasodifan minglab kompyuterlarni qutqargan. Lekin xavf hali to'liq o'tmagan edi."),

 # ---------- 5-BOB ----------
 dict(v="chapter", p=dict(n="5-BOB", title="Hujjatlar nima deydi"),
  t="Endi eng muhim savolga o'tamiz: buni kim boshlagan edi?"),
 dict(v="doc", p=dict(head="AQSh ADLIYA VAZIRLIGI · 2018", title="DOJ v. Park Jin Hyok", body=["Jinoiy ariza · iyun 2018", "ommaga e'lon: sentyabr 2018", "", "FBI maxsus agenti N. Shields"]),
  t="Javob bir yildan ko'proq vaqtdan keyin keldi. Ikki ming o'n sakkizinchi yilda Amerika Adliya vazirligi rasmiy jinoiy ariza e'lon qildi. Unda hujumda bitta shaxs, Pak Jin Xyok, ayblandi."),
 dict(v="quote", p=dict(q="Ayblovga ko'ra, WannaCry'ning uchala versiyasi ham «Lazarus» guruhiga tegishli.", src="AQSh Adliya vazirligi ayblovi, 2018"),
  t="Hujjatga ko'ra, Pak Jin Xyok Shimoliy Koreya davlati qo'llab-quvvatlagan «Lazarus» nomli xakerlar guruhida ishlagan. Texnik tahlilga asoslangan ayblovda Vonnakrayning uchala versiyasi ham shu guruhga bog'landi."),
 dict(v="list", p=dict(title="Xuddi shu guruhga bog'langan", items=["2014 — Sony Pictures kompaniyasiga hujum", "2016 — Bangladesh bankidan 81 mln $ o'g'irlik", "2017 — WannaCry hujumi"]),
  t="Ayblovda bu guruh boshqa yirik hujumlarga ham bog'landi: ikki ming o'n to'rtinchi yilda Soni kinokompaniyasiga hujum, ikki ming o'n oltinchi yilda Bangladesh bankidan sakson bir million dollar o'g'irlash, va nihoyat, Vonnakray."),
 dict(v="big", p=dict(top="MUHIM OGOHLANTIRISH", big="AYBLOV — HUKM EMAS", sub="Shimoliy Koreya rad etdi · ayblanuvchi sudga chiqmadi"),
  t="Bu yerda bir muhim narsani ta'kidlash kerak. Bu — ayblov, ya'ni rasmiy da'vo, lekin hali sud hukmi emas. Ayblanuvchi Shimoliy Koreyada deb hisoblanadi va sudga chiqmagan. Shimoliy Koreya esa aybini butunlay rad etgan."),

 # ---------- 6-BOB ----------
 dict(v="chapter", p=dict(n="6-BOB", title="Zararning ko'lami"),
  t="Xo'sh, bu hujum dunyoga qancha turdi?"),
 dict(v="big", p=dict(top="ZARAR BAHOLARI", big="100 mln $ — 4 mlrd $", sub="manbalarda baholar juda turlicha · aniq raqam yo'q"),
  t="Zarar miqdori haqida baholar juda turlicha. Turli manbalarda yuz million dollardan to'rt milliard dollargacha raqamlar keltiriladi. Aniq hisob yo'q, chunki yo'qotishlar o'nlab davlatlarda, turli sohalarda tarqalgan edi."),
 dict(v="quote", p=dict(q="Hujum uch kun davom etdi, lekin uning saboqlari hali ham davom etmoqda.", src="Kiber-tarix"),
  t="Hujumning asosiy to'lqini atigi uch-to'rt kun davom etdi. Ammo u butun dunyoga bitta achchiq haqiqatni ko'rsatdi: zamonaviy hayot — kasalxona, zavod, bank — hammasi kompyuterlarga bog'liq. Va ularning himoyasi ko'pincha e'tiborsiz qolgan."),

 # ---------- 7-BOB ----------
 dict(v="chapter", p=dict(n="7-BOB", title="Bugungi saboqlar"),
  t="Endi eng muhim qismga o'tamiz. Vonnakray bizga nimani o'rgatdi? Keling, saboqlarni birma-bir ko'rib chiqamiz."),
 dict(v="lesson", p=dict(n="1", title="Yangilanishni kechiktirmang", tip="yangilanish — bezovta qiluvchi narsa emas, himoya"),
  t="Birinchi saboq: yangilanishni hech qachon kechiktirmang. Vonnakray foydalangan teshik hujumdan bir oy oldin tuzatilgan edi. Agar kompyuterlar o'z vaqtida yangilangan bo'lsa, hujum kuchsiz chiqardi. Yangilanish bezovta qiluvchi narsa emas — bu himoya."),
 dict(v="lesson", p=dict(n="2", title="Zaxira nusxa saqlang", tip="fayllar nusxasi bo'lsa, to'lov talabi kuchini yo'qotadi"),
  t="Ikkinchi saboq: muhim fayllaringizning zaxira nusxasini saqlang. Fayllaringizning boshqa joyda nusxasi bo'lsa, hech qanday to'lov dasturi sizni garovga ola olmaydi. Siz shunchaki tizimni tozalab, nusxadan tiklaysiz."),
 dict(v="lesson", p=dict(n="3", title="To'lovni to'lamang", tip="to'lasangiz ham fayl qaytishiga kafolat yo'q"),
  t="Uchinchi saboq: to'lov dasturi sizni qulflasa, to'lovni to'lamang. Pul bersangiz ham fayllaringiz qaytishiga hech qanday kafolat yo'q. Qolaversa, har bir to'lov bunday jinoyatni yanada rag'batlantiradi."),
 dict(v="lesson", p=dict(n="4", title="Eski tizim — ochiq xavf", tip="qo'llab-quvvatlanmaydigan dastur va qurilmalar katta risk"),
  t="To'rtinchi saboq: eski, qo'llab-quvvatlanmaydigan tizimlardan ehtiyot bo'ling. Vonnakrayning asosiy qurbonlari yangilanmaydigan eski Vindous kompyuterlar edi. Ishlayapti degani — xavfsiz degani emas."),
 dict(v="lesson", p=dict(n="5", title="Bitta zaif nuqta — butun tarmoq", tip="bitta e'tiborsiz kompyuter butun tashkilotni ochib qo'yadi"),
  t="Va beshinchi saboq: tarmoqda bitta zaif nuqta yetarli. Qurt o'zi tarqalgani uchun, bitta yangilanmagan kompyuter butun kasalxonani yoki zavodni ochiq qoldirgan. Xavfsizlik — jamoaviy mas'uliyat."),

 # ---------- XULOSA ----------
 dict(v="net", p=dict(label="Bitta yangilanmagan kompyuter — butun tarmoq xavfda", infected=0.2),
  t="Xulosa qilib aytganda, Vonnakray internetning o'smirlik davridagi eng katta ogohlantirish bo'ldi. U bitta e'tiborsizlik qanday qilib butun bir mamlakatning kasalxonalarini to'xtatib qo'yishi mumkinligini ko'rsatdi."),
 dict(v="big", p=dict(top="BUGUN", big="HAR BIRIMIZ NISHON", sub="himoya endi faqat kompaniyalar emas, har bir foydalanuvchi vazifasi"),
  t="Bugun to'lov dasturlari yanada ko'paygan. Ular endi nafaqat yirik kompaniyalarni, balki oddiy odamlarni ham nishonga oladi. Shuning uchun o'zingizni himoya qilish endi har birimizning vazifamiz."),
 dict(v="end", p=dict(next="Keyingi film: Stuxnet — zavodni buzgan virus"),
  t="Agar bu hikoya foydali bo'lgan bo'lsa, kanalga obuna bo'ling va qo'ng'iroqchani bosing. «Kiber-tarix» seriyasida keyingi safar yana bir haqiqiy voqea bo'ladi. Izohlarda yozing: siz qaysi kiberhujum haqida bilmoqchisiz? Ko'rishguncha, xayr!"),
 dict(v="big", p=dict(top="SOVG'A", big="BEPUL OVOZ SINOVI", sub="Telegram: @okauka_ai_bot — o'zbekcha AI diktor ovozi"),
  t="O'zbekcha sun'iy intellekt diktor ovozini bepul sinab ko'ring: Telegramda, okauka ai bot. Havolani video tavsifida qoldiramiz."),
]
