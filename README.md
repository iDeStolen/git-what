# Git What?

> A phone-book for GitHub. Find free, open-source tools by what they **do** — so you never reinvent the wheel.

GitHub has **~159 million public repositories**. For someone new, that's not a library — it's a fog. **Git What?** cuts through it: a curated, searchable directory of free and open-source tools, sorted by what they actually *do*, tagged by tier (Free vs Paid/Commercial), and ranked by community stars.

The whole point, in Victor's words: *help people find free tools that make life easier and conserve great research instead of building it again from scratch.*

## What's inside

- **10 categories**: Games · Coding / Dev Tools · Apps · AI / ML · Research & Reference · Creative · Privacy / Security · Learning / Books · Automation / Scripts · **Learning Coding**
- The 9 main tabs hold up to **100 repos each** (kept scannable). **Learning Coding** is the deep well — as many free, usable coding resources as GitHub offers (paid repos with *no* free tier are excluded; paid repos that offer a free demo/tier are kept and clearly tagged).
- Each tool shows: **name, link, stars, tier, language, license, and a plain-English description of what it does.**
- **Instant search** — type "game", "notes", "encryption" and filter live.
- **Category buttons** for one-click browsing.
- **100% static** — no server, no database to run. Hosted free on GitHub Pages.

## Live site

Once enabled: **https://idestolen.github.io/git-what/**

## How the data is built

`scripts/fetch_repos.py` queries the GitHub Search API (`topic:X sort:stars`) for the top free/open-source repos in each category and writes `data/repos.json`. Tier is inferred from the repo's license:

| License | Tier shown |
|---------|------------|
| MIT, Apache, GPL, BSD, etc. (OSI) | `Free / Open-Source` |
| Proprietary / commercial, no free option | `Paid / Commercial` |
| Paid but offers a free demo/tier | `Paid / Commercial (free tier)` |
| None / unclear | `Unknown / Check License` |

> Note: the scraper respects GitHub's rate limits. Run it with an authenticated token (env `GITHUB_TOKEN`) for higher limits. Human curation is the soul of this project — see Contributing.

## Local preview

```bash
git clone https://github.com/iDeStolen/git-what.git
cd git-what
python -m http.server 8000
# open http://localhost:8000
```

(Opening `index.html` directly via `file://` may block the local `fetch` in some browsers — use the tiny server above.)

## Regenerate the data

```bash
export GITHUB_TOKEN=your_token   # optional but recommended
python scripts/fetch_repos.py
```

## Contributing

We *want* your help — the directory is only as good as the community behind it. See [CONTRIBUTING.md](CONTRIBUTING.md). You don't need to code: you can add a tool through GitHub's web editor in two minutes.

## License

[MIT](LICENSE) — free, like the tools we list.
