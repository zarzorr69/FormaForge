"""Serial, bounded HTTP with persistent conditional cache and robots gating."""

import asyncio
import hashlib
import json
import re
import time
from urllib.parse import urlsplit
from pathlib import Path
import httpx
from app.config import settings

USER_AGENT = "FormaForge/0.1.0 (+https://github.com/zarzorr69/FormaForge)"


class SourceUnavailable(Exception):
    pass


class PolicyBlocked(SourceUnavailable):
    pass


def robots_allowed(content: str, url: str) -> bool:
    # RFC-style wildcard/path matching, longest matching rule, Allow wins ties.
    groups = []
    agents = []
    rules = []
    has_rules = False
    for raw in content.splitlines():
        line = raw.split("#", 1)[0].strip()
        if ":" not in line:
            continue
        key, value = [v.strip() for v in line.split(":", 1)]
        key = key.lower()
        if key == "user-agent":
            if has_rules:
                groups.append((agents, rules))
                agents = []
                rules = []
                has_rules = False
            agents.append(value.lower())
        elif key in ("allow", "disallow") and agents:
            has_rules = True
            if value:
                rules.append((key, value))
    groups.append((agents, rules))
    specific = [
        r for a, r in groups if any(x != "*" and x in USER_AGENT.lower() for x in a)
    ]
    selected = specific or [r for a, r in groups if "*" in a]
    parts = urlsplit(url)
    target = parts.path + ("?" + parts.query if parts.query else "")
    matches = []
    for group in selected:
        for action, pattern in group:
            expr = re.escape(pattern).replace(r"\*", ".*")
            if pattern.endswith("$"):
                expr = expr[:-2] + "$"
            if re.match(expr, target):
                matches.append((len(pattern.replace("*", "")), action == "allow"))
    return max(matches, default=(0, True))[1]


class Fetcher:
    def __init__(self, directory: Path | None = None, transport=None):
        self.directory = directory or settings.data_dir / "http"
        self.directory.mkdir(parents=True, exist_ok=True)
        self.client = httpx.AsyncClient(
            timeout=settings.request_timeout,
            follow_redirects=False,
            headers={"User-Agent": USER_AGENT},
            transport=transport,
        )
        self.lock = asyncio.Lock()
        self.last = 0.0
        self.policies = {}

    async def close(self):
        await self.client.aclose()

    async def allowed(self, url):
        parsed = urlsplit(url)
        origin = f"{parsed.scheme}://{parsed.netloc}"
        if origin not in self.policies:
            try:
                body, _ = await self.get(origin + "/robots.txt", policy=False)
                self.policies[origin] = body.decode()
            except SourceUnavailable:
                raise PolicyBlocked("Robots policy unavailable; retained local data.")
        if not robots_allowed(self.policies[origin], url):
            raise PolicyBlocked(
                "Source robots policy disallows this endpoint; retained local data."
            )

    async def get(self, url, policy=True, redirects=0):
        if urlsplit(url).scheme != "https":
            raise SourceUnavailable("HTTPS is required.")
        if redirects > 5:
            raise SourceUnavailable("Too many redirects.")
        if policy:
            await self.allowed(url)
        key = hashlib.sha256(url.encode()).hexdigest()
        meta_path = self.directory / (key + ".json")
        body_path = self.directory / (key + ".body")
        meta = {}
        try:
            if (
                meta_path.exists()
                and body_path.exists()
                and body_path.stat().st_size <= settings.max_download_bytes
            ):
                candidate = json.loads(meta_path.read_text())
                if (
                    isinstance(candidate, dict)
                    and candidate.get("revision")
                    == hashlib.sha256(body_path.read_bytes()).hexdigest()
                ):
                    meta = candidate
        except (OSError, ValueError):
            # A corrupted/interrupted cache entry is refetched, never trusted.
            pass
        headers = {}
        if meta.get("etag"):
            headers["If-None-Match"] = meta["etag"]
        if meta.get("modified"):
            headers["If-Modified-Since"] = meta["modified"]
        for attempt in range(3):
            async with self.lock:
                await asyncio.sleep(
                    max(0, settings.request_delay - (time.monotonic() - self.last))
                )
                try:
                    async with self.client.stream(
                        "GET", url, headers=headers
                    ) as response:
                        self.last = time.monotonic()
                        if response.status_code in (301, 302, 303, 307, 308):
                            target = str(
                                response.url.join(response.headers["location"])
                            )
                            break
                        if response.status_code == 304 and meta:
                            return body_path.read_bytes(), meta
                        if response.status_code == 404 and url.endswith("/robots.txt"):
                            return b"", {}
                        if response.status_code in (429, 500, 502, 503, 504):
                            retry = response.headers.get("retry-after", "")
                            delay = min(
                                60,
                                max(2**attempt, int(retry) if retry.isdigit() else 0),
                            )
                        else:
                            response.raise_for_status()
                            if url.endswith(
                                "/robots.txt"
                            ) and "text/html" in response.headers.get(
                                "content-type", ""
                            ):
                                raise PolicyBlocked(
                                    "Robots returned HTML instead of a policy; retained local data."
                                )
                            chunks = bytearray()
                            async for chunk in response.aiter_bytes():
                                chunks.extend(chunk)
                                if len(chunks) > settings.max_download_bytes:
                                    raise SourceUnavailable(
                                        "Download exceeds configured size limit."
                                    )
                            body = bytes(chunks)
                            meta = {
                                "url": url,
                                "etag": response.headers.get("etag"),
                                "modified": response.headers.get("last-modified"),
                                "revision": hashlib.sha256(body).hexdigest(),
                            }
                            temp = body_path.with_suffix(".tmp")
                            temp.write_bytes(body)
                            temp.replace(body_path)
                            temp = meta_path.with_suffix(".tmp")
                            temp.write_text(json.dumps(meta))
                            temp.replace(meta_path)
                            return body, meta
                except httpx.TransportError:
                    delay = 2**attempt
                except httpx.HTTPStatusError as exc:
                    raise SourceUnavailable(
                        f"Source returned HTTP {exc.response.status_code}; retained local data."
                    ) from None
            await asyncio.sleep(delay)
        else:
            raise SourceUnavailable(
                "Source unavailable after bounded retries; retained local data."
            )
        return await self.get(target, policy=policy, redirects=redirects + 1)
