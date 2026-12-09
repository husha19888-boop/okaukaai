"""Services and partner links. Edit prices/links here; no code changes needed elsewhere."""

# key -> (title, price in so'm, what the customer must send, description)
SERVICES = {
    "style": ("🎨 Video uslubini o'zgartirish", 49_000, "video",
              "Videongizni anime, 3D multfilm, kino yoki boshqa uslubga o'tkazamiz (5–10 s)."),
    "ad": ("📣 AI reklama video (30–60 s)", 199_000, "text",
           "Biznesingiz uchun diktor ovozi, musiqa va montajli reklama Reels/Shorts."),
    "voice": ("🎙 Matnni ovozlashtirish", 15_000, "text",
              "O'zbekcha professional diktor ovozi, 1000 belgigacha (MP3)."),
    "shorts": ("✂️ Shorts/Reels montaji", 79_000, "video",
               "Uzun videongizdan subtitr va musiqali 3 ta qisqa video."),
}

STYLES = ["Anime", "3D multfilm", "Kino (cinematic)", "Komiks", "Pixar uslubi", "Qo'lda chizilgan"]

# Official partner/affiliate links only. Replace with your own referral URLs.
PARTNERS = [
    ("ElevenLabs — AI ovoz", "https://elevenlabs.io/"),
    ("Higgsfield — AI video", "https://higgsfield.ai/"),
    ("CapCut — montaj", "https://www.capcut.com/"),
    ("Canva — dizayn", "https://www.canva.com/"),
]
