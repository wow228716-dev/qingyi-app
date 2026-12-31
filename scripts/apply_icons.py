import os
from PIL import Image, ImageDraw

SRC = "assets/icon.png"
RES_DIR = "android/app/src/main/res"

if not os.path.exists(SRC):
    print("No assets/icon.png found, skipping icon generation.")
    raise SystemExit(0)

im = Image.open(SRC).convert("RGBA")
bg_color = im.getpixel((8, 8))  # sample deep celadon background
bg_hex = "#{:02X}{:02X}{:02X}".format(bg_color[0], bg_color[1], bg_color[2])

# Standard launcher sizes & adaptive foreground sizes
SIZES = {
    "mipmap-mdpi": (48, 108),
    "mipmap-hdpi": (72, 162),
    "mipmap-xhdpi": (96, 216),
    "mipmap-xxhdpi": (144, 324),
    "mipmap-xxxhdpi": (192, 432),
}

def make_round(img):
    size = img.size
    mask = Image.new("L", size, 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse((0, 0, size[0], size[1]), fill=255)
    out = Image.new("RGBA", size, (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)
    return out

def make_adaptive_foreground(src_img, fg_size):
    # Scale icon to ~70% inside adaptive canvas so outer gold ring stays inside safe zone
    canvas = Image.new("RGBA", (fg_size, fg_size), bg_color)
    inner = int(fg_size * 0.72)
    resized = src_img.resize((inner, inner), Image.LANCZOS)
    offset = (fg_size - inner) // 2
    canvas.paste(resized, (offset, offset), resized)
    return canvas

for folder, (std_sz, fg_sz) in SIZES.items():
    out_dir = os.path.join(RES_DIR, folder)
    os.makedirs(out_dir, exist_ok=True)
    std_img = im.resize((std_sz, std_sz), Image.LANCZOS)
    std_img.save(os.path.join(out_dir, "ic_launcher.png"), "PNG")
    make_round(std_img).save(os.path.join(out_dir, "ic_launcher_round.png"), "PNG")
    make_adaptive_foreground(im, fg_sz).save(os.path.join(out_dir, "ic_launcher_foreground.png"), "PNG")

# Update adaptive icon background color
values_dir = os.path.join(RES_DIR, "values")
os.makedirs(values_dir, exist_ok=True)
bg_xml = f"""<?xml version="1.0" encoding="utf-8"?>
<resources>
    <color name="ic_launcher_background">{bg_hex}</color>
</resources>
"""
with open(os.path.join(values_dir, "ic_launcher_background.xml"), "w", encoding="utf-8") as f:
    f.write(bg_xml)

print(f"Applied QingYi custom icons successfully! Background: {bg_hex}")
