"""Resolve masters without writing to supplied assets."""
import hashlib
import json
import stat
import time
from dataclasses import asdict
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image

from .providers import AssetError, Metrics, Provider
from .schema import Campaign


def contained(root: Path, relative: str) -> Path:
    """Reject links (including Windows junctions) and non-local path components."""
    path = root
    for part in relative.split("/"):
        if part in ("", ".", "..") or "\\" in part or ":" in part:
            raise AssetError("Unsafe asset path.")
        path /= part
        try:
            info = path.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(info.st_mode) or path.is_junction():
            raise AssetError("Links and junctions are not permitted.")
    if not path.resolve().is_relative_to(root):
        raise AssetError("Asset escapes the project.")
    return path


def read_file(path):
    try:
        info = path.stat()
    except FileNotFoundError:
        return None
    if not stat.S_ISREG(info.st_mode):
        raise AssetError("Expected a regular image or metadata file.")
    return path.read_bytes()


def inspect_image(data, expected_size=None):
    try:
        with Image.open(BytesIO(data), formats=["PNG", "JPEG", "WEBP"]) as image:
            if expected_size and (image.format != "PNG" or image.size != expected_size):
                raise AssetError("Generated master has incorrect format or dimensions.")
            image.load()
            return {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data),
                    "width": image.width, "height": image.height, "format": image.format}
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError):
        raise AssetError("Invalid master. Supply a readable PNG, JPEG or WebP.") from None


def supplied(root, product):
    candidates = [product.asset] if product.asset else []
    candidates.extend(f"{product.id}/hero.{ext}" for ext in ("png", "jpg", "jpeg", "webp"))
    for name in candidates:
        path = contained(root, "assets/" + name)
        data = read_file(path)
        if data is not None:
            return {"source": "existing", "path": path.relative_to(root).as_posix(),
                    "provider": None, "origin": "supplied", "evidence": "UNAVAILABLE",
                    **inspect_image(data)}
    return None


def image_request(campaign, product, provider, quality):
    prompt = (f"Product photograph of {product.name}: {product.description}. "
              f"Direction: {product.visual_style or 'studio lighting'}. "
              f"Market: {campaign.market.region}, {campaign.market.locale}. "
              f"Audience: {campaign.audience}. Center the entire product. No lettering.")
    return {"prompt": prompt, "model": provider.model, "quality": quality,
            "size": "1024x1024", "output_format": "png", "n": 1}


def generated(root, provider, request, row, metrics):
    identity = [provider.name, provider.synthetic, request]
    key = hashlib.sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()
    folder = f".cache/{key}"
    master = contained(root, folder + "/master.png")
    metadata = contained(root, folder + "/metadata.json")
    row.update(provider=provider.name, model=provider.model, cache_key=key,
               settings={k: v for k, v in request.items() if k != "prompt"},
               prompt_sha256=hashlib.sha256(request["prompt"].encode()).hexdigest())
    data = read_file(master)
    if master.parent.exists():
        stored = read_file(metadata)
        if data is None or stored is None:
            raise AssetError("Incomplete cache entry. Inspect it before regenerating.")
        info = inspect_image(data, tuple(map(int, request["size"].split("x"))))
        if json.loads(stored) != {"key": key, **info}:
            raise AssetError("Cache integrity check failed. Inspect the cached master.")
        row.update(source="cache", cache="hit")
    else:
        row["cache"] = "miss"
        master.parent.parent.mkdir(exist_ok=True)
        with TemporaryDirectory(dir=master.parent.parent) as temp:
            data = provider.generate(request, metrics)
            try:
                info = inspect_image(data, tuple(map(int, request["size"].split("x"))))
            except AssetError:
                metrics.failed_attempts += 1
                raise
            staging = Path(temp)
            (staging / master.name).write_bytes(data)
            (staging / metadata.name).write_text(json.dumps({"key": key, **info}), encoding="utf-8")
            # Windows can briefly lock a newly written directory. Retry only
            # the atomic publish, never the provider or an occupied target.
            for delay in (0.025, 0.075, 0.15, None):
                try:
                    staging.rename(master.parent)
                    break
                except PermissionError as exc:
                    if delay is None or getattr(exc, "winerror", None) not in (5, 32):
                        raise
                    time.sleep(delay)
                    contained(root, folder)
                    if master.parent.exists():
                        raise
        row["source"] = "generated"
    row.update(info, path=master.relative_to(root).as_posix(),
               origin=provider.name if provider.synthetic else "generated",
               evidence="SYNTHETIC" if provider.synthetic else "MEASURED")


def resolve(campaign: Campaign, provider: Provider, root: Path, quality="low"):
    root = root.resolve(strict=True)
    started = time.perf_counter()
    rows = []
    metrics = Metrics()
    # Check every supplied input before making any generation request.
    try:
        for product in campaign.products:
            row = {"product": product.id, "cache": "unused"}
            rows.append(row)
            row.update(supplied(root, product) or {})
        for product, row in zip(campaign.products, rows):
            if "source" not in row:
                generated(root, provider, image_request(campaign, product, provider, quality),
                          row, metrics)
    except AssetError as error:
        row["error"] = str(error)
    except (OSError, ValueError, RuntimeError):
        row["error"] = "Cannot access asset or cache. Check paths, permissions and metadata."

    return {"campaign": campaign.campaign_id, "assets": rows,
            "metrics": {"evidence": "MEASURED", **asdict(metrics),
                        "reused": sum(r.get("source") == "existing" for r in rows),
                        "generated": sum(r.get("source") == "generated" for r in rows),
                        "cache_hits": sum(r["cache"] == "hit" for r in rows),
                        "cache_misses": sum(r["cache"] == "miss" for r in rows),
                        "failures": sum("error" in r for r in rows),
                        "duration_ms": round((time.perf_counter() - started) * 1000, 3)},
            "cost": {"evidence": "UNAVAILABLE"}}
