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

GitHub Pages for `muk9292/tessera-tools` is served from the **`gh-pages` branch (root)** at https://muk9292.github.io/tessera-tools/. `main` holds the sources and the built `docs/`; `./deploy.sh` rebuilds and copies `docs/` to `gh-pages` in one step.

```
./deploy.sh        # python3 build.py + force-push docs/ as the gh-pages branch
```

Why `gh-pages`: the connected GitHub app can push code but cannot call the Pages settings API (`pages=write,administration=write` refused), and a project repo with a `gh-pages` branch is picked up automatically. If Pages is ever switched to `main /docs` in the repo settings, `deploy.sh` can be reduced to `git push origin main`. Pushing a broken build publishes a broken page, so run the build and open `docs/index.html` first.

## Canonical strategy (why this copy does not compete with Blogger)

The same pages are also live at **https://tesseratools.blogspot.com**, which was published first and is the host submitted to Search Console. Two self-canonical copies of one page would compete in search results (duplicate content), so while Blogger is the indexed home:

- Every page on this site that has a 1:1 Blogger twin points `<link rel="canonical">` (and `og:url`) at the Blogger URL — see `BLOGGER_SLUG` / `BLOGGER_INDEX` and `canonical_url()` at the top of `build.py`. GitHub Pages serves as the fast static mirror and direct-run calculator hub; Blogger holds the search ranking.
- The 404 page keeps its own canonical.
- Blogger emits matching self-canonicals on its posts, so there is one canonical URL per page and no conflict.

When this site becomes the main host (custom domain, Blogger 301-redirected here): set `CANONICAL_HOST = "self"` in `build.py`, rebuild, and submit `docs/sitemap.xml` in Search Console. Nothing else in the build changes.

## Notes on changing the domain

`ORIGIN` and `BASE` at the top of `build.py` control every absolute URL (canonical tags, OG images, sitemap, feed). When the site moves to its own domain, set `BASE = ""`, change `ORIGIN`, add a `CNAME` file to `docs/`, and rebuild.
