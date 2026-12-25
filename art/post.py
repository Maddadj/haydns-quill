import cv2, numpy as np, sys
def glow(img, thr=170, k=1.0):
    h, w = img.shape[:2]; small = cv2.resize(img, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
    m = cv2.subtract(small, np.full_like(small, thr)); m = cv2.multiply(m, 3.0)
    g = cv2.addWeighted(cv2.GaussianBlur(m, (0, 0), 6), .9, cv2.GaussianBlur(m, (0, 0), 22), .8, 0)
    return cv2.addWeighted(img, 1, cv2.resize(g, (w, h), interpolation=cv2.INTER_LINEAR), k, 0)
im = cv2.imread('hero_raw.png'); im = glow(im)
h, w = im.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; d = np.hypot((xx - w / 2) / (w / 2), (yy - h * .45) / (h * .62)); v = np.clip(1.08 - .5 * d ** 2.2, .25, 1)
im = (im * v[..., None]).clip(0, 255).astype(np.uint8)
cv2.imwrite('../hero.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, 84])
d = cv2.imread('die_raw.png', cv2.IMREAD_UNCHANGED); rgb = glow(d[..., :3].copy(), 150, .7); a = d[..., 3]
a = cv2.max(a, cv2.GaussianBlur(cv2.cvtColor(cv2.subtract(rgb, d[..., :3]), cv2.COLOR_BGR2GRAY), (0, 0), 2))
out = cv2.resize(np.dstack([rgb, a]), (320, 320), interpolation=cv2.INTER_AREA); cv2.imwrite('../d20.webp', out, [cv2.IMWRITE_WEBP_QUALITY, 86])
