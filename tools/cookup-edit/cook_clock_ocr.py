import re, numpy as np, cv2, pytesseract
def ocr(c):
    c = c.copy(); c[:15, 118:] = c[40:44, 2:6].mean(axis=(0, 1))
    g = cv2.cvtColor(c, cv2.COLOR_BGR2GRAY); g = cv2.normalize(g, None, 0, 255, cv2.NORM_MINMAX)
    g = cv2.resize(g, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC)
    _, th = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    if th.mean() < 127: th = 255 - th
    inv = cv2.copyMakeBorder(cv2.erode(th, np.ones((5, 5), np.uint8)), 20, 20, 20, 20, cv2.BORDER_CONSTANT, value=255)
    txt = pytesseract.image_to_string(inv, config="--psm 7 -c tessedit_char_whitelist=0123456789:").strip()
    m = re.fullmatch(r"(\d{1,2}):(\d{2}):?(\d{2})", txt)
    if m and 1 <= int(m[2]) <= 16 and int(m[3]) < 24: return [int(m[1]), int(m[2]), int(m[3])]
    return None
