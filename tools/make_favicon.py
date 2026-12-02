#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 PDF 转换工具箱的 favicon（与侧栏 brand-logo 视觉一致）。

输出：
  app/web/favicon.ico        （内含 16/32/48 多尺寸）
  app/web/favicon-32.png
  app/web/apple-touch-icon.png （180x180，iOS/桌面书签用）

用法：python3 tools/make_favicon.py
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(HERE, "..", "app", "web")
FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]

BLUE = (59, 130, 246)    # #3b82f6
INDIGO = (99, 102, 241)  # #6366f1


def _font(size):
    for p in FONT_CANDIDATES:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def make(size, text_ratio=0.68, radius_ratio=0.22, ss=8):
    """画一个 size×size 的图标，内部用 ss 倍超采样再缩回，保证边缘抗锯齿。"""
    n = size * ss
    img = Image.new("RGBA", (n, n), (0, 0, 0, 0))

    # 135° 线性渐变：#3b82f6 → #6366f1
    grad = Image.new("RGB", (n, n))
    px = grad.load()
    for y in range(n):
        for x in range(n):
            t = (x + y) / (2.0 * (n - 1))  # 0..1 沿对角线
            px[x, y] = (
                int(BLUE[0] + (INDIGO[0] - BLUE[0]) * t),
                int(BLUE[1] + (INDIGO[1] - BLUE[1]) * t),
                int(BLUE[2] + (INDIGO[2] - BLUE[2]) * t),
            )

    # 圆角遮罩
    mask = Image.new("L", (n, n), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        [0, 0, n - 1, n - 1], radius=int(n * radius_ratio), fill=255
    )
    img.paste(grad, (0, 0), mask)

    # 白色 PDF 文字：先用参考字号量出字宽，再按比例精确反推字号（双向，不靠迭代放大）
    target_w = n * text_ratio
    ref = 100
    ref_box = _font(ref).getbbox("PDF")
    ref_w = ref_box[2] - ref_box[0]
    fs = max(8, int(round(ref * target_w / ref_w)))
    f = _font(fs)
    box = f.getbbox("PDF")
    tw, th = box[2] - box[0], box[3] - box[1]
    d = ImageDraw.Draw(img)
    d.text(
        ((n - tw) / 2 - box[0], (n - th) / 2 - box[1]),
        "PDF",
        font=f,
        fill=(255, 255, 255, 255),
    )

    return img.resize((size, size), Image.LANCZOS)


def main():
    os.makedirs(WEB, exist_ok=True)

    # 大尺寸用于缩放，小尺寸单独排版（小图标字号占比略大，避免糊成一团）
    big = make(256)
    png_path = os.path.join(WEB, "favicon-32.png")
    big.resize((32, 32), Image.LANCZOS).save(png_path)
    big.resize((180, 180), Image.LANCZOS).save(os.path.join(WEB, "apple-touch-icon.png"))

    ico_sizes = [16, 32, 48]
    imgs = [make(16, text_ratio=0.80), make(32, text_ratio=0.74), make(48, text_ratio=0.70)]
    ico_path = os.path.join(WEB, "favicon.ico")
    imgs[-1].save(ico_path, format="ICO", sizes=[(s, s) for s in ico_sizes])

    # 独立预览图（不入包，仅查看效果）
    preview = os.path.join(HERE, "..", "favicon-preview.png")
    canvas = Image.new("RGBA", (420, 200), (255, 255, 255, 255))
    x = 20
    for s in (16, 32, 48, 64, 128):
        ic = make(s) if s != 128 else big.resize((128, 128), Image.LANCZOS)
        canvas.paste(ic, (x, 20), ic)
        x += s + 16
    # 模拟深色浏览器标签栏
    tab = Image.new("RGBA", (140, 40), (32, 40, 52, 255))
    canvas.paste(tab, (20, 150))
    for i, s in enumerate((16, 16, 16)):
        ic = make(s, text_ratio=0.80)
        canvas.paste(ic, (28 + i * 26, 162), ic)
    canvas.save(preview)
    print("生成完成：")
    for p in (ico_path, png_path, os.path.join(WEB, "apple-touch-icon.png"), preview):
        print("  %-52s %d bytes" % (os.path.normpath(p), os.path.getsize(p)))


if __name__ == "__main__":
    main()
