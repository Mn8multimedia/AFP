"""Create a deterministic SYNTHETIC geometry fixture for the mixed-input tutorial."""
from pathlib import Path
from PIL import Image, ImageDraw
from .assets import contained


def main():
    target = contained(Path.cwd(), "assets/field_book/sample.png")
    target.parent.mkdir(exist_ok=True, parents=True)
    if target.exists():
        print("Keeping existing field book source.")
        return
    image = Image.new("RGB", (1024, 1024), "#d8d3ff")
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((252, 146, 815, 927), 36, "#ada3e2")
    draw.rounded_rectangle((222, 116, 786, 900), 36, "#261360")
    draw.line((254, 120, 254, 895), "#544293", 6)
    draw.ellipse((315, 237, 693, 615), "#f56836")
    for i in range(8):
        draw.ellipse((306, 254+i*15, 704, 425+i*15), outline="#f8eedb", width=3)
    draw.rectangle((222, 686, 785, 755), "#f56836")
    with target.open("xb") as stream:
        image.save(stream, "PNG")
    print("Created a SYNTHETIC test illustration. No API used.")


if __name__ == "__main__":
    main()
