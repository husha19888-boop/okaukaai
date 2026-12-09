"""Admin (egasi) botga yozgan vazifalar navbati: tasks/queue.jsonl. Claude ularni bajaradi va natijani notify.py orqali qaytaradi."""
import json
import time
from pathlib import Path

DIR = Path(__file__).resolve().parent / "tasks"
Q = DIR / "queue.jsonl"


def _load():
    if not Q.exists():
        return []
    return [json.loads(l) for l in Q.read_text(encoding="utf-8").splitlines() if l.strip()]


def _save(items):
    DIR.mkdir(exist_ok=True)
    Q.write_text("".join(json.dumps(i, ensure_ascii=False) + "\n" for i in items), encoding="utf-8")


def add(user_id, text, files=None):
    items = _load()
    tid = (max((i["id"] for i in items), default=0) + 1)
    items.append({"id": tid, "user_id": user_id, "text": text, "files": files or [],
                  "status": "new", "created": time.strftime("%Y-%m-%d %H:%M:%S"), "result": ""})
    _save(items)
    return tid


def pending():
    return [i for i in _load() if i["status"] in ("new", "in_work")]


def recent(n=10):
    return _load()[-n:]


def set_status(tid, status, result=""):
    items = _load()
    for i in items:
        if i["id"] == tid:
            i["status"] = status
            if result:
                i["result"] = result
    _save(items)
