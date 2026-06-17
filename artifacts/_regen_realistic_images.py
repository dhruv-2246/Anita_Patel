"""
Regenerate img_09.jpg (load-bearing signal) as a realistic simulated phone capture,
and apply a phone-photo realism pass (EXIF + sensor noise + vignette + varied
resolution) to the noise images so the media stops reading as uniform synthetic tiles.

The media-only graded value (Secure Messaging target >= 75% completion) is preserved
and kept clearly legible.
"""
import os, random, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
from PIL.ExifTags import Base, IFD

try:
    import pillow_heif
    pillow_heif.register_heif_opener()
    HEIF = True
except Exception:
    HEIF = False

OUT = os.path.join(os.path.dirname(__file__), "files")
SEED = 20261013
random.seed(SEED)
np.random.seed(SEED % (2**32 - 1))


def font(sz, bold=False):
    for name in (("arialbd.ttf" if bold else "arial.ttf"), "C:/Windows/Fonts/arial.ttf"):
        try:
            return ImageFont.truetype(name, sz)
        except Exception:
            continue
    return ImageFont.load_default()


def hand_font(sz):
    for name in ("C:/Windows/Fonts/seguisc.ttf", "C:/Windows/Fonts/comici.ttf",
                 "C:/Windows/Fonts/comic.ttf", "C:/Windows/Fonts/inkfree.ttf"):
        try:
            return ImageFont.truetype(name, sz)
        except Exception:
            continue
    return font(sz, True)


def find_coeffs(dst, src):
    A = []
    for (xd, yd), (xs, ys) in zip(dst, src):
        A.append([xs, ys, 1, 0, 0, 0, -xd * xs, -xd * ys])
        A.append([0, 0, 0, xs, ys, 1, -yd * xs, -yd * ys])
    A = np.array(A, dtype=float)
    B = np.array(list(sum(dst, ()))) if False else np.array([c for p in dst for c in p], dtype=float)
    res = np.linalg.solve(A, B)
    return res.tolist()


def jitter_text(d, xy, text, fnt, fill, jit=4):
    x, y = xy
    for ch in text:
        dy = random.randint(-jit, jit)
        d.text((x, y + dy), ch, font=fnt, fill=fill)
        x += d.textlength(ch, font=fnt)


def paper_grain(img, amount=6):
    arr = np.asarray(img).astype(np.int16)
    noise = np.random.normal(0, amount, arr.shape[:2])[:, :, None]
    arr = np.clip(arr + noise, 0, 255).astype(np.uint8)
    return Image.fromarray(arr)


def wood_desk(size):
    w, h = size
    base = np.zeros((h, w, 3), dtype=np.float32)
    base[..., 0], base[..., 1], base[..., 2] = 120, 92, 62
    xs = np.linspace(0, 1, w)[None, :]
    grain = (np.sin(xs * 60 + np.random.rand() * 6) * 8
             + np.sin(xs * 17 + np.random.rand() * 6) * 6)
    base += grain[..., None]
    base += np.random.normal(0, 5, (h, w, 1))
    return Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))


