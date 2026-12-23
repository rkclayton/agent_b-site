# Agent B site

Public site for [Agent_b](https://github.com/rkclayton/agent_b), served at `https://agentb.app`.

## Local preview

```powershell
python -m http.server 4173 --directory public
```

Open `http://localhost:4173`. There is no install or build step.

## Cloudflare Pages

- Production branch: `main`
- Build command: leave blank
- Build output directory: `public`
- Custom domain: `agentb.app`

The existing Pages project is `agentb-app`. Deploy production after verification:

```powershell
npx wrangler pages deploy public --project-name agentb-app --branch main
```

The project already owns the `agentb.app` custom domain.

Cloudflare Web Analytics is already enabled on the Pages project. The response CSP permits its automatically injected script and same-origin performance beacon; no other third-party script is allowed.

## Help center

`/help/` is generated from `tools/help/`. Edit the Markdown in `tools/help/articles`, never the pages in `public/help`. `tools/help/MAP.md` lists every article, its purpose and the screenshots it needs.

```powershell
python tools/help/build.py          # write pages, search index and help sitemap
python tools/help/build.py shots    # refresh screenshots from the newest capture folders, then build (needs Pillow)
python tools/help/build.py check    # fail on stale pages or broken links
```

Add an article by creating its file, listing it in `GROUPS` in `build.py` and in the map. Place a picture with `!shot name` and describe its source file, crop and alt text in `shots.json`. A name with no picture yet is left out of the page and printed by the build. Search runs in the page from `/help/search.json` and sends nothing anywhere. When `help.css` or `help.js` changes, raise its `?v=` number in `page.html`.

A build changes `public`, so pause the capture watcher first, deploy, then refresh its baseline as described above.
