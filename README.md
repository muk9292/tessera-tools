# Tessera Tools

Free calculators and plain-English guides for freelancers, published as a static site on GitHub Pages.

**Live:** https://muk9292.github.io/tessera-tools/

| Page | What it does |
| --- | --- |
| `/tools/freelance-hourly-rate-calculator/` | Hourly, day, week and month rate from take-home target, costs, tax and billable hours |
| `/tools/quarterly-tax-estimator/` | 2026 US federal quarterly tax for sole proprietors, with the safe-harbour test |
| `/tools/project-quote-calculator/` | Project quote with contingency, materials, discount, tax and deposit |
| `/guides/` | Five guides: setting a rate, quarterly taxes, payment terms, Schedule C deductions, fixed-price quotes |

Every calculator prints its formula, uses no third-party requests, stores nothing, and runs entirely in the browser.

## Build

```
python3 build.py          # content/ + templates/ + partials/ → docs/
```

No dependencies for the HTML build. `build_og` uses Pillow to render the 1200×630 share cards into `docs/assets/og/`; if Pillow is missing, the build still succeeds and skips them.

## Structure

```
content/*.md        one file per page; YAML-ish front matter + markdown subset
templates/base.html single page shell ({{PLACEHOLDER}} substitution)
partials/*.html     the calculator markup, injected with {{calc:name}}
assets/             style.css, app.js, fonts (woff2), favicon source
build/              build-time fonts for OG cards
build.py            generator: pages, indexes, sitemap.xml, robots.txt, feed.xml, 404
docs/               build output, served by GitHub Pages (main branch → /docs)
```

## Adding a page

1. Copy an existing file in `content/` and change `path`, `type` (`article`, `tool` or `page`), `h1`, `title`, `description`, `date`, `updated`, and the `faq` list.
2. Write the body in the markdown subset: `##`, `###`, paragraphs, `-` and `1.` lists, `|` tables, `>` blockquotes (`> Answer: …` renders as the answer box), fenced code, `**bold**`, `[links](url)`.
3. `[[cta:rate-card]]` inserts the paid-product box; available keys: `rate-card`, `books`, `invoice`.
4. Internal links must start with `{{BASE}}` (for example `[guide]({{BASE}}/guides/)`) so the build can rewrite the path.
5. Run `python3 build.py` and commit `content/`, `docs/` and anything else that changed.

## Deploy

Commits to `main` are served from `/docs` by GitHub Pages — nothing else is needed. Pushing a broken build publishes a broken page, so run the build and open `docs/index.html` first.

## Notes on changing the domain

`ORIGIN` and `BASE` at the top of `build.py` control every absolute URL (canonical tags, OG images, sitemap, feed). When the site moves to its own domain, set `BASE = ""`, change `ORIGIN`, add a `CNAME` file to `docs/`, and rebuild.
