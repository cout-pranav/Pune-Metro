"""Robots-aware HTTP fetcher and HTML-to-text cleaner for the data agent."""

from __future__ import annotations

import logging
import re
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser

import httpx
from bs4 import BeautifulSoup

from agent.config import USER_AGENT

logger = logging.getLogger(__name__)

REQUEST_TIMEOUT_SECONDS = 15.0
MAX_TEXT_CHARS = 20_000
_DROP_TAGS = ("script", "style", "nav", "footer")


def is_allowed_by_robots(url: str, user_agent: str = USER_AGENT) -> bool:
    """Return True if robots.txt allows fetching `url`, or if robots.txt is unreachable."""
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return False

    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
    rp = RobotFileParser()
    try:
        resp = httpx.get(
            robots_url,
            headers={"User-Agent": user_agent},
            timeout=5.0,
            follow_redirects=True,
        )
        if resp.status_code >= 400:
            return True
        rp.parse(resp.text.splitlines())
    except Exception as exc:
        logger.warning("Could not fetch robots.txt at %s (%s); proceeding cautiously.", robots_url, exc)
        return True

    return rp.can_fetch(user_agent, url)


def html_to_text(html: str, base_url: str | None = None, max_chars: int = MAX_TEXT_CHARS) -> str:
    """Clean HTML into plain text while preserving links as `text (url)`."""
    soup = BeautifulSoup(html, "html.parser")

    for tag_name in _DROP_TAGS:
        for tag in soup.find_all(tag_name):
            tag.decompose()

    for anchor in soup.find_all("a", href=True):
        href = (anchor.get("href") or "").strip()
        if not href or href.startswith(("#", "javascript:", "mailto:", "tel:")):
            continue
        full_url = urljoin(base_url, href) if base_url else href
        if not (full_url.startswith("http://") or full_url.startswith("https://")):
            continue
        label = anchor.get_text(" ", strip=True)
        replacement = f"{label} ({full_url})" if label else f"({full_url})"
        anchor.replace_with(replacement)

    raw_text = soup.get_text(separator="\n")
    collapsed = re.sub(r"[ \t]+", " ", raw_text)
    collapsed = re.sub(r"\n\s*\n+", "\n", collapsed).strip()
    if len(collapsed) > max_chars:
        collapsed = collapsed[:max_chars]
    return collapsed


def fetch_page(url: str, *, respect_robots: bool = True) -> str | None:
    """Fetch a public web page and return cleaned text, or None if disallowed/failed."""
    if respect_robots and not is_allowed_by_robots(url):
        logger.warning("Blocked by robots.txt: %s", url)
        return None

    try:
        response = httpx.get(
            url,
            headers={"User-Agent": USER_AGENT},
            timeout=REQUEST_TIMEOUT_SECONDS,
            follow_redirects=True,
        )
        response.raise_for_status()
    except Exception as exc:
        logger.warning("Failed to fetch %s: %s", url, exc)
        return None

    return html_to_text(response.text, base_url=str(response.url))
