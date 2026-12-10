import aiosqlite
from config import DB_PATH

SCHEMA = """
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    username TEXT,
    service TEXT NOT NULL,
    style TEXT,
    price INTEGER NOT NULL,
    material_type TEXT,
    material TEXT,
    receipt_file TEXT,
    status TEXT NOT NULL DEFAULT 'new',   -- new, paid_wait, in_work, done, rejected
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS waitlist (
    user_id INTEGER PRIMARY KEY,
    username TEXT,
    full_name TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
"""


async def waitlist_add(user_id, username, full_name):
    """Returns True if newly added, False if already on the list."""
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT 1 FROM waitlist WHERE user_id=?", (user_id,))
        if await cur.fetchone():
            return False
        await db.execute(
            "INSERT INTO waitlist(user_id,username,full_name) VALUES(?,?,?)",
            (user_id, username, full_name))
        await db.commit()
        return True


async def waitlist_has(user_id):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT 1 FROM waitlist WHERE user_id=?", (user_id,))
        return bool(await cur.fetchone())


async def waitlist_count():
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT COUNT(*) FROM waitlist")
        return (await cur.fetchone())[0]


async def waitlist_all(limit=500):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute(
            "SELECT * FROM waitlist ORDER BY id DESC LIMIT ?".replace("id", "rowid"), (limit,))
        return await cur.fetchall()


async def init():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.executescript(SCHEMA)
        await db.commit()


async def create(user_id, username, service, style, price, material_type, material, receipt_file):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            "INSERT INTO orders(user_id,username,service,style,price,material_type,material,receipt_file,status)"
            " VALUES(?,?,?,?,?,?,?,?, 'paid_wait')",
            (user_id, username, service, style, price, material_type, material, receipt_file),
        )
        await db.commit()
        return cur.lastrowid


async def get(order_id):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute("SELECT * FROM orders WHERE id=?", (order_id,))
        return await cur.fetchone()


async def set_status(order_id, status):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE orders SET status=? WHERE id=?", (status, order_id))
        await db.commit()


async def by_user(user_id, limit=10):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute(
            "SELECT * FROM orders WHERE user_id=? ORDER BY id DESC LIMIT ?", (user_id, limit))
        return await cur.fetchall()


async def queue():
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute(
            "SELECT * FROM orders WHERE status IN ('paid_wait','in_work') ORDER BY id")
        return await cur.fetchall()


async def set_setting(key, value):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("INSERT OR REPLACE INTO settings(key,value) VALUES(?,?)", (key, value))
        await db.commit()


async def get_setting(key, default=""):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT value FROM settings WHERE key=?", (key,))
        row = await cur.fetchone()
        return row[0] if row else default


