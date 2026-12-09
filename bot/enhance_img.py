"""Rasm sifatini yaxshilash (bepul, lokal — AI API'siz).

Quvur: EXIF to'g'rilash -> yengil denoise -> kattalashtirish (Lanczos) ->
mahalliy kontrast (CLAHE) -> o'tkirlash (unsharp) -> rang biroz jonlanishi.
Og'ir model yo'q, bir rasm odatda 1-4 soniya.
"""
import cv2
import numpy as np
from PIL import Image, ImageOps


def _read_rgb(path):
    """PIL bilan o'qiymiz (EXIF orientatsiyani to'g'rilab), RGB numpy qaytaramiz."""
    img = Image.open(path)
    img = ImageOps.exif_transpose(img)
    img = img.convert("RGB")
    return np.array(img)


def enhance(in_path, out_path, max_side=2048, strength="normal"):
    """Rasmni yaxshilaydi. (ok: bool, info: dict) qaytaradi."""
    rgb = _read_rgb(in_path)
    h, w = rgb.shape[:2]
    bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)

    # 1) Shovqin tozalash (haddan oshirmaymiz — "plastik" bo'lib qolmasin)
    hp = 7 if strength == "strong" else 5
    bgr = cv2.fastNlMeansDenoisingColored(bgr, None, hp, hp, 7, 21)

    # 2) Kattalashtirish: kichik rasm bo'lsa 2x gacha (lekin max_side dan oshmasin)
    scale = 1.0
    longest = max(h, w)
    if longest < 1400:
        scale = min(2.0, max_side / float(longest))
    if scale > 1.01:
        bgr = cv2.resize(bgr, (int(w * scale), int(h * scale)),
                         interpolation=cv2.INTER_LANCZOS4)
    elif longest > max_side:
        # juda katta bo'lsa — kichraytiramiz (server va Telegram uchun)
        s = max_side / float(longest)
        bgr = cv2.resize(bgr, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA)

    # 3) Mahalliy kontrast — CLAHE (L kanalida)
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB)
    L, A, B = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=1.2, tileGridSize=(16, 16))
    L = clahe.apply(L)
    bgr = cv2.cvtColor(cv2.merge((L, A, B)), cv2.COLOR_LAB2BGR)

    # 4) O'tkirlash — unsharp mask
    amount = 1.6 if strength == "strong" else 1.1
    blur = cv2.GaussianBlur(bgr, (0, 0), 2.0)
    bgr = cv2.addWeighted(bgr, 1 + amount * 0.5, blur, -amount * 0.5, 0)

    # 5) Rangni biroz jonlantirish (to'yinganlik +8%)
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1] * 1.08, 0, 255)
    bgr = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)

    out_rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    out = Image.fromarray(out_rgb)
    nh, nw = out_rgb.shape[:2]
    out.save(out_path, quality=92)
    return True, {"in": f"{w}x{h}", "out": f"{nw}x{nh}", "scale": round(scale, 2)}


if __name__ == "__main__":
    import sys
    ok, info = enhance(sys.argv[1], sys.argv[2])
    print("OK" if ok else "FAIL", info)