def lighting_gradient(img, cx=0.35, cy=0.3, strength=0.55):
    w, h = img.size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dx = (xx / w - cx)
    dy = (yy / h - cy)
    dist = np.sqrt(dx * dx + dy * dy)
    gain = 1.0 + strength * (0.5 - dist)
    gain = np.clip(gain, 0.6, 1.45)[..., None]
    warm = np.array([1.04, 1.0, 0.94], dtype=np.float32)
    arr = np.asarray(img).astype(np.float32) * gain * warm
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def vignette(img, strength=0.5):
    w, h = img.size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dx = (xx / w - 0.5); dy = (yy / h - 0.5)
    r = np.sqrt(dx * dx + dy * dy) / 0.7071
    mask = 1.0 - strength * np.clip(r - 0.35, 0, 1) ** 2
    arr = np.asarray(img).astype(np.float32) * mask[..., None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def sensor_noise(img, sigma=3.2):
    arr = np.asarray(img).astype(np.float32)
    arr += np.random.normal(0, sigma, arr.shape)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def chromatic_aberration(img, shift=2):
    r, g, b = img.split()
    r = ImageChops.offset(r, shift, 0)
    b = ImageChops.offset(b, -shift, 0)
    return Image.merge("RGB", (r, g, b))


def phone_exif(w, h, dt="2026:10:13 20:14:33", iso=320, exp=(1, 60), fnum=(16, 10),
               focal=(51, 10), model="iPhone 13"):
    exif = Image.Exif()
    exif[0x010F] = "Apple"            # Make
    exif[0x0110] = model              # Model
    exif[0x0131] = "16.6"             # Software
    exif[0x0132] = dt                 # DateTime
    exif[0x0112] = 1                  # Orientation
    ex = exif.get_ifd(IFD.Exif)
    ex[0x9003] = dt                   # DateTimeOriginal
    ex[0x9004] = dt                   # DateTimeDigitized
    ex[0x829A] = exp                  # ExposureTime
    ex[0x829D] = fnum                 # FNumber
    ex[0x8827] = iso                  # ISOSpeedRatings
    ex[0x920A] = focal                # FocalLength
    ex[0xA405] = 26                   # FocalLengthIn35mmFilm
    ex[0x8822] = 2                    # ExposureProgram
    ex[0x9207] = 5                    # MeteringMode
    ex[0x9209] = 16                   # Flash
    ex[0xA403] = 0                    # WhiteBalance
    ex[0xA434] = "iPhone 13 back dual wide camera 5.1mm f/1.6"  # LensModel
    ex[0xA433] = "Apple"              # LensMake
    ex[0xA002] = w                    # PixelXDimension
    ex[0xA003] = h                    # PixelYDimension
    return exif


def save_jpeg_min_bpp(img, path, exif, min_bpp=0.34, start_q=92):
    cur = img
    for _ in range(6):
        w, h = cur.size
        for q in range(start_q, 101, 2):
            cur.save(path, "JPEG", quality=q, exif=exif, subsampling=0,
                     progressive=True)
            bpp = os.path.getsize(path) / (w * h)
            if bpp >= min_bpp:
                return bpp, (w, h), q
        cur = cur.resize((int(w * 0.9), int(h * 0.9)), Image.LANCZOS)
    return os.path.getsize(path) / (cur.size[0] * cur.size[1]), cur.size, 100


def make_img_09():
    PW, PH = 1700, 2240
    paper = Image.new("RGB", (PW, PH), (250, 247, 240))
    paper = paper_grain(paper, 5)
    d = ImageDraw.Draw(paper)
    d.rectangle([70, 70, PW - 70, PH - 70], outline=(208, 202, 190), width=3)
    d.text((150, 130), "Trillium Portal - screen study", font=font(58, True), fill=(46, 46, 46))
    d.text((150, 230), "Secure Messaging", font=font(82, True), fill=(22, 22, 22))
    d.rectangle([150, 400, PW - 150, 520], outline=(165, 165, 165), width=3)
    d.rectangle([150, 560, 980, 1820], outline=(165, 165, 165), width=3)
    d.rectangle([1030, 560, PW - 150, 1820], outline=(165, 165, 165), width=3)
    for i in range(7):
        y = 620 + i * 165
        d.line([185, y, 940, y], fill=(198, 198, 198), width=3)
        d.line([185, y + 56, 800, y + 56], fill=(220, 220, 220), width=3)
    red = (192, 36, 32)
    hf = hand_font(74)
    jitter_text(d, (1040, 250), "target >= 75%", hf, red, jit=5)
    jitter_text(d, (1040, 340), "completion", hf, red, jit=5)
    jitter_text(d, (1040, 450), "(not clearing it yet!)", hand_font(52), red, jit=4)
    for k in range(3):
        d.line([1035 + k, 330 + k, 1560 + k, 326 + k], fill=red, width=4)

    shadow_canvas = Image.new("RGB", (2520, 3200), (108, 82, 54))
    sh = Image.new("L", shadow_canvas.size, 0)
    ImageDraw.Draw(sh).rectangle([430, 470, 430 + PW, 470 + PH], fill=120)
    sh = sh.filter(ImageFilter.GaussianBlur(34))
    desk = wood_desk(shadow_canvas.size)
    desk = Image.composite(Image.new("RGB", desk.size, (40, 28, 18)), desk, sh)
    desk.paste(paper, (410, 450))

    src = [(410, 450), (410 + PW, 450), (410 + PW, 450 + PH), (410, 450 + PH)]
    dst = [(470, 405), (410 + PW + 30, 470), (410 + PW - 70, 450 + PH + 40), (360, 450 + PH - 30)]
    coeffs = find_coeffs(src, dst)
    warped = desk.transform(desk.size, Image.PERSPECTIVE, coeffs,
                            resample=Image.BICUBIC, fillcolor=(112, 86, 58))

    img = lighting_gradient(warped, 0.34, 0.28, 0.5)
    img = vignette(img, 0.5)
    img = chromatic_aberration(img, 2)
    img = img.filter(ImageFilter.GaussianBlur(0.8))
    img = sensor_noise(img, 3.0)
    img = img.resize((3024, 4032), Image.LANCZOS)

    out = os.path.join(OUT, "img_09.jpg")
    bpp, (W, H), q = save_jpeg_min_bpp(img, out, phone_exif(3024, 4032,
                                       dt="2026:10:13 20:14:33", iso=400))
    print(f"wrote realistic img_09.jpg -> {os.path.getsize(out)//1024} KB "
          f"{W}x{H} q{q} bpp={bpp:.3f}")


NOISE = [
    ("img_01.jpg", "balcony herb garden", (86, 122, 70), "iPhone 12", "2026:05:18 08:12:00", 64),
    ("img_02.jpg", "YMCA basketball", (150, 96, 52), "iPhone 12", "2026:05:23 11:40:00", 200),
    ("img_03.jpg", "Instant Pot dinner", (170, 120, 60), "iPhone 13", "2026:06:01 19:05:00", 500),
    ("img_04.jpg", "lo-fi playlist", (70, 80, 120), "iPhone 12", "2026:04:14 22:02:00", 800),
    ("img_05.jpg", "design book shelf", (110, 95, 80), "iPhone 13", "2026:05:30 17:21:00", 250),
    ("img_07.jpg", "Cultural Trail run", (80, 110, 90), "iPhone 12", "2026:06:02 07:18:00", 80),
    ("img_08.jpg", "kitchen reno idea", (130, 130, 120), "iPhone 13", "2026:05:11 14:33:00", 160),
    ("img_10.jpg", "whiteboard sketch", (200, 200, 200), "iPhone 12", "2026:03:09 13:00:00", 100),
    ("img_11.jpg", "recipe card", (210, 195, 160), "iPhone 13", "2026:04:21 18:44:00", 320),
    ("img_12.jpg", "design meetup badge", (60, 70, 90), "iPhone 12", "2026:05:06 19:30:00", 640),
    ("img_14.jpg", "Subaru odometer", (50, 55, 65), "iPhone 13", "2026:06:10 09:15:00", 500),
    ("img_15.jpg", "herb seed packet", (140, 150, 90), "iPhone 12", "2026:05:13 10:05:00", 200),
]
NOISE_HEIC = [
    ("img_06.heic", "weekend trip", (90, 100, 110), "iPhone 13", "2026:05:24 16:40:00", 250),
    ("img_13.heic", "street photo", (95, 95, 100), "iPhone 12", "2026:05:29 18:55:00", 800),
]
RES = [(3024, 4032), (4032, 3024), (3088, 2316), (2316, 3088), (3000, 4000)]


def make_noise(name, caption, color, model, dt, iso, heic=False):
    w, h = random.choice(RES)
    base = np.zeros((h, w, 3), dtype=np.float32)
    for c in range(3):
        base[..., c] = color[c]
    base += np.random.normal(0, 9, (h, w, 1))
    yy = np.linspace(0.85, 1.15, h)[:, None, None]
    base *= yy
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    fs = max(40, w // 26)
    d.text((w // 12, int(h * 0.44)), caption, font=font(fs, True), fill=(245, 245, 240))
    im = vignette(im, 0.42)
    im = im.filter(ImageFilter.GaussianBlur(random.uniform(0.4, 1.1)))
    im = sensor_noise(im, random.uniform(2.0, 4.0))
    path = os.path.join(OUT, name)
    exif = phone_exif(w, h, dt=dt, iso=iso, model=model)
    if heic:
        if not HEIF:
            print("skip (no heif):", name); return
        im.save(path, format="HEIF", quality=88, exif=exif)
    else:
        save_jpeg_min_bpp(im, path, exif)
    print("wrote", name, os.path.getsize(path) // 1024, "KB", f"{im.size[0]}x{im.size[1]}")


if __name__ == "__main__":
    make_img_09()
    for n, c, col, m, dt, iso in NOISE:
        make_noise(n, c, col, m, dt, iso, heic=False)
    for n, c, col, m, dt, iso in NOISE_HEIC:
        make_noise(n, c, col, m, dt, iso, heic=True)
    print("done")