# ---- o'sish: foydalanuvchilar, referal kuponlar, bepul sinov ----
GROWTH_SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    username TEXT,
    ref_by INTEGER,
    coupons INTEGER NOT NULL DEFAULT 0,
    ref_rewarded INTEGER NOT NULL DEFAULT 0,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS trials (
    user_id INTEGER PRIMARY KEY,
    chars INTEGER,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
"""


async def init_growth():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.executescript(GROWTH_SCHEMA)
        await db.commit()


async def register_user(user_id, username, ref_by=None):
    """Returns True if the user is new. A new user who came by a valid link gets 1 coupon."""
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT 1 FROM users WHERE user_id=?", (user_id,))
        if await cur.fetchone():
            await db.execute("UPDATE users SET username=? WHERE user_id=?", (username, user_id))
            await db.commit()
            return False
        if ref_by is not None:
            cur = await db.execute("SELECT 1 FROM users WHERE user_id=?", (ref_by,))
            if ref_by == user_id or not await cur.fetchone():
                ref_by = None
        await db.execute("INSERT INTO users(user_id,username,ref_by,coupons) VALUES(?,?,?,?)",
                         (user_id, username, ref_by, 1 if ref_by else 0))
        await db.commit()
        return True


async def user(user_id):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute("SELECT * FROM users WHERE user_id=?", (user_id,))
        return await cur.fetchone()


async def use_coupon(user_id):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("UPDATE users SET coupons=coupons-1 WHERE user_id=? AND coupons>0", (user_id,))
        await db.commit()
        return cur.rowcount > 0


async def reward_referrer(user_id):
    """On a buyer's first confirmed order: give their referrer 1 coupon. Returns referrer id or None."""
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT ref_by, ref_rewarded FROM users WHERE user_id=?", (user_id,))
        row = await cur.fetchone()
        if not row or not row[0] or row[1]:
            return None
        await db.execute("UPDATE users SET ref_rewarded=1 WHERE user_id=?", (user_id,))
        await db.execute("UPDATE users SET coupons=coupons+1 WHERE user_id=?", (row[0],))
        await db.commit()
        return row[0]


async def ref_count(user_id):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT COUNT(*) FROM users WHERE ref_by=?", (user_id,))
        return (await cur.fetchone())[0]


async def trial_used(user_id):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT 1 FROM trials WHERE user_id=?", (user_id,))
        return await cur.fetchone() is not None


async def trials_today():
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT COUNT(*) FROM trials WHERE date(created_at)=date('now')")
        return (await cur.fetchone())[0]


async def add_trial(user_id, chars):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("INSERT OR IGNORE INTO trials(user_id,chars) VALUES(?,?)", (user_id, chars))
        await db.commit()


async def stats():
    async with aiosqlite.connect(DB_PATH) as db:
        out = {}
        for k, q in {"users": "SELECT COUNT(*) FROM users", "ref_users": "SELECT COUNT(*) FROM users WHERE ref_by IS NOT NULL",
                     "trials": "SELECT COUNT(*) FROM trials", "orders": "SELECT COUNT(*) FROM orders"}.items():
            out[k] = (await (await db.execute(q)).fetchone())[0]
        return out


# ---- Rasm tiniqlashtirgich: bloklash ro'yxati + kunlik limit + jurnal ----
ENHANCE_SCHEMA = """
CREATE TABLE IF NOT EXISTS blocked (
    user_id INTEGER PRIMARY KEY,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS enh_usage (
    user_id INTEGER NOT NULL,
    day TEXT NOT NULL,
    cnt INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY(user_id, day)
);
CREATE TABLE IF NOT EXISTS enh_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    username TEXT,
    file_id TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
"""


async def init_enhance():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.executescript(ENHANCE_SCHEMA)
        await db.commit()


async def is_blocked(user_id):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT 1 FROM blocked WHERE user_id=?", (user_id,))
        return await cur.fetchone() is not None


async def block_user(user_id):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("INSERT OR IGNORE INTO blocked(user_id) VALUES(?)", (user_id,))
        await db.commit()


async def unblock_user(user_id):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DELETE FROM blocked WHERE user_id=?", (user_id,))
        await db.commit()


async def enh_count_today(user_id):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT cnt FROM enh_usage WHERE user_id=? AND day=date('now')", (user_id,))
        row = await cur.fetchone()
        return row[0] if row else 0


async def enh_inc(user_id, username=None, file_id=None):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO enh_usage(user_id,day,cnt) VALUES(?,date('now'),1) "
            "ON CONFLICT(user_id,day) DO UPDATE SET cnt=cnt+1", (user_id,))
        await db.execute("INSERT INTO enh_log(user_id,username,file_id) VALUES(?,?,?)",
                         (user_id, username, file_id))
        await db.commit()


async def enh_today_total():
    """How many images were enhanced today across all users."""
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT COALESCE(SUM(cnt),0) FROM enh_usage WHERE day=date('now')")
        return (await cur.fetchone())[0]


async def enh_total():
    """All-time enhanced images."""
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT COUNT(*) FROM enh_log")
        return (await cur.fetchone())[0]


async def blocked_count():
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT COUNT(*) FROM blocked")
        return (await cur.fetchone())[0]


async def backup_db(dest_path):
    """SQLite-safe online backup to dest_path (works while the bot is live)."""
    async with aiosqlite.connect(DB_PATH) as src:
        async with aiosqlite.connect(dest_path) as dst:
            await src.backup(dst)
