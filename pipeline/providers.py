"""One image per request. Billing consent is independent of credentials."""
import base64
import hashlib
import os
import time
from dataclasses import dataclass
from io import BytesIO
from typing import Protocol

import httpx
from PIL import Image


class AssetError(Exception):
    """Only user-safe diagnostics may cross this boundary."""


@dataclass
class Metrics:
    attempts: int = 0
    retries: int = 0
    failed_attempts: int = 0


class Provider(Protocol):
    name: str
    model: str
    synthetic: bool

    def generate(self, request: dict, metrics: Metrics) -> bytes: ...


class Mock:
    name = "mock"
    model = "solid-v1"
    synthetic = True

    def generate(self, request, metrics):
        metrics.attempts += 1
        color = hashlib.sha256(request["prompt"].encode()).digest()[:3]
        size = tuple(map(int, request["size"].split("x")))
        buffer = BytesIO()
        Image.new("RGB", size, tuple(color)).save(buffer, "PNG")
        return buffer.getvalue()


class OpenAIImages:
    name = "openai"
    synthetic = False

    def __init__(self, *, model="gpt-image-1.5", allow_paid=False, transport=None):
        self.model = model
        self.allow_paid = allow_paid
        self.transport = transport
        # Injected transports are for offline contract tests only.
        self.synthetic = transport is not None

    def generate(self, request, metrics):
        if not self.allow_paid:
            raise AssetError("Paid generation disabled. Explicit approval required.")
        key = os.getenv("OPENAI_API_KEY", "").strip()
        if not key:
            raise AssetError("Set OPENAI_API_KEY in the local environment.")
        headers = {"Authorization": f"Bearer {key}"}
        with httpx.Client(transport=self.transport, timeout=120, trust_env=False) as client:
            for attempt in range(2):
                metrics.attempts += 1
                try:
                    response = client.post("https://api.openai.com/v1/images/generations",
                                           headers=headers, json=request)
                except (httpx.HTTPError, ValueError, UnicodeError):
                    metrics.failed_attempts += 1
                    raise AssetError("OpenAI transport failed. Check request status before retrying.") from None
                if response.status_code == 200:
                    try:
                        encoded = response.json()["data"][0]["b64_json"]
                        return base64.b64decode(encoded, validate=True)
                    except (ValueError, TypeError, IndexError, KeyError):
                        metrics.failed_attempts += 1
                        raise AssetError("Invalid OpenAI image response.") from None
                metrics.failed_attempts += 1
                # Never replay an ambiguous timeout or server error on a billable POST.
                if response.status_code == 429 and attempt == 0:
                    metrics.retries += 1
                    time.sleep(1)
                    continue
                raise AssetError(f"OpenAI image request failed (HTTP {response.status_code}).")
