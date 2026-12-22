"""Build a private, portable campaign review. Network off unless explicitly enabled."""
import argparse
import hashlib
import json
import math
import shutil
from dataclasses import asdict
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps, ImageStat

from .formats import aspect
from .assets import contained, generated, image_request, inspect_image, supplied
from .compose import FORMATS, font, savia_art
from .providers import AssetError, Metrics, OpenAIImages
from .schema import load_brief
from .brand import check, load_brand, preflight
from PIL import ImageColor

HERE = Path(__file__).parent
DESIGN = json.loads((HERE / "design.json").read_text(encoding="utf8"))
SLOTS = DESIGN["placements"]
STUDIO_LANDSCAPES = {"citrus_cleaner": "citrus", "bamboo_toothbrush": "patio", "hibiscus_wash": "bloom"}


def stamp():
    return datetime.now(timezone.utc).isoformat()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def write(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf8")


def receive(folder, source, prompt, slot):
    data = source.read_bytes()
    info = inspect_image(data)
    if info["format"] != "PNG" or not prompt.strip():
        raise AssetError("Expected PNG and full prompt")
    expected = SLOTS[slot]["w"] / SLOTS[slot]["h"]
    if abs(info["width"] / info["height"] / expected - 1) > .05:
        raise AssetError("Native image differs from requested aspect by over 5%")
    rev = digest((prompt + info["sha256"]).encode())
    record = folder / rev
    if not record.exists():
        record.mkdir(parents=True)
        (record / "master.png").write_bytes(data)
        write(record / "record.json", dict(info, origin="Codex native · operator attested",
              model="gpt-image-2 (documented default, response model unavailable)",
              prompt=prompt, received=stamp(), original=source.name, revision=rev,
              settings={"placement": slot, "transparent_background": False}))
    return rev


def frame(photo, size):
    ratio = photo.width * size[1] / (photo.height * size[0])
    if .81 <= ratio <= 1.23:
        return ImageOps.fit(photo, size, method=Image.Resampling.LANCZOS)
    # Preserve the entire subject when a source would lose more than a fifth.
    if photo.mode == "RGBA":
        return ImageOps.pad(photo, size, color=(0, 0, 0, 0))
    backdrop = ImageOps.fit(photo, size).filter(ImageFilter.GaussianBlur(min(size)*.06))
    subject = ImageOps.contain(photo, size, method=Image.Resampling.LANCZOS)
    backdrop.paste(subject, ((size[0]-subject.width)//2, (size[1]-subject.height)//2))
    return backdrop


def panel(photo, spec, message, label, ink="#063b30", paper="#fff8e6"):
    w, h, layout = spec["w"], spec["h"], spec["layout"]
    if layout == "clean":
        # Balance clearance at the nozzle and the tilted bottle base.
        if spec.get("original") == "frontend/public/immersive/citrus.webp":
            return ImageOps.fit(photo, (w, h), method=Image.Resampling.LANCZOS,
                                centering=(.5, .58)), []
        return frame(photo, (w, h)), []
    if spec.get("wordmark"):
        return savia_art(photo, (w,h), message, label, spec["locale"], spec["product"], layout, spec["wordmark"])
    vertical = layout in ("top", "bottom")
    pw = w if vertical else int(w * (.41 if w/h < 2 else .46))
    ph = int(h * (.23 if h/w > 1.5 else .30)) if vertical else h
    if photo.width == photo.height and layout == "left" and w >= 3*h:
        pw = w-h
    if photo.width == photo.height and vertical and h > w:
        ph = h-w if h/w > 1.5 else int(h*.25)
    x = w-pw if layout == "right" else 0
    y = h-ph if layout == "bottom" else 0
    art = (w, h-ph) if vertical else (w-pw, h)
    canvas = Image.new("RGB", (w, h), paper)
    # Dedicated portraits have safe headroom for the caption crop.
    portrait = h/w > 1.5 and abs(photo.width/photo.height - w/h) < .04
    visual = ImageOps.fit(photo, art, method=Image.Resampling.LANCZOS) if portrait else frame(photo, art)
    canvas.paste(visual,
                 (pw if layout == "left" else 0, ph if layout == "top" else 0))
    draw = ImageDraw.Draw(canvas)
    boxes = []
    for text, center, height, start, serif in [
        (label.upper(), .23 if vertical else .27, .14, pw//24, False),
        (message, .62 if vertical else .56, .48, pw//8, True)
    ]:
        for point in range(start, 13, -1):
            face = font(point, serif)
            lines = [""]
            for word in text.split():
                line = (lines[-1]+" "+word).strip()
                if lines[-1] and draw.textlength(line, font=face) > pw*.84:
                    lines.append(word)
                else:
                    lines[-1] = line
            copy = "\n".join(lines)
            a, b, c, d = draw.multiline_textbbox((0, 0), copy, font=face, align="center")
            if c-a <= pw*.85 and d-b <= ph*height:
                left, top = round(x+(pw-c+a)/2), round(y+center*ph-(d-b)/2)
                draw.multiline_text((left-a, top-b), copy, font=face, align="center", fill=ink)
                boxes.append([left, top, c-a, d-b, point])
                break
        else:
            raise AssetError("Copy overflow. Revise the brief.")
    return canvas, boxes


def contrast(ink="#063b30", paper="#fff8e6"):
    def luminance(rgb):
        def linear(x):
            return x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4
        return sum(k*linear(v/255) for k, v in zip((.2126, .7152, .0722), rgb))
    return round((luminance(ImageColor.getrgb(paper))+.05)/(luminance(ImageColor.getrgb(ink))+.05), 2)


def derivatives(image, folder):
    files = {}
    alpha = "A" in image.getbands()
    for fmt in ["png", "webp", "avif"] + ([] if alpha else ["jpg"]):
        target = folder / ("art."+fmt)
        image.save(target, quality=90, subsampling="4:4:4" if fmt == "avif" else 0,
                   **({"alpha_quality": 100} if fmt == "avif" else {}))
        data = target.read_bytes()
        with Image.open(BytesIO(data)) as decoded:
            decoded.load()
            if decoded.size != image.size or decoded.mode != image.mode:
                raise AssetError("Size or color mode mismatch")
            if alpha and decoded.getchannel("A").tobytes() != image.getchannel("A").tobytes():
                raise AssetError("Alpha mismatch")
            diff = ImageChops.difference(image.convert("RGB"), decoded.convert("RGB"))
            rms = math.sqrt(sum(v*v for v in ImageStat.Stat(diff).rms)/3)
        files[fmt] = dict(bytes=len(data), sha256=digest(data), rgb_rmse=round(rms, 3),
                          saving=round(100*(1-len(data)/files["png"]["bytes"]), 2) if files else 0)
    return files


def build(root, brief, slots, api, plan=False, receive_args=None, variant="", product=None, savia=False):
    campaign = load_brief(brief)
    kit = load_brand() if savia else None
    locales = ["en", "es-MX"] if kit and "es-MX" in campaign.message else ["en"]
    if kit:
        preflight(kit, campaign, locales)
    colors = {key: kit["global"][key] for key in ("ink", "paper")} if kit else {}
    cid = campaign.campaign_id
    metrics = Metrics()
    # Preflight the whole brief before sending any requests.
    existing = {p.id: supplied(root, p) for p in campaign.products}
    if product and product not in existing:
        raise AssetError("Unknown product")
    if len(set(slots)) != len(slots):
        raise AssetError("Duplicate placement")
    if receive_args:
        pid, slot, path, prompt = receive_args
        if pid not in existing or slot not in slots:
            raise AssetError("Select a product and placement from this run")
        folder = contained(root, f"projects/{cid}/native/{pid}/{slot}")
        rev = receive(folder, Path(path), Path(prompt).read_text(encoding="utf8"), slot)
        (folder / "selected.txt").write_text(rev, encoding="ascii")
    jobs = []
    for p in campaign.products:
        if product and product != p.id:
            continue
        for slot in slots:
            spec = SLOTS[slot]
            row = dict(product=p.id, name=p.name, slot=slot, **spec)
            row["aspect_ratio"] = aspect(spec["w"], spec["h"])
            row["api_target"] = row.pop("size")
            folder = contained(root, f"projects/{cid}/native/{p.id}/{slot}")
            request = image_request(campaign, p, api, "low")
            request["size"] = spec["size"]
            request["prompt"] += " " + spec["direction"] + " " + DESIGN["rules"][0][2] + " " + variant
            if kit:
                request["prompt"] += " " + kit["global"]["photography"] + " " + kit["families"][p.id]["setting"]
            if (folder / "selected.txt").exists() and not variant:
                selected = (folder / "selected.txt").read_text(encoding="ascii")
                record = contained(root, f"projects/{cid}/native/{p.id}/{slot}/{selected}")
                meta = json.loads(contained(record, "record.json").read_text(encoding="utf8"))
                if digest((meta["prompt"] + meta["sha256"]).encode()) != selected:
                    raise AssetError("Native record changed")
                row.update(meta)
                row.update(source="native reuse", path=str((record / "master.png").relative_to(root)))
            elif (kit and cid in ("spring_refresh_2027", "studio_refresh") and slot == "google"
                  and p.id in STUDIO_LANDSCAPES and not variant):
                name = f"frontend/public/immersive/{STUDIO_LANDSCAPES[p.id]}.webp"
                path = contained(root, name)
                if not path.is_file():
                    raise AssetError(f"Missing Savia landscape: {name}")
                meta = inspect_image(path.read_bytes())
                if abs(meta["width"] / meta["height"] * spec["h"] / spec["w"] - 1) > .1:
                    raise AssetError(f"Check Savia landscape proportions: {name}")
                row.update(meta, source="existing", origin="Savia landscape", original=name,
                           path=name, provider=None, evidence="UNAVAILABLE")
            elif existing[p.id] and not variant:
                row.update(existing[p.id])
            else:
                row.update(source="missing", request=request)
            jobs.append(row)
            if row["source"] != "missing" and digest(contained(root, Path(row["path"]).as_posix()).read_bytes()) != row["sha256"]:
                raise AssetError("Preflight master mismatch")
    missing = [j for j in jobs if j["source"] == "missing"]
    if plan:
        return missing
    if missing and not (api.synthetic or api.allow_paid):
        raise AssetError("Missing art. Run --plan and receive native PNGs or authorize live generation.")
    run = contained(root, "outputs/arena/"+cid+"/"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%f"))
    run.mkdir(parents=True)
    items = []
    for row in jobs:
        slot = row["slot"]
        if row["source"] == "missing":
            generated(root, api, row["request"], row, metrics)
            row["prompt"] = row["request"]["prompt"]
        data = contained(root, Path(row.pop("path")).as_posix()).read_bytes()
        if digest(data) != row["sha256"]:
            raise AssetError("Master changed since intake")
        source = row
        for locale in locales:
            row = dict(source, locale=locale)
            if kit:
                family = kit["families"][row["product"]]
                row["name"] = family["labels"].get(locale, row["name"])
                row["brandHash"] = kit["sha256"]
                if row["layout"] != "clean":
                    row["wordmark"] = kit["global"]["wordmark"]
                    row["cta"] = "Descubre Savia" if locale == "es-MX" else "Discover Savia"
                row["proposedIssues"] = check(kit, row["name"]+" "+campaign.message[locale], True)
            folder = run / row["product"] / slot / locale if kit else run / row["product"] / slot
            folder.mkdir(parents=True)
            (folder / ("master."+row["format"].lower())).write_bytes(data)
            with Image.open(BytesIO(data)) as raw:
                photo = ImageOps.exif_transpose(raw)
                photo = photo.convert("RGBA" if "A" in photo.getbands() or "transparency" in photo.info else "RGB")
                if photo.mode == "RGBA" and row["layout"] != "clean":
                    base = Image.new("RGB", photo.size, colors.get("paper", "#fff8e6"))
                    base.paste(photo, mask=photo.getchannel("A"))
                    photo = base
                image, boxes = panel(photo, row, campaign.message[locale], row["name"], **colors)
            files = derivatives(image, folder)
            row.update(files=files, boxes=boxes, contrast=contrast(**colors) if boxes else None,
                       review="Check product edges and printed branding before release." if slot=="google" else
                              "Reframed source. Check subject and edges." if abs(row["width"]/row["height"]/(row["w"]/row["h"])-1) > .05 else "",
                       created=stamp(), message=campaign.message[locale])
            if slot == "google":
                write(folder/"copy.json", {"headline":row["message"], "description":row["name"], "logo":None})
            if slot == "linkedin" and files["jpg"]["bytes"] > 5_000_000:
                raise AssetError("LinkedIn JPEG over 5 MB")
            write(folder/"record.json", row)
            items.append(row)
    if kit:
        write(run/"brand.json", kit)
        proof = "Biodegradable care."
        kit["example"] = dict(copy=proof, current=check(kit, proof), proposed=check(kit, proof, True))
    write(run/"manifest.json", dict(brief=campaign.model_dump(), items=items, design=DESIGN, brand=kit,
                                    built=stamp(), api=asdict(metrics)))
    shutil.copyfile(HERE/"arena.html", run/"index.html")
    return run


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("brief", type=Path)
    parser.add_argument("--slots", nargs="+", choices=SLOTS, default=list(FORMATS))
    parser.add_argument("--receive", nargs=4, metavar=("PRODUCT","SLOT","PNG","PROMPT"))
    parser.add_argument("--variant", default="")
    parser.add_argument("--product")
    parser.add_argument("--savia", action="store_true", help="Apply Savia Brand DNA and render available Mexican Spanish copy")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--plan", action="store_true")
    mode.add_argument("--allow-paid", action="store_true")
    args = parser.parse_args()
    if args.receive and (args.variant or args.plan):
        parser.error("Receive separately from planning and variant requests")
    try:
        result = build(Path.cwd(), args.brief, args.slots,
                       OpenAIImages(model="gpt-image-2", allow_paid=args.allow_paid),
                       args.plan, args.receive, variant=args.variant, product=args.product, savia=args.savia)
        print(json.dumps(result, indent=2) if args.plan else result)
    except AssetError as exc:
        parser.error(str(exc))
