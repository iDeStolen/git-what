#!/usr/bin/env python3
"""
Git What? -- data scraper
Pulls the top FREE / open-source GitHub repositories per category from the
GitHub Search API and writes a clean repos.json database.

Design notes (low-resource, no auth needed for small pulls):
- Uses the public Search API (unauthenticated: 10 req/min search cap).
- For each category we query topic:X sort:stars and keep the top N.
- Tier is inferred from the repo license:
    - any OSI / permissive / copyleft license        -> "Free / Open-Source"
    - no license or a proprietary/commercial license  -> flagged accordingly.
- Output is data/repos.json, consumed by index.html.

Run:  python scripts/fetch_repos.py
"""
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

API = "https://api.github.com/search/repositories"
PER_CATEGORY = 100          # cap for the 9 main browse-tabs (kept scannable)
PER_PAGE = 100
LEARNING_CODING_CAP = 1000  # the mission tab: deep well of free coding resources
LEARNING_CODING = "Learning Coding"
UA = "git-what-scraper (+https://github.com/iDeStolen/git-what)"

# category -> list of GitHub topics to search (we take the union of top results)
CATEGORIES = {
    "Games": ["game-engine", "game", "roguelike", "emulator"],
    "Coding / Dev Tools": ["developer-tools", "cli", "framework", "ide"],
    "Apps": ["desktop-app", "mobile-app", "productivity", "cross-platform"],
    "AI / ML": ["machine-learning", "deep-learning", "llm", "ai"],
    "Research & Reference": ["research", "dataset", "paper", "documentation"],
    "Creative": ["design-tools", "audio", "image-processing", "writing"],
    "Privacy / Security": ["security", "privacy", "encryption", "pentest"],
    "Learning / Books": ["books", "tutorial", "education", "course"],
    "Automation / Scripts": ["automation", "scripts", "workflow", "bot"],
    "Learning Coding": ["learn-to-code", "coding-tutorial", "programming-exercises", "algorithms"],
}

# Licenses that are clearly open / free to use & modify.
FREE_LICENSES = {
    "mit", "apache-2.0", "gpl-2.0", "gpl-3.0", "lgpl-2.1", "lgpl-3.0",
    "bsd-2-clause", "bsd-3-clause", "mpl-2.0", "unlicense", "isc",
    "cc0-1.0", "cc-by-4.0", "cc-by-sa-4.0", "agpl-3.0", "epl-2.0",
    "wtfpl", "zlib", "artistic-2.0", "ms-pl",
}

# Keywords that hint a repo is commercial / paid even with a license.
COMMERCIAL_HINTS = ("proprietary", "commercial", "paid", "license required")

# Signals that a paid repo still offers a free tier / demo, so a newcomer
# isn't blocked. We KEEP these in Learning Coding (tagged clearly).
FREE_DEMO_HINTS = (
    "free tier", "free demo", "free version", "freemium", "open core",
    "community edition", "community edition", "trial", "free for",
    "free plan", "free to use", "no cost",
)


def fetch(query, tries=5):
    params = urllib.parse.urlencode({
        "q": query,
        "sort": "stars",
        "order": "desc",
        "per_page": PER_PAGE,
    })
    url = API + "?" + params
    headers = {"User-Agent": UA, "Accept": "application/vnd.github+json"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = "Bearer " + token
    last = None
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            last = e
            if e.code == 403:
                # Rate limited. Wait for the window to reset and retry.
                wait = 65
                print("    ! rate limited (403), waiting " + str(wait) +
                      "s to retry '" + query + "'", file=sys.stderr)
                time.sleep(wait)
                continue
            raise
        except urllib.error.URLError as e:
            # Transient network error (e.g. connection aborted). Retry.
            last = e
            wait = 10
            print("    ! network error (" + str(e.reason) + "), waiting " +
                  str(wait) + "s to retry '" + query + "'", file=sys.stderr)
            time.sleep(wait)
            continue
    raise last


def infer_tier(license_info, description, topics):
    lic = (license_info or {}).get("spdx_id") or ""
    lic_low = lic.lower()
    if lic and lic_low in FREE_LICENSES:
        return "Free / Open-Source"
    if lic in ("", "NOASSERTION"):
        # No clear license. Be cautious and flag for the human curator.
        return "Unknown / Check License"
    # Any other SPDX id (e.g. proprietary) -> commercial-leaning.
    blob = (description + " " + " ".join(topics)).lower()
    for hint in COMMERCIAL_HINTS:
        if hint in blob:
            return "Paid / Commercial"
    # Paid but offers a free tier/demo -> keep, but tag it so the user knows.
    for hint in FREE_DEMO_HINTS:
        if hint in blob:
            return "Paid / Commercial (free tier)"
    return "Paid / Commercial"


def main():
    results = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "source": "GitHub Search API (topic sort:stars)",
        "owner": "iDeStolen/git-what",
        "categories": {},
    }

    for category, topics in CATEGORIES.items():
        print("[*] " + category + " ...", file=sys.stderr)
        cap = LEARNING_CODING_CAP if category == LEARNING_CODING else PER_CATEGORY
        seen = {}
        for topic in topics:
            try:
                data = fetch("topic:" + topic)
            except Exception as e:
                print("    ! query '" + topic + "' failed: " + str(e), file=sys.stderr)
                time.sleep(2)
                continue
            for item in data.get("items", []):
                full = item["full_name"]
                if full in seen:
                    continue
                lic = item.get("license")
                tier = infer_tier(lic, item.get("description") or "",
                                  item.get("topics", []))
                # Learning Coding rule: drop paid repos that offer NO free tier.
                if category == LEARNING_CODING and tier == "Paid / Commercial":
                    continue
                seen[full] = {
                    "name": item["name"],
                    "full_name": full,
                    "url": item["html_url"],
                    "description": (item.get("description") or "").strip(),
                    "stars": item.get("stargazers_count", 0),
                    "language": item.get("language"),
                    "license": (lic or {}).get("spdx_id") or "None",
                    "tier": tier,
                    "topics": item.get("topics", []),
                    "category": category,
                }
            time.sleep(2)  # be polite to the rate limit
        top = sorted(seen.values(), key=lambda r: r["stars"], reverse=True)[:cap]
        results["categories"][category] = top
        print("    + " + str(len(top)) + " repos", file=sys.stderr)

    out = "data/repos.json"
    with open(out, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    total = sum(len(v) for v in results["categories"].values())
    print("[done] wrote " + str(total) + " repos across " +
          str(len(CATEGORIES)) + " categories -> " + out, file=sys.stderr)


if __name__ == "__main__":
    main()
