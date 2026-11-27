# Buccaneer System Design Camp

The public website for Buccaneer System Design Camp: a system design program for interview performance, built around one repeatable method (The Code), hands-on labs and weekly peer practice. Live sessions and homework run on our learning platform, Fellowhire.

This repo holds only what participants and prospects see: the site, the published modules and the labs.

## Run locally

No build step. From the repo root:

```bash
python3 -m http.server
# open http://localhost:8000
```

(Opening `index.html` directly from disk will not work, because the site fetches Markdown files.)

## Publish on GitHub Pages (from the root)

1. Push this repo to GitHub on the `main` branch.
2. Go to **Settings, Pages**.
3. Under **Build and deployment**, set **Source** to *Deploy from a branch*, **Branch** to `main`, and the folder to **`/ (root)`**.
4. Save. The site appears at `https://<owner>.github.io/<repo>/` in a minute or two.

The empty `.nojekyll` file tells Pages to serve the files as they are, without Jekyll processing.

## Layout

| Path | What it is |
|---|---|
| `index.html` | Page shell: header, footer, script and style links |
| `assets/style.css` | Presentation only (light theme; change `--accent` to re-colour) |
| `assets/app.js` | Behaviour only: loads data, renders pages, routes |
| `content/program.json` | **Information:** dates, facts, stats, prerequisites, tracks, join and calendar links |
| `content/syllabus.json` | **Curriculum:** The Code and the modules. Status `available` publishes a module; `soon` shows it greyed out |
| `content/*.md`, `content/modules/*.md` | **Prose:** FAQ, join page and published modules (learner-facing text only) |
| `labs/` | Runnable labs, Python standard library only: `caching-lab`, `retry-lab`, `ratelimiter-lab` |

## Publishing a module

1. Add the finished module to `content/modules/NN-slug.md`. It must contain learner-facing text only: no owners, TODOs, drafts or internal notes.
2. Set that module's `status` to `available` in `content/syllabus.json`.

To open registration, set `joinUrl` in `content/program.json`. The Join buttons then link to it.
3. Push.

Everything in this repo is public once it is pushed.
