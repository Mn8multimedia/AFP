"""Render a self-contained snapshot of a resolved campaign."""
from html import escape
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

from .assets import AssetError, contained
from .formats import aspect

FORMATS = {"1x1": (1080, 1080), "9x16": (1080, 1920), "16x9": (1920, 1080)}


def font(size, serif=False):
    for name in (("georgia.ttf", "DejaVuSerif.ttf") if serif else ("arial.ttf", "DejaVuSans.ttf")):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default(size=size)


def headline_lines(message):
    # Keep the approved phrases together even when a larger word would fit.
    return {
        "Fresh starts, every day.": "Fresh starts,\nevery day.",
        "Un nuevo comienzo cada día.": "Un nuevo comienzo\ncada día.",
    }.get(message, message)


def savia_art(photo, size, message, label, locale, product, layout=None, wordmark="savia"):
    w, h = size
    vertical = w <= h
    layout = layout or ("bottom" if vertical else "left")
    paper, ink = "#fff8e6", "#063b30"
    canvas = Image.new("RGB", size, paper)
    if vertical:
        ph = round(h * (.39 if h/w > 1.5 else .345))
        pw = w
        art = w, h-ph
    else:
        pw = max(int(w*.44), w-h)
        ph = h
        art = w-pw, h
    x, y = (w-pw if layout=="right" else 0), (h-ph if layout=="bottom" else 0)
    # Preserve the pump and both toothbrush heads on tight crops.
    if abs(photo.width/photo.height/(art[0]/art[1])-1) < .09:
        subject = ImageOps.fit(photo, art, method=Image.Resampling.LANCZOS)
    else:
        subject = ImageOps.contain(photo, art, method=Image.Resampling.LANCZOS)
    ox, oy = (pw if layout=="left" else 0), (ph if layout=="top" else 0)
    canvas.paste(subject,(ox+(art[0]-subject.width)//2,oy+(art[1]-subject.height)//2))
    draw = ImageDraw.Draw(canvas)
    boxes = []
    compact = pw/ph > 2
    center = x+pw//2
    def place(text, cx, cy, width, height, serif=False, button=False):
        for pt in range(int(height*1.3), 11, -2):
            face = font(pt, serif)
            copy = text
            if text == message and "\n" not in text:
                words = text.split()
                if len(words)>3:
                    split = min(range(2,len(words)-1),key=lambda i:abs(len(" ".join(words[:i]))-len(" ".join(words[i:]))))
                    copy = " ".join(words[:split])+"\n"+" ".join(words[split:])
            a,b,c,d = draw.multiline_textbbox((0,0),copy,font=face,align="center")
            if c-a<=width and d-b<=height:
                left,top=round(cx-(c-a)/2),round(y+cy*ph-(d-b)/2)
                if button:
                    pad = int(height*.6)
                    draw.rounded_rectangle((left-pad,top-pad,left+c-a+pad,top+d-b+pad),radius=2*pad,fill=ink)
                draw.multiline_text((left-a,top-b),copy,font=face,fill=paper if button else ink,align="center")
                boxes.append([left,top,c-a,d-b,pt])
                return
        raise AssetError("Copy overflow. Shorten the headline or label.")
    if compact:
        place(wordmark, x+pw*.21,.27,pw*.31,ph*.18,True)
        place(label.upper(),x+pw*.21,.50,pw*.37,ph*.095)
        place(headline_lines(message),x+pw*.69,.5,pw*.57,ph*.72,True)
        place("Descubre Savia" if locale=="es-MX" else "Discover Savia",x+pw*.21,.77,pw*.30,ph*.094,button=True)
    else:
        place(wordmark,center,.135,pw*.42,ph*.104,True)
        place(label.upper(),center,.287,pw*.91,ph*.065)
        place(headline_lines(message),center,.541,pw*.91,ph*.345,True)
        place("Descubre Savia" if locale=="es-MX" else "Discover Savia",center,.855,pw*.66,ph*.065,button=True)
    return canvas, boxes



def render(photo, size, message, label):
    w, h = size
    side = w > h
    paper, ink = "#f9f5e9", "#153b31"
    canvas = Image.new("RGB", size, paper)
    square = 760 if w == h else 1080
    canvas.paste(ImageOps.fit(photo, (square, square)), (w-square, 0) if side else ((w-square)//2, 0))
    draw = ImageDraw.Draw(canvas)
    left, top = (0, 0) if side else (0, square)
    width, height = (w-square, h) if side else (w, h-square)
    center = (left+width//2, top+height//2)
    for text, y, start, limit, serif in [
        (label.upper(), center[1]-int(height*.31), 28, 54, False),
        (message, center[1]+int(height*.05), 82 if w == h else 108, height*.55, True)
    ]:
        for point in range(start, 15, -2):
            face = font(point, serif)
            lines = [""]
            for word in text.split():
                candidate = (lines[-1] + " " + word).strip()
                if lines[-1] and draw.textlength(candidate, font=face) > width*.87:
                    lines.append(word)
                else:
                    lines[-1] = candidate
            if len(lines) > 1 and len(lines[-1].split()) == 1:
                words = lines[-2].split()
                if len(words) > 2:
                    lines[-1] = words.pop() + " " + lines[-1]
                    lines[-2] = " ".join(words)
            copy = "\n".join(lines)
            box = draw.multiline_textbbox((0, 0), copy, font=face, align="center")
            if box[2]-box[0] <= width*.9 and box[3]-box[1] <= limit:
                draw.multiline_text((center[0], y), copy, fill=ink, font=face,
                                    anchor="mm", align="center")
                break
        else:
            raise AssetError("Copy does not fit. Shorten the product name or message.")
    return canvas


def export(campaign, report, root: Path, hub=False):
    prefix = "frontend/public/run" if hub else f"outputs/{campaign.campaign_id}"

    def save(relative, data):
        target = contained(root, f"{prefix}/{relative}")
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists() and target.stat().st_nlink > 1:
            raise AssetError("Refusing to replace a hard-linked file.")
        if isinstance(data, bytes):
            target.write_bytes(data)
        else:
            data.save(target)
        return target.stat().st_size

    for product, row in zip(campaign.products, report["assets"], strict=True):
        path = contained(root, row["path"])
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != row["sha256"]:
            raise AssetError("Master changed during resolution.")
        pid = product.id
        row["original"] = f"{pid}/original.{row['format'].lower()}"
        save(row["original"], raw)
        with Image.open(path) as original:
            photo = ImageOps.exif_transpose(original).convert("RGB")
        row["webp"] = f"{pid}/delivery.webp"
        row["webp_bytes"] = save(row["webp"], photo)
        row["webp_hash"] = hashlib.sha256((root / prefix / row["webp"]).read_bytes()).hexdigest()
        row["outputs"] = []
        for ratio, size in FORMATS.items():
            for locale, message in campaign.message.items():
                file = f"{pid}/{ratio}/{locale}.png"
                label = product.labels.get(locale, product.name)
                if campaign.savia:
                    image, _ = savia_art(photo, size, message, label, locale, pid)
                else:
                    image = render(photo, size, message, label)
                count = save(file, image)
                row["outputs"].append(dict(file=file, label=label, ratio=ratio, aspect_ratio=aspect(*size), size=size, locale=locale, bytes=count,
                                           sha256=hashlib.sha256((root / prefix / file).read_bytes()).hexdigest()))

    report.update(brief=campaign.model_dump(), created=datetime.now(timezone.utc).isoformat(),
                  credential_present=bool(os.getenv("OPENAI_API_KEY", "").strip()))
    save("manifest.json", json.dumps(report, indent=2, ensure_ascii=False).encode())
    save("index.html", gallery(report, hub=hub).encode("utf-8"))
    return prefix


def gallery(report, *, hub=False):
    """Portable review page with relative paths. No browser service required."""
    parts = ['<!doctype html><html lang="en"><meta charset="utf-8">',
             '<meta name="viewport" content="width=device-width,initial-scale=1">',
             '<meta name="robots" content="noindex,nofollow"><title>Campaign exports</title><style>body{font:16px system-ui;background:#faf6ea;'
             'color:#12392f;margin:4vw}section{display:grid;gap:24px;'
             'grid-template-columns:repeat(auto-fit,minmax(min(290px,100%),1fr))}'
             'a{color:inherit}img{display:block;width:100%;height:36vh;object-fit:contain;'
             'margin:12px 0;background:#efeadd}strong{font-size:1.35em}</style>',
             '<h1>' + escape(report["brief"]["campaign_id"]) + '</h1>',
             ('<a href="../">Back to Studio</a> · ' if hub else '') +
             '<a href="manifest.json">Run manifest</a>']
    for product, asset in zip(report["brief"]["products"], report["assets"], strict=True):
        parts.append('<h2>' + escape(product["name"]) + '</h2><section>')
        for row in asset["outputs"]:
            w, h = row["size"]
            name = f'{product["id"]}-{row["ratio"]}-{w}x{h}-{row["locale"]}.png'
            parts.append(f'<article><strong>{row["aspect_ratio"]}</strong> · {w} × {h} px · '
                         f'{escape(row["locale"])}<a download="{escape(name)}" href="{escape(row["file"])}">'
                         f'<img alt="{escape(product["name"])} {row["aspect_ratio"]}" '
                         f'src="{escape(row["file"])}">Download PNG</a></article>')
        parts.append('</section>')
    return ''.join(parts) + '</html>'
