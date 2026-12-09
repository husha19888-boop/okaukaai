"""Rasm sifatini yaxshilash (bepul, lokal — AI API'siz).

Quvur: EXIF to'g'rilash -> denoise -> kattalashtirish (Lanczos) ->
mahalliy kontrast (CLAHE) -> o'tkirlash (unsharp) -> teri/yuz retushi ->
filtr (ixtiyoriy). Og'ir model yo'q, bir rasm odatda 0.3-2 soniya.
"""
import cv2
import numpy as np
from PIL import Image, ImageOps

# Foydalanuvchiga ko'rsatiladigan filtrlar (kalit -> ko'rinadigan nom)
FILTERS = {
    "tabiiy": "🌿 Tabiiy",
    "portret": "👤 Portret (yuz silliq)",
    "yorqin": "🔆 Yorqin",
    "iliq": "🔥 Iliq",
    "sovuq": "❄️ Sovuq",
    "oqqora": "🎞 Oq-qora",
}


def _read_rgb(path):
    img = Image.open(path)
    img = ImageOps.exif_transpose(img)
    img = img.convert("RGB")
    return np.array(img)


def _skin_mask(bgr):
    """Teri rangidagi joylar niqobi (YCrCb) — yumshoq chekkali."""
    ycrcb = cv2.cvtColor(bgr, cv2.COLOR_BGR2YCrCb)
    lower = np.array([0, 133, 77], dtype=np.uint8)
    upper = np.array([255, 173, 127], dtype=np.uint8)
    mask = cv2.inRange(ycrcb, lower, upper)
    mask = cv2.medianBlur(mask, 5)
    mask = cv2.GaussianBlur(mask, (0, 0), 3)
    return mask.astype(np.float32) / 255.0


def face_retouch(bgr, strength=0.5):
    """Teri joylarini silliqlaydi (bilateral), ko'z/chekka o'tkir qoladi."""
    smooth = cv2.bilateralFilter(bgr, 9, 75, 75)
    m = _skin_mask(bgr)[..., None] * float(strength)
    out = bgr.astype(np.float32) * (1 - m) + smooth.astype(np.float32) * m
    return np.clip(out, 0, 255).astype(np.uint8)


def apply_filter(bgr, name):
    if name in ("tabiiy", "auto", None):
        return bgr
    if name == "portret":
        return face_retouch(bgr, 0.8)
    if name == "yorqin":
        out = cv2.convertScaleAbs(bgr, alpha=1.12, beta=10)
        hsv = cv2.cvtColor(out, cv2.COLOR_BGR2HSV).astype(np.float32)
        hsv[..., 1] = np.clip(hsv[..., 1] * 1.15, 0, 255)
        return cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
    if name == "iliq":
        b, g, r = cv2.split(bgr.astype(np.float32))
        r = np.clip(r * 1.08 + 6, 0, 255)
        b = np.clip(b * 0.94, 0, 255)
        return cv2.merge((b, g, r)).astype(np.uint8)
    if name == "sovuq":
        b, g, r = cv2.split(bgr.astype(np.float32))
        b = np.clip(b * 1.08 + 6, 0, 255)
        r = np.clip(r * 0.94, 0, 255)
        return cv2.merge((b, g, r)).astype(np.uint8)
    if name == "oqqora":
        g = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
        return cv2.cvtColor(g, cv2.COLOR_GRAY2BGR)
    return bgr


def enhance(in_path, out_path, max_side=2048, strength="normal", filt="tabiiy", retouch=True):
    """Rasmni yaxshilaydi. (ok: bool, info: dict) qaytaradi."""
    rgb = _read_rgb(in_path)
    h, w = rgb.shape[:2]
    bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)

    # 1) Shovqin tozalash
    hp = 7 if strength == "strong" else 5
    bgr = cv2.fastNlMeansDenoisingColored(bgr, None, hp, hp, 7, 21)

    # 2) Kattalashtirish / juda kattani kichraytirish
    scale = 1.0
    longest = max(h, w)
    if longest < 1400:
        scale = min(2.0, max_side / float(longest))
    if scale > 1.01:
        bgr = cv2.resize(bgr, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_LANCZOS4)
    elif longest > max_side:
        s = max_side / float(longest)
        bgr = cv2.resize(bgr, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA)

    # 3) Mahalliy kontrast (CLAHE, L kanali)
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB)
    L, A, B = cv2.split(lab)
    L = cv2.createCLAHE(clipLimit=1.2, tileGridSize=(16, 16)).apply(L)
    bgr = cv2.cvtColor(cv2.merge((L, A, B)), cv2.COLOR_LAB2BGR)

    # 4) O'tkirlash (unsharp)
    amount = 1.6 if strength == "strong" else 1.0
    blur = cv2.GaussianBlur(bgr, (0, 0), 2.0)
    bgr = cv2.addWeighted(bgr, 1 + amount * 0.5, blur, -amount * 0.5, 0)

    # 5) Rangni biroz jonlantirish
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1] * 1.08, 0, 255)
    bgr = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)

    # 6) Yuz/teri retushi (standart — yengil)
    if retouch and filt != "portret":
        bgr = face_retouch(bgr, 0.45)

    # 7) Filtr
    bgr = apply_filter(bgr, filt)

    out_rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    nh, nw = out_rgb.shape[:2]
    Image.fromarray(out_rgb).save(out_path, quality=92)
    return True, {"in": f"{w}x{h}", "out": f"{nw}x{nh}", "scale": round(scale, 2), "filt": filt}


if __name__ == "__main__":
    import sys
    f = sys.argv[3] if len(sys.argv) > 3 else "tabiiy"
    ok, info = enhance(sys.argv[1], sys.argv[2], filt=f)
    print("OK" if ok else "FAIL", info)
