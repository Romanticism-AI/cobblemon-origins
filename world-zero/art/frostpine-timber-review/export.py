"""Review-only Frostpine Timber pixel study. Does not build a resource pack."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys

from PIL import Image, ImageColor, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from inventory_material_sprites import sprite as previous_sprite


def render():
    data = json.loads((HERE / "pixels.json").read_text())
    rows, palette = data["rows"], data["palette"]
    if data["canvas"] != [16, 16] or len(rows) != 16 or any(len(row) != 16 for row in rows):
        raise ValueError("expected exactly 16 rows of 16 manually placed pixels")
    img = Image.new("RGBA", (16, 16))
    painted = set()
    for y, row in enumerate(rows):
        for x, key in enumerate(row):
            if key == ".":
                continue
            if not (0 < x < 15 and 0 < y < 15):
                raise ValueError("sprite must retain one transparent edge pixel")
            rgb = ImageColor.getrgb(palette[key])
            if len(rgb) != 3:
                raise ValueError("painted groups must use opaque RGB colors")
            img.putpixel((x, y), (*rgb, 255))
            painted.add((x, y))
    seen, todo = set(), [min(painted)]
    while todo:
        point = todo.pop()
        if point in seen:
            continue
        seen.add(point)
        x, y = point
        todo.extend(p for p in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)) if p in painted)
    if seen != painted:
        raise ValueError("isolated pixels are not part of the billet silhouette")
    return img


def export(out):
    new = render()
    old = previous_sprite("frostpine_timber", 16)
    if new.tobytes() == old.tobytes():
        raise ValueError("the candidate unexpectedly matches the previous study")
    out.mkdir()
    new.save(out / "frostpine-timber.png")
    sheet = Image.new("RGB", (435, 194), "#1d292c")
    text = ImageDraw.Draw(sheet)
    text.text((16, 13), "FROSTPINE TIMBER  /  PRIVATE PIXEL STUDY", fill="#e8cb9b")
    text.text((16, 34), "Native 1x on light and dark slots  |  pixel inspection 4x", fill="#bbcfd1")
    for i, (label, icon) in enumerate((("Previous optional study", old), ("Hand-pixelled split billet", new))):
        x = 16 + i * 209
        text.text((x, 62), label, fill="#e1ded3")
        for j, bg in enumerate(("#8b8b8b", "#383842", "#383842")):
            slot = Image.new("RGBA", (18, 18), bg)
            slot.alpha_composite(icon, (1, 1))
            if j == 2:
                slot = slot.resize((72, 72), Image.Resampling.NEAREST)
            sheet.paste(slot.convert("RGB"), (x + (j * 25 if j < 2 else 67), 85))
    text.text((16, 172), "Comparison only. No game resources or installation files included.", fill="#a7bbbf")
    sheet.save(out / "Frostpine-Timber-Review.png")
    print("Candidate RGBA SHA256:", sha256(new.tobytes()).hexdigest())


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    export(cli.parse_args().output)
