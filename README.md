# Market Feed: setup (about 15 minutes, free)

Files: `index.html` (the site), `fetch.py` (reads Telegram), `.github/workflows/fetch.yml` (runs it every 15 minutes), `posts.json` (the data).

## 1. GitHub
1. Open your new repository, then **Add file > Upload files**. Drag in `index.html`, `fetch.py`, `posts.json`, `README.md`. Commit.
2. **Add file > Create new file.** In the name box type `.github/workflows/fetch.yml` (typing the slashes creates the folders). Paste the contents of `fetch.yml`. Commit.
3. Open **Settings > Actions > General > Workflow permissions**, choose **Read and write permissions**, Save.
4. Open the **Actions** tab, pick **fetch-news**, click **Run workflow**. After about a minute `posts.json` fills with posts.

## 2. Cloudflare Pages (the public link)
1. Cloudflare dashboard > **Workers & Pages > Create > Pages > Connect to Git**, choose your repository.
2. Build command: leave empty. Output directory: `/` (or leave empty). Click **Save and Deploy**.
3. You get a link like `yourname.pages.dev`. Send it to anyone. Every new `posts.json` commit redeploys it automatically.

## Notes
- Sections: BRICS News = Geopolitical, Cointelegraph = Crypto, Ninja News is sorted by keywords. Edit the `KW` lists in `fetch.py` to tune it.
- Posts older than 7 days are dropped (`KEEP_DAYS`).
- Posts belong to their channels. The site shows the source and a link to each original; keep that attribution.
- The AI brief at 09:00 is left out for now.
