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

## Website capture watcher

The optional Windows job runs independently of the static site. It needs Python 3.12 with Pillow 13.0.0, Windows English OCR, Node and a cached Wrangler CLI. Authenticate with `npx wrangler login` in the scheduled user’s Windows session. Run these commands from the site root in PowerShell, passing the three local website capture directories as variables.

```powershell
python.exe -m pip install Pillow==13.0.0
python.exe -B tools/test_captures.py
./tools/install-watch.ps1 -WindowsRoot $pc -AndroidRoot $android -IPhoneRoot $iphone
Get-ScheduledTaskInfo AgentB-Website-Captures
Get-Content .git/website-captures/watch.log -Tail 20
```

The limited interactive task runs immediately and every 15 minutes while signed in. Use `Disable-ScheduledTask AgentB-Website-Captures` to pause. Each platform uses its most recently modified subdirectory. List a PNG, JPEG or WebP filename and a short public description per line in index.txt. Only supply sanitized public demo images. Local OCR screens common sensitive strings but can miss them. Source names and indexes are never copied to the website. The watcher strips metadata, generates WebP images and places one relevant image beside each matching feature in public. The latest successful batch remains when a source is unavailable.

A changed batch triggers production publication from a temporary snapshot. Local state and logs stay under .git/website-captures. A failed upload retries on the next run. Successful uploads are checked against agentb.app. Unrelated public edits stop automatic publication. After reviewing intentional site edits, refresh only the expected baseline from the site root with the task paused.

```powershell
python.exe -B -c "from tools import captures as c; p=c.STATE/'state.json'; s=c.json.loads(p.read_text()); s['expected']=c.tree(c.PUBLIC); c.save(p,s)"
Enable-ScheduledTask AgentB-Website-Captures
```

## Documentation updates

The 15-minute Windows job reads the public product README, security and behavior documents and license at one main revision. It checks the installer and setup section, builds the six most recent stable release notes under /releases/ and refreshes /reference/ and /license.txt. Use tools/releases.html and tools/reference.html to edit their templates. A failed fetch retains the prior output.

Edit public/guide/index.html directly for the Windows walkthrough. Release sync does not write this page. In the Windows capture index, prefix a caption after its filename with [guide-model], [guide-check], [guide-ready] or [guide-chat] to show the image beside the matching step.

Phone previews appear by topic on Mobile, Everyday and Coding. Index descriptions are used as alt text. There are no screenshot galleries. A Markdown README table linking alternate screen resolutions also works when index.txt is absent. Selected Windows screenshots appear on Everyday and Coding by caption. The production /download/windows redirect is served by Cloudflare Pages using public/_redirects. The simple Python preview does not process redirects.
## Windows product previews

The two windows-*.png images are full, unmodified browser screenshots of the Windows app UI from a disposable profile using the product UI harness and scripted sample conversations. No real account, user data or test results are shown. The website viewer links to original-size PNGs. The [hero] caption in a Windows batch selects a wider-than-tall desktop capture for the homepage. Android and iPhone images never populate the homepage.

## Help center

`/help/` is generated from `tools/help/`. Edit the Markdown in `tools/help/articles`, never the pages in `public/help`. `tools/help/MAP.md` lists every article, its purpose and the screenshots it needs.

```powershell
python tools/help/build.py          # write pages, search index and help sitemap
python tools/help/build.py shots    # refresh screenshots from the newest capture folders, then build (needs Pillow)
python tools/help/build.py check    # fail on stale pages or broken links
```

Add an article by creating its file, listing it in `GROUPS` in `build.py` and in the map. Place a picture with `!shot name` and describe its source file, crop and alt text in `shots.json`. A name with no picture yet is left out of the page and printed by the build. Search runs in the page from `/help/search.json` and sends nothing anywhere. When `help.css` or `help.js` changes, raise its `?v=` number in `page.html`.

A build changes `public`, so pause the capture watcher first, deploy, then refresh its baseline as described above.

## Account page (sign-in test, not launched)

`tools/account/` holds the page for `https://agentb.app/account/` and its help article. The page is online for a sign-in test only: nothing links to it, it is not in the sitemap, and `_headers` marks it `noindex`. It launches when the server reports both Apple and Google as configured and one real sign-in with each has passed. Edit the files here, then copy them to `public/account/`.

```sh
node tools/account/standin.mjs                          # try the page; it prints the address and code
node tools/account/check.mjs <path to playwright> [folder for screenshots]
```

The page talks only to `https://broker.agentb.app`. Apple and Google open in the same tab and return through that server, so no provider script or token reaches this site. The server sets one cookie for its own host, for one hour, which the page cannot read. The page keeps a one-time value in `sessionStorage` until the sign-in is finished.

To launch: move `create-an-account.md` to `tools/help/articles/`, add it to the order in `tools/help/build.py`, link the page, add it to `public/sitemap.xml`, and remove the `X-Robots-Tag` line from `public/_headers`. The rest of that block stays. Its `!` line removes the site-wide policy, because two policies would block the server. This one also leaves out web analytics.

```
/account/*
  ! Content-Security-Policy
  Content-Security-Policy: default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; font-src 'self'; connect-src https://broker.agentb.app; base-uri 'none'; form-action 'none'; frame-ancestors 'none'; upgrade-insecure-requests
  ! Referrer-Policy
  Referrer-Policy: no-referrer
  Cache-Control: no-store
```
