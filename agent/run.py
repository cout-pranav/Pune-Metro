"""CLI entrypoint for the Sahabhag AI offline data agent.

Usage:
    python -m agent.run [--sources data/sources.json] [--out data/listings.json] [--merge-manual]
"""

from __future__ import annotations

import argparse
import asyncio
import json
import logging
import os
import tempfile
from collections import Counter
from pathlib import Path

from agent.config import DATA_DIR
from agent.extractor import build_extractor_agent, extract
from agent.fetch import fetch_page
from agent.normalize import dedupe, finalize_with_reason
from agent.schemas import Listing, ListingDraft

logger = logging.getLogger(__name__)

CONCURRENCY = 3


def _atomic_write_json(path: Path, payload: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
        os.replace(tmp_name, path)
    except Exception:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise


async def _process_source(
    source: dict,
    semaphore: asyncio.Semaphore,
    agent,
) -> tuple[list[Listing], list[tuple[str, str]]]:
    url = source.get("url", "").strip()
    if not url:
        return [], [("(empty)", "missing_url")]

    async with semaphore:
        text = await asyncio.to_thread(fetch_page, url)
        if not text:
            return [], [(url, "fetch_failed_or_disallowed")]

        result = await extract(url, text, agent=agent)

    kept: list[Listing] = []
    dropped: list[tuple[str, str]] = []
    for draft in result.listings:
        listing, reason = finalize_with_reason(draft, url)
        if listing is not None:
            kept.append(listing)
        else:
            dropped.append((draft.title or url, reason or "dropped"))
    return kept, dropped


def _load_manual_listings(manual_path: Path) -> tuple[list[Listing], list[tuple[str, str]]]:
    if not manual_path.exists():
        logger.info("No manual listings file at %s; skipping.", manual_path)
        return [], []

    raw_items = json.loads(manual_path.read_text(encoding="utf-8"))
    kept: list[Listing] = []
    dropped: list[tuple[str, str]] = []
    for item in raw_items:
        source_url = item.get("source_url") or item.get("registration_url") or ""
        try:
            draft = ListingDraft(**item)
        except Exception as exc:
            dropped.append((str(item.get("title", "manual")), f"schema_error: {exc}"))
            continue
        listing, reason = finalize_with_reason(draft, source_url)
        if listing is not None:
            kept.append(listing)
        else:
            dropped.append((draft.title, reason or "dropped"))
    return kept, dropped


def _print_summary(listings: list[Listing], dropped: list[tuple[str, str]], out_path: Path) -> None:
    cat_counts = Counter(item.category for item in listings)
    area_counts = Counter(item.area for item in listings)

    print("\n=== Sahabhag AI Data Agent Summary ===")
    print(f"Output file   : {out_path}")
    print(f"Total listings: {len(listings)}")
    print("\nBy category:")
    for cat, count in sorted(cat_counts.items()):
        print(f"  - {cat:20s}: {count}")

    print("\nBy area:")
    for area, count in sorted(area_counts.items()):
        print(f"  - {area:20s}: {count}")

    if dropped:
        print(f"\nDropped ({len(dropped)}):")
        for label, reason in dropped:
            print(f"  - {label}: {reason}")
    print()


async def run_pipeline(
    sources_path: Path,
    out_path: Path,
    *,
    merge_manual: bool = False,
    manual_path: Path | None = None,
) -> list[Listing]:
    sources: list[dict] = []
    if sources_path.exists():
        sources = json.loads(sources_path.read_text(encoding="utf-8"))

    all_kept: list[Listing] = []
    all_dropped: list[tuple[str, str]] = []

    if sources:
        semaphore = asyncio.Semaphore(CONCURRENCY)
        agent = build_extractor_agent()
        results = await asyncio.gather(
            *(_process_source(src, semaphore, agent) for src in sources)
        )
        for kept, dropped in results:
            all_kept.extend(kept)
            all_dropped.extend(dropped)

    if merge_manual:
        m_path = manual_path or (DATA_DIR / "manual_listings.json")
        m_kept, m_dropped = _load_manual_listings(m_path)
        all_kept.extend(m_kept)
        all_dropped.extend(m_dropped)

    final_listings = dedupe(all_kept)
    payload = [item.model_dump(mode="json") for item in final_listings]
    _atomic_write_json(out_path, payload)
    _print_summary(final_listings, all_dropped, out_path)
    return final_listings


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    parser = argparse.ArgumentParser(description="Run the Sahabhag AI offline data agent.")
    parser.add_argument(
        "--sources",
        type=Path,
        default=DATA_DIR / "sources.json",
        help="Path to sources.json",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=DATA_DIR / "listings.json",
        help="Output path for listings.json",
    )
    parser.add_argument(
        "--merge-manual",
        action="store_true",
        help="Merge and validate data/manual_listings.json",
    )
    args = parser.parse_args(argv)
    asyncio.run(run_pipeline(args.sources, args.out, merge_manual=args.merge_manual))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
