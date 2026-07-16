# Contributing to Git What?

Thanks for helping people find free tools instead of reinventing the wheel. 💚

You do **not** need to be a programmer to contribute. There are two ways to add a tool.

---

## Option A — No coding required (GitHub web editor)

1. Open the data file: [`data/repos.json`](data/repos.json).
2. Click the **pencil (✏️) edit** icon (top-right).
3. Find the right category array, e.g. `"Coding / Dev Tools": [`, and add an entry like this **inside the brackets** (after a comma):

   ```json
   {
     "name": "ripgrep",
     "full_name": "BurntSushi/ripgrep",
     "url": "https://github.com/BurntSushi/ripgrep",
     "description": "A blazingly fast recursive search tool that respects gitignore.",
     "stars": 48000,
     "language": "Rust",
     "license": "MIT",
     "tier": "Free / Open-Source",
     "topics": ["search", "cli", "grep"],
     "category": "Coding / Dev Tools"
   }
   ```

   - `tier` must be one of: `"Free / Open-Source"`, `"Paid / Commercial"`, or `"Unknown / Check License"`.
   - Keep the JSON valid (commas between entries, no trailing comma).
4. Scroll down, write a short commit message like `add ripgrep to Coding`, and choose **"Create a new branch and open a pull request"**.
5. Submit. That's it.

---

## Option B — With git (for developers)

```bash
git fork https://github.com/iDeStolen/git-what
git clone https://github.com/<you>/git-what
cd git-what
# edit data/repos.json (or run the scraper)
python scripts/fetch_repos.py        # optional: refresh from GitHub API
git commit -am "add <tool> to <category>"
git push
# open a PR on github.com/iDeStolen/git-what
```

To refresh the whole dataset from the API:

```bash
export GITHUB_TOKEN=your_token       # free personal token, higher rate limit
python scripts/fetch_repos.py
```

---

## Rules of thumb

- **Free / open-source first.** This directory exists to save people money and effort. Commercial tools may be listed but must be clearly tagged `Paid / Commercial`.
- **Plain-English descriptions.** Imagine you're telling a friend what the tool does. No jargon for jargon's sake.
- **Real repos only.** Link to the actual GitHub repository.
- **One tool, one category** as its primary home (you can still list topics for cross-search).
- **Be kind.** We're all here to help each other not reinvent the wheel.

Questions? Open an [Issue](https://github.com/iDeStolen/git-what/issues). Welcome aboard. 🚀
