"""
python compare.py --directory C:\\Users\\x\\Desktop\\test\\server\\output
"""

import argparse
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HEADER_SIZE = 193
FONT_SIZE = 65

parser = argparse.ArgumentParser()
parser.add_argument("--directory", required=True, type=Path)
args = parser.parse_args()

def compare(encrypted_path, decrypted_path):
    with Image.open(decrypted_path) as im:
        decrypted = im.convert("RGB")

    data = encrypted_path.read_bytes()[HEADER_SIZE:]

    if not data:
        raise ValueError("Empty ciphertext payload")

    # Preserve the original image aspect ratio.
    aspect = decrypted.width / decrypted.height
    width = max(1, int(math.sqrt(len(data) * aspect)))
    height = (len(data) + width - 1) // width

    data += bytes(width * height - len(data))

    encrypted = Image.frombytes("L", (width, height), data)
    encrypted = encrypted.resize(decrypted.size, Image.Resampling.NEAREST).convert("RGB")

    images = [encrypted, decrypted]
    labels = ["Encrypted (Bytes)", "Decrypted"]

    gap = 15
    margin = 12
    label_height = FONT_SIZE + 40
    border = 2

    font = ImageFont.truetype("arial.ttf", FONT_SIZE)

    width = sum(im.width for im in images) + gap + margin * 2
    height = max(im.height for im in images) + label_height + margin * 2

    result = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(result)

    x = margin

    for im, label in zip(images, labels):
        y = margin

        result.paste(im, (x, y))

        draw.rectangle(
            (x, y, x + im.width - 1, y + im.height - 1),
            outline="black", width=border
        )

        draw.text(
            (x + im.width / 2, y + im.height + 15),
            label, fill="black", font=font, anchor="mt"
        )

        x += im.width + gap

    output = decrypted_path.with_name(decrypted_path.stem + "-compare.png")
    result.save(output)

    print(f"Saved: {output}")

if not args.directory.is_dir():
    raise ValueError("Invalid directory")

for encrypted in sorted(args.directory.glob("*.jpg.enc")):
    decrypted = encrypted.with_suffix("")

    if not decrypted.is_file():
        print(f"Skipped: {decrypted.name} not found")
        continue

    compare(encrypted, decrypted)
