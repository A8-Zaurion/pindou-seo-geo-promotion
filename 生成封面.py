"""拼豆拾趣 16:9 极简手作笔记风封面生成器（去营销味、去AI味、留白耐看，0 Token）。

风格原则：
- 暖白纸感底色 + 充足留白 + 零营销胶囊/零花哨装饰条
- 左侧只放「一句痛点大白话主标题 + 一句简短副标 + 左下角极轻署名」
- 右侧放 1–2 张干净高清的真实画面卡片（主视觉居中落在公众号 2.35:1 安全区内）

用法示例：
  python 生成封面.py --out "封面/第01期-封面.png" ^
    --title "第一次玩拼豆\n别乱买大套装" ^
    --sub "只备这 6 样，一次烫平不翘边" ^
    --img1 "图片/08-辅助拼豆放大-荧光高亮与连格计数.jpg" ^
    --img2 "图片/12-模拟烫豆-3D毛巾烫.jpg"
"""
from __future__ import annotations

import argparse
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont


BASE_DIR = Path(__file__).resolve().parent
DEFAULT_BRAND = BASE_DIR / "封面" / "brand.png"
FONT_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"
FONT_REG = r"C:\Windows\Fonts\msyh.ttc"


def load_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def rounded_mask(size: tuple[int, int], radius: int) -> Image.Image:
    mask = Image.new("L", size, 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle([0, 0, size[0] - 1, size[1] - 1], radius=radius, fill=255)
    return mask


def prepare_clean_card(img_path: Path, target_w: int, target_h: int, radius: int = 20) -> Image.Image:
    """裁去手机顶部状态栏与过多小程序顶栏，保留最干净的核心实景画面。"""
    im = Image.open(img_path).convert("RGB")
    w, h = im.size
    # 裁去顶部约 9.5%（手机状态栏 + 小程序胶囊栏），让画面更像纯净作品/界面实拍，去推销感
    crop_top = int(h * 0.095)
    im = im.crop((0, crop_top, w, h))

    scale = target_w / im.width
    new_h = int(im.height * scale)
    im = im.resize((target_w, new_h), Image.Resampling.LANCZOS)
    if new_h >= target_h:
        im = im.crop((0, 0, target_w, target_h))
    else:
        bg = Image.new("RGB", (target_w, target_h), (250, 249, 246))
        bg.paste(im, (0, 0))
        im = bg

    pad = 6
    card_w, card_h = target_w + pad * 2, target_h + pad * 2
    card = Image.new("RGBA", (card_w, card_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(card)
    draw.rounded_rectangle(
        [0, 0, card_w - 1, card_h - 1],
        radius=radius + 3,
        fill=(255, 255, 255, 255),
        outline=(232, 228, 220, 255),
        width=2,
    )
    card.paste(im, (pad, pad), rounded_mask((target_w, target_h), radius))

    shadow_pad = 26
    out_w, out_h = card_w + shadow_pad * 2, card_h + shadow_pad * 2
    layer = Image.new("RGBA", (out_w, out_h), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (out_w, out_h), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow)
    sdraw.rounded_rectangle(
        [shadow_pad + 2, shadow_pad + 10, shadow_pad + card_w + 2, shadow_pad + card_h + 10],
        radius=radius + 3,
        fill=(32, 36, 33, 28),
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(14))
    layer.alpha_composite(shadow)
    layer.alpha_composite(card, (shadow_pad, shadow_pad))
    return layer


def generate_cover(
    out_path: Path,
    title: str,
    subtitle: str,
    img1: Path,
    img2: Path | None = None,
    kicker: str = "",
    brand_path: Path = DEFAULT_BRAND,
) -> Path:
    W, H = 1280, 720
    # 干净温润的纸质感纯暖白底色，无花哨渐变与营销条
    canvas = Image.new("RGBA", (W, H), (248, 246, 241, 255))
    draw = ImageDraw.Draw(canvas)

    # 左侧排版区（严格在公众号 2.35:1 居中安全区 y=110~610 内）
    left_x = 84

    # 极克制的顶部小眉题（如 "拼豆笔记 · 01"，纯文字无大色块胶囊）
    cur_y = 176
    if kicker:
        f_kick = load_font(FONT_REG, 22)
        draw.text((left_x, cur_y), kicker, font=f_kick, fill=(145, 134, 118, 255))
        cur_y += 46

    # 主标题：大白话、醒目、克制
    lines = [line.strip() for line in title.replace("\\n", "\n").splitlines() if line.strip()]
    max_len = max((len(line) for line in lines), default=8)
    title_size = 66 if max_len <= 8 else (58 if max_len <= 10 else 50)
    f_title = load_font(FONT_BOLD, title_size)
    for line in lines[:3]:
        draw.text((left_x, cur_y), line, font=f_title, fill=(34, 38, 35, 255))
        cur_y += int(title_size * 1.32)

    # 一条很细很轻的短横线 + 安静的副标题
    cur_y += 14
    draw.rectangle([left_x, cur_y, left_x + 48, cur_y + 3], fill=(176, 146, 98, 255))
    cur_y += 26

    if subtitle:
        f_sub = load_font(FONT_REG, 26)
        draw.text((left_x, cur_y), subtitle, font=f_sub, fill=(104, 108, 104, 255))

    # 左下角极低调署名（小圆角头像 + 浅灰小字，像杂志角标，零广告感）
    foot_y = 556
    text_x = left_x
    if brand_path.is_file():
        logo = Image.open(brand_path).convert("RGBA").resize((30, 30), Image.Resampling.LANCZOS)
        canvas.alpha_composite(logo, (left_x, foot_y - 2))
        text_x = left_x + 40
    f_foot = load_font(FONT_REG, 20)
    draw.text((text_x, foot_y), "拼豆拾趣 · 手作攻略", font=f_foot, fill=(154, 152, 145, 255))

    # 右侧真机实景卡片（去胶囊栏，更像真实作品与实测画面）
    if img2 and img2.is_file():
        card_back = prepare_clean_card(img2, target_w=268, target_h=440, radius=18)
        card_front = prepare_clean_card(img1, target_w=282, target_h=472, radius=20)
        canvas.alpha_composite(card_back, (916, 126))
        canvas.alpha_composite(card_front, (682, 104))
    else:
        card_single = prepare_clean_card(img1, target_w=316, target_h=496, radius=20)
        canvas.alpha_composite(card_single, (782, 92))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.suffix.lower() == ".png":
        canvas.convert("RGB").save(out_path, "PNG", optimize=True)
    else:
        canvas.convert("RGB").save(out_path, "JPEG", quality=93, subsampling=0, optimize=True)
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser(description="生成拼豆拾趣 16:9 极简手作笔记风封面")
    parser.add_argument("--out", required=True, help="输出封面路径（建议 .png）")
    parser.add_argument("--title", required=True, help=r"大白话痛点主标题，支持 \n 分行（每行 6–10 字）")
    parser.add_argument("--sub", default="", help="简短副标题")
    parser.add_argument("--tag", default="", help="兼容旧参数，作为极轻眉题小字（如 拼豆笔记 · 01）")
    parser.add_argument("--img1", required=True, help="主实景截图路径")
    parser.add_argument("--img2", default="", help="副实景截图路径（可选）")
    parser.add_argument("--pills", default="", help="已弃用（为去营销味保留兼容占位，不再绘制）")
    args = parser.parse_args()

    def resolve(p: str) -> Path:
        path = Path(p)
        return path if path.is_absolute() else (BASE_DIR / path)

    out = resolve(args.out)
    img1 = resolve(args.img1)
    img2 = resolve(args.img2) if args.img2 else None
    saved = generate_cover(out, args.title, args.sub, img1, img2, kicker=args.tag)
    print(f"COVER_OK: {saved}")


if __name__ == "__main__":
    main()
