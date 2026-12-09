"""O'z Telegram kanalimizga post: python kanal_post.py "matn" [video.mp4|rasm.jpg] [--tugma "Matn|url"]... (kanal: settings.channel_id)."""
import json
import sqlite3
import sys
from pathlib import Path

from notify import call  # bir xil token va multipart

BOT_LINK = "https://t.me/okauka_ai_bot?start=tg"


def main():
    args = sys.argv[1:]
    buttons = []
    while "--tugma" in args:
        i = args.index("--tugma"); t, u = args[i + 1].split("|", 1); buttons.append([{"text": t, "url": u}]); del args[i:i + 2]
    if not buttons:
        buttons = [[{"text": "🎁 Bepul ovoz sinovi — botga kirish", "url": BOT_LINK}]]
    text, media = args[0], (args[1] if len(args) > 1 else None)
    chat = sqlite3.connect(Path(__file__).with_name("orders.db")).execute(
        "select value from settings where key='channel_id'").fetchone()[0]
    kb = json.dumps({"inline_keyboard": buttons})
    if not media:
        r = call("sendMessage", {"chat_id": chat, "text": text, "parse_mode": "HTML", "reply_markup": json.loads(kb),
                                 "disable_web_page_preview": True})
    else:
        ext = Path(media).suffix.lower()
        kind, method = ("video", "sendVideo") if ext in (".mp4", ".mov") else ("photo", "sendPhoto")
        fields = {"chat_id": chat, "caption": text[:1024], "parse_mode": "HTML", "reply_markup": kb}
        if kind == "video":
            fields["supports_streaming"] = "true"
        r = call(method, fields, (kind, media))
    print("ok" if r.get("ok") else r)


if __name__ == "__main__":
    main()
