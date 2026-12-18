#!/usr/bin/env python3
"""
Tessera Tools — static site builder.

    python3 build.py            build docs/ from content/ + templates/
    python3 build.py --serve    build, then print the file:// entry point

No dependencies beyond the standard library for the HTML build.
OG images need Pillow (only if --og is passed).
"""
import html
import json
import os
import re
import shutil
import sys
import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.join(HERE, "content")
TEMPLATES = os.path.join(HERE, "templates")
ASSETS = os.path.join(HERE, "assets")
PARTIALS = os.path.join(HERE, "partials")
STATIC = os.path.join(HERE, "static")   # copied as-is (e.g. static/leebubu/)
OUT = os.path.join(HERE, "docs")

SITE_NAME = "Tessera Tools"
ORIGIN = "https://muk9292.github.io"
BASE = "/tessera-tools"            # set to "" when the site moves to its own domain
URL = ORIGIN + BASE

# ---------------------------------------------------------------- canonical
# The same pages are live on Blogger (https://tesseratools.blogspot.com),
# which was published and submitted to Search Console first. Two self-canonical
# copies of the same page would compete in search (duplicate content), so while
# Blogger is the indexed home, every page here that has a 1:1 Blogger twin
# points rel=canonical (and og:url) at the Blogger URL. GitHub Pages acts as
# the fast static mirror and direct-run calculator hub until the site moves
# over: then set CANONICAL_HOST = "self" (and point/redirect Blogger here).
BLOG = "https://tesseratools.blogspot.com"
CANONICAL_HOST = "blogger"         # "blogger" = defer to the indexed blog, "self" = own URL

# front-matter `path` -> Blogger post slug at /2026/12/<slug>.html
BLOGGER_SLUG = {
    "tools/freelance-hourly-rate-calculator": "freelance-hourly-rate-calculator",
    "tools/quarterly-tax-estimator": "quarterly-tax-estimator-for-self",
    "tools/project-quote-calculator": "project-quote-and-deposit-calculator",
    "guides/how-to-set-freelance-hourly-rate": "how-to-set-your-freelance-hourly-rate",
    "guides/quarterly-estimated-taxes": "quarterly-estimated-taxes-for",
    "guides/freelance-deposits-payment-terms": "deposits-and-payment-terms-that-get-paid",
    "guides/schedule-c-deductions": "schedule-c-deductions-for-freelancers",
    "guides/hourly-rate-vs-fixed-price-quote": "hourly-rate-or-fixed-price-for-project",
    "guides/1099-tax-california": "1099-tax-in-california-2026",
    "guides/1099-tax-texas": "1099-tax-in-texas-2026",
    "guides/1099-tax-new-york": "1099-tax-in-new-york-2026",
    "guides/1099-tax-florida": "1099-tax-in-florida-2026",
    "guides/1099-tax-washington": "1099-tax-in-washington-2026",
    "guides/1099-tax-illinois": "1099-tax-in-illinois-2026",
    "guides/1099-tax-georgia": "1099-tax-in-georgia-2026",
    "guides/1099-tax-north-carolina": "1099-tax-in-north-carolina-2026",
    "guides/1099-tax-michigan": "1099-tax-in-michigan-2026",
    "guides/freelance-web-developer-rate": "freelance-web-developer-rates-2026",
    "guides/freelance-graphic-designer-rate": "freelance-graphic-designer-rates-2026",
    "guides/freelance-ui-ux-designer-rate": "freelance-ui-ux-designer-rates-2026",
    "guides/freelance-video-editor-rate": "freelance-video-editor-rates-2026",
    "guides/freelance-copywriter-rate": "freelance-copywriter-rates-2026",
    "guides/freelance-marketing-consultant-rate": "freelance-marketing-consultant-rates",
    "guides/freelance-bookkeeper-rate": "freelance-bookkeeper-rates-2026",
    "guides/freelance-photographer-rate": "freelance-photographer-rates-2026",
    "guides/freelance-virtual-assistant-rate": "freelance-virtual-assistant-rates-2026",
    "guides/1099-tax-by-state": "1099-tax-by-state-2026",
    "guides/freelance-rates-by-role": "freelance-rates-by-role-2026",
    "about": "about",
    "privacy": "privacy",
    "terms": "terms-of-use",
}
BLOGGER_INDEX = {
    "": BLOG + "/",
    "tools": BLOG + "/2026/12/calculators.html",
    "guides": BLOG + "/2026/12/guides.html",
}


def canonical_url(path):
    """Canonical URL for a page path (front-matter `path`, no slashes)."""
    p = path.strip("/")
    if CANONICAL_HOST == "blogger":
        if p in BLOGGER_INDEX:
            return BLOGGER_INDEX[p]
        if p in BLOGGER_SLUG:
            return f"{BLOG}/2026/12/{BLOGGER_SLUG[p]}.html"
    return URL + "/" + (p + "/" if p else "")

# --base "" --out preview   → a local copy with root-relative links, served from
# the output folder (`python3 -m http.server` inside it).
TODAY = datetime.date.today()

PRODUCTS = {
    "rate-card": {
        "name": "Tessera Rate Card",
        "line": "turns your target income into an hourly, day and project rate, builds the quote, and checks the margin before you send it.",
        "etsy": "https://www.etsy.com/listing/4642503114/freelancer-hourly-rate-calculator-quote",
        "gumroad": "https://whdanr.gumroad.com/l/rate-card",
    },
    "books": {
        "name": "Tessera Books",
        "line": "a ledger with 22 Schedule C categories, a quarterly-tax engine and Schedule C reports — one HTML file that also exports to Excel.",
        "etsy": "https://www.etsy.com/listing/4642501574/small-business-bookkeeping-quarterly-tax",
        "gumroad": "https://whdanr.gumroad.com/l/books-and-tax",
    },
    "invoice": {
        "name": "Tessera Invoice Studio",
        "line": "numbered invoices with payment terms, deposits, tax and a print layout that does not look like a spreadsheet.",
        "etsy": "https://www.etsy.com/listing/4641690900/invoice-generator-template-freelance",
        "gumroad": "https://whdanr.gumroad.com/l/invoice-studio",
    },
}

# ---------------------------------------------------------------- utilities


def slugify(text):
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s-]", "", text)
    text = re.sub(r"\s+", "-", text.strip())
    return re.sub(r"-{2,}", "-", text)


def money(n, cur="$"):
    neg = n < 0
    n = abs(float(n))
    s = f"{n:,.2f}".rstrip("0").rstrip(".") if n % 1 else f"{n:,.0f}"
    return ("−" if neg else "") + cur + s


def write(rel, text):
    path = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


# ---------------------------------------------------------------- front matter


def parse_front_matter(raw):
    """
    Tiny front-matter reader for the shapes this site uses:

        key: value
        list: a, b, c
        faq:
          - q: question
            a: answer
    """
    if not raw.startswith("---"):
        return {}, raw
    end = raw.index("\n---", 3)
    head = raw[3:end].strip("\n")
    body = raw[end + 4:].lstrip("\n")

    meta, key, item = {}, None, None
    for line in head.split("\n"):
        if not line.strip():
            continue
        m_item = re.match(r"^(\s*)-\s+(.*)$", line)
        m_key = re.match(r"^(\s*)([A-Za-z0-9_]+):\s*(.*)$", line)

        if m_item:
            item = None
            payload = m_item.group(2).strip()
            if key is None:
                continue
            if ":" in payload:
                k, v = payload.split(":", 1)
                item = {k.strip(): v.strip()}
                meta.setdefault(key, []).append(item)
            else:
                meta.setdefault(key, []).append(payload)
            continue

        if m_key and not m_key.group(1):
            key, val = m_key.group(2), m_key.group(3).strip()
            item = None
            if val == "":
                meta[key] = meta.get(key, [])
            elif val.startswith("[") and val.endswith("]"):
                meta[key] = [v.strip() for v in val[1:-1].split(",") if v.strip()]
            else:
                meta[key] = val
            continue

        if m_key and item is not None:          # continuation of a list item
            item[m_key.group(2)] = m_key.group(3).strip()

    return meta, body


# ---------------------------------------------------------------- markdown

CALC_RE = re.compile(r"\{\{calc:([a-z0-9-]+)\}\}")
CTA_RE = re.compile(r"\[\[cta:([a-z0-9-]+)\]\]")


def inline(text):
    parts = re.split(r"(`[^`]+`)", text)
    out = []
    for p in parts:
        if len(p) > 2 and p.startswith("`") and p.endswith("`"):
            out.append("<code>" + html.escape(p[1:-1]) + "</code>")
            continue
        t = html.escape(p, quote=False)
        t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
        t = re.sub(r"(?<![\*\w])\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", t)
        t = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', t)
        out.append(t)
    return "".join(out)


def cta_block(key):
    p = PRODUCTS[key]
    return f"""<aside class="cta">
  <div>
    <span class="lab">The paid version</span>
    <h3>{p['name']}</h3>
    <p>{p['line']}</p>
    <div class="price">Instant download · links open in a new tab</div>
  </div>
  <div style="display:flex;gap:8px;flex-wrap:wrap">
    <a class="btn primary" href="{p['etsy']}" target="_blank" rel="noopener nofollow">Etsy</a>
    <a class="btn" href="{p['gumroad']}" target="_blank" rel="noopener nofollow">Gumroad</a>
  </div>
</aside>"""


def md_to_html(md, toc):
    """Convert the site's markdown subset. `toc` collects (level, id, text)."""
    lines = md.replace("\r\n", "\n").split("\n")
    out, i = [], 0

    def flush_para(buf):
        if buf:
            out.append("<p>" + inline(" ".join(buf).strip()) + "</p>")
            buf.clear()

    para = []
    while i < len(lines):
        line = lines[i]
        s = line.strip()

        if m := CALC_RE.fullmatch(s):
            flush_para(para)
            out.append(read_partial(m.group(1)))
            i += 1
            continue
        if m := CTA_RE.fullmatch(s):
            flush_para(para)
            out.append(cta_block(m.group(1)))
            i += 1
            continue

        if not s:
            flush_para(para)
            i += 1
            continue

        if s.startswith("### "):
            flush_para(para)
            t = s[4:].strip()
            hid = slugify(t)
            toc.append((3, hid, t))
            out.append(f'<h3 id="{hid}">{inline(t)}</h3>')
            i += 1
            continue

        if s.startswith("## "):
            flush_para(para)
            t = s[3:].strip()
            hid = slugify(t)
            toc.append((2, hid, t))
            out.append(f'<h2 id="{hid}">{inline(t)}</h2>')
            i += 1
            continue

        if s.startswith("```"):
            flush_para(para)
            i += 1
            buf = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1
            out.append("<pre><code>" + html.escape("\n".join(buf)) + "</code></pre>")
            continue

        if s in ("---", "***"):
            flush_para(para)
            out.append("<hr>")
            i += 1
            continue

        # table
        if s.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s:|-]+\|?$", lines[i + 1].strip()):
            flush_para(para)
            header = [c.strip() for c in s.strip("|").split("|")]
            i += 2
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            th = "".join(f"<th>{inline(c)}</th>" for c in header)
            body = ""
            for r in rows:
                cells = ""
                for j, c in enumerate(r):
                    cls = ' class="num"' if re.fullmatch(r"[−\-$\d.,%× ]+", c or "") and j > 0 else ""
                    cells += f"<td{cls}>{inline(c)}</td>"
                body += f"<tr>{cells}</tr>"
            out.append(f"<table><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table>")
            continue

        # blockquote / callout
        if s.startswith(">"):
            flush_para(para)
            buf = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip()[1:].strip())
                i += 1
            kind = ""
            if buf and buf[0].lower().startswith("answer:"):
                kind = "answer"
                first = buf[0][7:].strip()
                buf = ([first] if first else []) + buf[1:]
            inner = md_to_html("\n\n".join(buf), [])
            if kind == "answer":
                out.append(f'<div class="answer"><span class="lab">Short answer</span>{inner}</div>')
            else:
                out.append(f"<blockquote>{inner}</blockquote>")
            continue

        # lists
        if re.match(r"^[-*] ", s):
            flush_para(para)
            items = []
            while i < len(lines) and re.match(r"^[-*] ", lines[i].strip()):
                items.append(lines[i].strip()[2:].strip())
                i += 1
            out.append("<ul>" + "".join(f"<li>{inline(x)}</li>" for x in items) + "</ul>")
            continue

        if re.match(r"^\d+\. ", s):
            flush_para(para)
            items = []
            while i < len(lines) and re.match(r"^\d+\. ", lines[i].strip()):
                items.append(re.sub(r"^\d+\. ", "", lines[i].strip()))
                i += 1
            out.append("<ol>" + "".join(f"<li>{inline(x)}</li>" for x in items) + "</ol>")
            continue

        para.append(line)
        i += 1

    flush_para(para)
    return "\n".join(out)


def read_partial(name):
    path = os.path.join(PARTIALS, name + ".html")
    with open(path, encoding="utf-8") as f:
        return f.read().replace("{{BASE}}", BASE)


# ---------------------------------------------------------------- page shell


def nav(active):
    items = [
        ("tools", f"{BASE}/tools/", "Calculators"),
        ("guides", f"{BASE}/guides/", "Guides"),
        ("about", f"{BASE}/about/", "About"),
    ]
    return "".join(
        f'<a href="{href}"{" aria-current=\"page\"" if key == active else ""}>{label}</a>'
        for key, href, label in items
    )


def render(meta, body, scripts="", active=""):
    with open(os.path.join(TEMPLATES, "base.html"), encoding="utf-8") as f:
        tpl = f.read()
    canon = meta["canonical"]
    values = {
        "TITLE": meta["title"],
        "DESC": meta["description"],
        "CANONICAL": canon,
        "OG_TITLE": meta.get("og_title", meta["title"]),
        "OG_IMAGE": meta.get("og_image", URL + "/assets/og/default.png"),
        "OG_TYPE": meta.get("og_type", "website"),
        "JSONLD": json.dumps(meta["jsonld"], ensure_ascii=False, indent=1) if meta.get("jsonld") else "{}",
        "NAV": nav(active),
        "BODY": body,
        "SCRIPTS": scripts,
        "BASE": BASE,
        "YEAR": str(TODAY.year),
    }
    for k, v in values.items():
        tpl = tpl.replace("{{" + k + "}}", str(v))
    return tpl


def breadcrumb(items):
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": n + 1, "name": name, "item": URL + path}
            for n, (name, path) in enumerate(items)
        ],
    }


def faq_html(faq):
    rows = "".join(
        f"<details><summary>{inline(f['q'])}</summary><p>{inline(f['a'])}</p></details>" for f in faq
    )
    return f'<section class="faq" aria-label="Questions"><h2>Questions people ask</h2>{rows}</section>'


def faq_json(faq):
    return {
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": f["q"],
             "acceptedAnswer": {"@type": "Answer", "text": f["a"]}}
            for f in faq
        ],
    }


def toc_html(toc, extra=""):
    if not toc:
        return ""
    lis = "".join(f'<li><a href="#{hid}">{html.escape(t)}</a></li>' for lvl, hid, t in toc if lvl == 2)
    side = f'<div class="side-cta">{extra}</div>' if extra else ""
    return f'<aside class="toc"><span class="lab">On this page</span><ol>{lis}</ol>{side}</aside>'


def page_scripts(page):
    return f'<script src="{BASE}/assets/app.js" defer></script>'


# ---------------------------------------------------------------- page types


def build_article(meta, body_md, path, kind):
    toc = []
    content = md_to_html(body_md, toc).replace("{{BASE}}", BASE)
    faq = meta.get("faq") or []
    if faq:
        content += faq_html(faq)

    date = meta.get("date", str(TODAY))
    updated = meta.get("updated", date)
    label = meta.get("label", "Guide")
    read = meta.get("reading", "9 min")
    lede = meta.get("lede", "")

    head = f"""<article>
<header class="article-head"><div class="narrow">
<p class="eyebrow">{label}</p>
<h1>{inline(meta['h1'])}</h1>
<div class="article-meta"><span>Updated {datetime.date.fromisoformat(updated):%d %B %Y}</span><span class="dot">·</span><span>{read} read</span><span class="dot">·</span><span>Figures: IRS Rev. Proc. 2025-32</span></div>
</div></header>
<div class="wrap"><div class="layout"><div class="prose">
{('<p class="lede" style="font-size:1.1rem;color:var(--ink)">' + inline(lede) + '</p>') if lede else ''}
{content}
</div>{toc_html(toc, meta.get('side', ''))}</div></div>
</article>"""

    canonical = canonical_url(path)
    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Article",
                "headline": meta["h1"],
                "description": meta["description"],
                "datePublished": date,
                "dateModified": updated,
                "inLanguage": "en-US",
                "mainEntityOfPage": {"@type": "WebPage", "@id": canonical},
                "author": {"@type": "Organization", "name": SITE_NAME, "url": URL + "/about/"},
                "publisher": {"@type": "Organization", "name": SITE_NAME, "url": URL + "/"},
                "image": URL + "/assets/og/" + slugify(meta["h1"])[:60] + ".png",
            },
            breadcrumb([("Home", "/"), ("Guides", "/guides/"), (meta["nav_title"] if meta.get("nav_title") else meta["h1"], "/" + path.strip("/") + "/")]),
        ],
    }
    if faq:
        jsonld["@graph"].append(faq_json(faq))

    meta.update({
        "title": meta.get("title") or f"{meta['h1']} — {SITE_NAME}",
        "canonical": canonical,
        "og_type": "article",
        "jsonld": jsonld,
        "og_image": URL + "/assets/og/" + slugify(meta["h1"])[:60] + ".png",
    })
    write(path.strip("/") + "/index.html", render(meta, head, page_scripts(path), "guides"))


def build_tool(meta, body_md, path):
    toc = []
    content = md_to_html(body_md, toc).replace("{{BASE}}", BASE)
    faq = meta.get("faq") or []
    if faq:
        content += faq_html(faq)

    updated = meta.get("updated", str(TODAY))
    head = f"""<article>
<header class="article-head"><div class="narrow">
<p class="eyebrow">Free calculator · {meta.get('kicker', 'runs in your browser')}</p>
<h1>{inline(meta['h1'])}</h1>
<div class="article-meta"><span>Checked {datetime.date.fromisoformat(updated):%d %B %Y}</span><span class="dot">·</span><span>{meta.get('reading', '6 min')} read</span><span class="dot">·</span><span>No signup · nothing stored</span></div>
</div></header>
<div class="wrap"><div class="layout"><div class="prose">
{content}
</div>{toc_html(toc, meta.get('side', ''))}</div></div>
</article>"""

    canonical = canonical_url(path)
    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebApplication",
                "name": meta["h1"],
                "url": canonical,
                "applicationCategory": "FinanceApplication",
                "operatingSystem": "Any browser",
                "browserRequirements": "JavaScript",
                "description": meta["description"],
                "dateModified": updated,
                "inLanguage": "en-US",
                "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
                "publisher": {"@type": "Organization", "name": SITE_NAME, "url": URL + "/"},
            },
            breadcrumb([("Home", "/"), ("Calculators", "/tools/"), (meta["nav_title"] if meta.get("nav_title") else meta["h1"], "/" + path.strip("/") + "/")]),
        ],
    }
    if faq:
        jsonld["@graph"].append(faq_json(faq))

    meta.update({
        "title": meta.get("title") or f"{meta['h1']} — {SITE_NAME}",
        "canonical": canonical,
        "og_type": "website",
        "jsonld": jsonld,
        "og_image": URL + "/assets/og/" + slugify(meta["h1"])[:60] + ".png",
    })
    write(path.strip("/") + "/index.html", render(meta, head, page_scripts(path), "tools"))


def build_page(meta, body_md, path):
    toc = []
    content = md_to_html(body_md, toc)
    head = f"""<article>
<header class="article-head"><div class="narrow">
<p class="eyebrow">{meta.get('label', 'About')}</p>
<h1>{inline(meta['h1'])}</h1>
</div></header>
<div class="wrap"><div class="layout"><div class="prose">{content}</div>{toc_html(toc)}</div></div>
</article>"""
    canonical = canonical_url(path)
    meta.update({
        "title": meta.get("title") or f"{meta['h1']} — {SITE_NAME}",
        "canonical": canonical,
        "jsonld": {
            "@context": "https://schema.org",
            "@graph": [
                {"@type": "WebPage", "name": meta["h1"], "url": canonical,
                 "description": meta["description"], "inLanguage": "en-US",
                 "dateModified": meta.get("updated", str(TODAY))},
                breadcrumb([("Home", "/"), (meta["h1"], "/" + path.strip("/") + "/")]),
            ],
        },
        "og_image": URL + "/assets/og/" + slugify(meta["h1"])[:60] + ".png",
    })
    write(path.strip("/") + "/index.html", render(meta, head, "", ""))


# ---------------------------------------------------------------- collections


def load_content():
    items = []
    for root, _, files in os.walk(CONTENT):
        for fn in sorted(files):
            if not fn.endswith(".md"):
                continue
            p = os.path.join(root, fn)
            raw = open(p, encoding="utf-8").read()
            meta, body = parse_front_matter(raw)
            meta["_body"] = body
            meta["_file"] = os.path.relpath(p, HERE)
            meta.setdefault("type", "article")
            items.append(meta)
    return items


def card_html(item):
    path = item["path"].strip("/")
    kicker = {"tool": "Calculator", "article": "Guide", "page": "Page"}.get(item["type"], "Guide")
    return f"""<a class="card" href="{BASE}/{path}/">
  <span class="idx">{kicker}</span>
  <h3>{html.escape(item.get('card_title', item['h1']))}</h3>
  <p>{html.escape(item.get('card_desc', item['description']))}</p>
  <span class="more">{item.get('card_more', 'Read')} →</span>
</a>"""


def build_indexes(items):
    tools = [i for i in items if i["type"] == "tool"]
    guides = [i for i in items if i["type"] == "article"]
    tools.sort(key=lambda i: i.get("order", 99))
    guides.sort(key=lambda i: i.get("date", ""), reverse=True)

    # home
    home_body = f"""<section class="hero"><div class="wrap">
<p class="eyebrow">Free calculators · no account</p>
<h1>The maths behind what you <em>charge</em>.</h1>
<p class="lede">Three calculators that answer the questions freelancers actually ask — what is my rate, how much do I owe the IRS this quarter, and what should I quote? Every number is shown with its arithmetic, and nothing you type leaves your browser.</p>
<div class="hero-actions">
  <a class="btn primary" href="{BASE}/tools/freelance-hourly-rate-calculator/">Find my hourly rate</a>
  <a class="btn" href="{BASE}/tools/quarterly-tax-estimator/">Estimate quarterly tax</a>
  <span class="hero-note">2-minute answers</span>
</div>
</div></section>

<section class="section"><div class="wrap">
<p class="eyebrow">01 — Calculators</p>
<h2>Three tools, no signup</h2>
<p class="sub">Each one starts from the money you want to keep, not from a number someone else picked. Figures use the IRS's 2026 published values.</p>
<div class="grid-3">
{''.join(card_html(i) for i in tools)}
</div>
</div></section>

<section class="section alt"><div class="wrap">
<p class="eyebrow">02 — Guides</p>
<h2>How the numbers are built</h2>
<p class="sub">Table-driven, with worked examples and the IRS line each figure comes from. Written for people who would rather see the arithmetic than trust a black box.</p>
<ul class="linklist">
{''.join(f'<li><a href="{BASE}/{g["path"].strip("/")}/"><span class="t">{html.escape(g["h1"])}</span><span class="m">{g.get("reading","9 min")}</span></a></li>' for g in guides[:5])}
</ul>
<div style="margin-top:24px"><a class="btn" href="{BASE}/guides/">All guides</a></div>
</div></section>

<section class="section"><div class="wrap">
<p class="eyebrow">03 — Why this exists</p>
<div class="grid-2">
<div>
<h2>Built by a studio that sends quotes</h2>
<p style="color:var(--ink-2)">Tessera is a one-person design studio. These calculators are the ones we use to price our own work and to put money aside for tax. The paid versions — a rate and quote app, a bookkeeping ledger with a quarterly tax engine, an invoice generator — hold the records; these pages are the free arithmetic in front of them.</p>
<p style="color:var(--ink-2)">No pop-ups, no email capture, no analytics script. If a page is wrong, it is wrong in public: the method and the source figures are printed underneath every result.</p>
</div>
<div class="callout-strip">
<svg width="18" height="18" viewBox="0 0 24 24" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="10" stroke="#B3381D" stroke-width="1.4"/><path d="M12 7v6M12 16.5v.5" stroke="#B3381D" stroke-width="1.6" stroke-linecap="round"/></svg>
<div><strong>Educational estimates.</strong> The calculators assume a US sole proprietor filing Schedule C, the standard deduction, no credits, and no other income. They do not replace a tax professional, and they are not legal or financial advice. Every method is documented so you can check it.</div>
</div>
</div>
</div></section>"""

    home_meta = {
        "title": "Tessera Tools — free calculators for freelancers (rate, tax, quotes)",
        "description": "Three free calculators for freelancers and 1099 contractors: hourly rate from the income you want to keep, quarterly estimated tax on 2026 IRS figures, and project quotes with deposits. No signup.",
        "canonical": canonical_url(""),
        "og_type": "website",
        "og_title": "Free calculators for freelancers — rate, tax, quotes",
        "og_image": URL + "/assets/og/home.png",
        "jsonld": {
            "@context": "https://schema.org",
            "@graph": [
                {"@type": "WebSite", "name": SITE_NAME, "url": URL + "/", "inLanguage": "en-US",
                 "description": "Free calculators and guides for freelancers: hourly rate, quarterly tax, quotes.",
                 "publisher": {"@type": "Organization", "name": SITE_NAME, "url": URL + "/"}},
                {"@type": "Organization", "name": SITE_NAME, "url": URL + "/",
                 "description": "A one-person design studio publishing free calculators for freelancers.",
                 "sameAs": [PRODUCTS["rate-card"]["etsy"].split("/listing/")[0]]},
                {"@type": "ItemList", "itemListElement": [
                    {"@type": "ListItem", "position": n + 1, "name": t["h1"],
                     "url": URL + "/" + t["path"].strip("/") + "/"} for n, t in enumerate(tools)
                ]},
            ],
        },
    }
    write("index.html", render(home_meta, home_body, "", ""))

    # tools index
    tools_body = f"""<section class="hero"><div class="wrap">
<p class="eyebrow">Calculators</p>
<h1>Three numbers that decide your year.</h1>
<p class="lede">Your rate, your tax bill, and your quote. Each calculator prints its formula and the figures it used, so the answer can be checked rather than trusted.</p>
</div></section>
<section class="section"><div class="wrap"><div class="grid-3">{''.join(card_html(i) for i in tools)}</div></div></section>"""
    tools_meta = {
        "title": "Free freelance calculators — rate, quarterly tax, quotes | Tessera Tools",
        "description": "Free browser calculators for freelancers: an hourly and day rate calculator, a 2026 quarterly estimated tax estimator for self-employed filers, and a project quote calculator with deposits.",
        "canonical": canonical_url("tools"),
        "og_image": URL + "/assets/og/tools.png",
        "jsonld": {"@context": "https://schema.org", "@graph": [
            {"@type": "CollectionPage", "name": "Free freelance calculators", "url": URL + "/tools/",
             "description": "Rate, quarterly tax and quote calculators for freelancers."},
            {"@type": "ItemList", "itemListElement": [
                {"@type": "ListItem", "position": n + 1, "name": t["h1"], "url": URL + "/" + t["path"].strip("/") + "/"}
                for n, t in enumerate(tools)]},
        ]},
    }
    write("tools/index.html", render(tools_meta, tools_body, "", "tools"))

    # guides index
    guides_body = f"""<section class="hero"><div class="wrap">
<p class="eyebrow">Guides</p>
<h1>Plain English, with the arithmetic shown.</h1>
<p class="lede">How to set a rate, what the IRS expects each quarter, how to write payment terms that get invoices paid, and which deductions survive an audit. Every figure links back to the source.</p>
</div></section>
<section class="section"><div class="wrap"><ul class="linklist">
{''.join(f'<li><a href="{BASE}/{g["path"].strip("/")}/"><span class="t">{html.escape(g["h1"])}</span><span class="m">{datetime.date.fromisoformat(g.get("date", str(TODAY))):%b %Y}</span></a></li>' for g in guides)}
</ul></div></section>"""
    guides_meta = {
        "title": "Guides for freelancers — rates, quarterly tax, invoices | Tessera Tools",
        "description": "Five guides on the financial mechanics of freelancing: setting an hourly rate, paying quarterly estimated tax, deposits and payment terms, Schedule C deductions, and quoting fixed prices.",
        "canonical": canonical_url("guides"),
        "og_image": URL + "/assets/og/guides.png",
        "jsonld": {"@context": "https://schema.org", "@graph": [
            {"@type": "CollectionPage", "name": "Freelance guides", "url": URL + "/guides/"},
            {"@type": "ItemList", "itemListElement": [
                {"@type": "ListItem", "position": n + 1, "name": g["h1"], "url": URL + "/" + g["path"].strip("/") + "/",
                 "item": {"@type": "Article", "headline": g["h1"], "datePublished": g.get("date")}}
                for n, g in enumerate(guides)]},
        ]},
    }
    write("guides/index.html", render(guides_meta, guides_body, "", "guides"))
    return tools, guides


# ---------------------------------------------------------------- feeds, robots


def build_sitemap(items, extra_paths):
    prio = {"tool": "0.9", "article": "0.7", "page": "0.4"}
    urls = []
    for it in items:
        p = it["path"].strip("/")
        urls.append((URL + "/" + p + "/", it.get("updated", it.get("date", str(TODAY))),
                     prio.get(it["type"], "0.5")))
    for p, pr in extra_paths:
        urls.append((URL + p, str(TODAY), pr))
    seen, rows = set(), []
    for u, d, pr in urls:
        if u in seen:
            continue
        seen.add(u)
        rows.append(f"  <url><loc>{u}</loc><lastmod>{d}</lastmod><changefreq>monthly</changefreq><priority>{pr}</priority></url>")
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(rows) + "\n</urlset>\n"
    write("sitemap.xml", xml)


def build_robots():
    write("robots.txt", f"""User-agent: *
Allow: /

Sitemap: {URL}/sitemap.xml
""")


def build_feed(guides):
    items = ""
    for g in guides[:20]:
        link = URL + "/" + g["path"].strip("/") + "/"
        pub = datetime.datetime.fromisoformat(g.get("date", str(TODAY)) + "T09:00:00+09:00")
        items += f"""  <item>
    <title>{html.escape(g['h1'])}</title>
    <link>{link}</link>
    <guid isPermaLink="true">{link}</guid>
    <pubDate>{pub.strftime('%a, %d %b %Y %H:%M:%S %z')}</pubDate>
    <description>{html.escape(g['description'])}</description>
  </item>
"""
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
<channel>
  <title>{SITE_NAME} — guides</title>
  <link>{URL}/guides/</link>
  <description>Free calculators and plain-English guides for freelancers.</description>
  <language>en-us</language>
  <atom:link href="{URL}/feed.xml" rel="self" type="application/rss+xml"/>
{items}</channel>
</rss>
"""
    write("feed.xml", xml)


def build_404():
    body = f"""<section class="hero"><div class="wrap">
<p class="eyebrow">404</p>
<h1>That page is not here.</h1>
<p class="lede">The link may be old. The three calculators and every guide are one step away.</p>
<div class="hero-actions"><a class="btn primary" href="{BASE}/tools/">Calculators</a><a class="btn" href="{BASE}/guides/">Guides</a></div>
</div></section>"""
    meta = {"title": "Page not found — Tessera Tools", "description": "Page not found.",
            "canonical": URL + "/404.html", "jsonld": {"@context": "https://schema.org", "@type": "WebPage", "name": "404"},
            "og_image": URL + "/assets/og/default.png"}
    write("404.html", render(meta, body, "", ""))


# ---------------------------------------------------------------- assets


def build_favicon():
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24">
<rect width="24" height="24" fill="#FBFAF7"/>
<circle cx="12" cy="12" r="10.4" fill="none" stroke="#16130F" stroke-width="1.4"/>
<path d="M1.6 12h20.8" stroke="#16130F" stroke-width="1.4"/>
<path d="M3.6 12a8.4 8.4 0 0 0 16.8 0z" fill="#B3381D"/>
</svg>
"""
    with open(os.path.join(ASSETS, "favicon.svg"), "w", encoding="utf-8") as f:
        f.write(svg)
    try:
        from PIL import Image, ImageDraw
        img = Image.new("RGB", (180, 180), "#FBFAF7")
        d = ImageDraw.Draw(img)
        d.ellipse([20, 20, 160, 160], outline="#16130F", width=7)
        d.line([14, 90, 166, 90], fill="#16130F", width=7)
        d.pieslice([27, 27, 153, 153], 0, 180, fill="#B3381D")
        d.rectangle([27, 27, 153, 90], fill="#FBFAF7")
        d.line([14, 90, 166, 90], fill="#16130F", width=7)
        img.save(os.path.join(ASSETS, "apple-touch-icon.png"))
    except Exception as e:  # pragma: no cover
        print("icon skipped:", e)


def build_og(items):
    """1200x630 cards, one per page plus a default. Needs Pillow (build-time only)."""
    try:
        from PIL import Image, ImageDraw, ImageFont
    except Exception as e:  # pragma: no cover
        print("OG images skipped:", e)
        return
    fdir = os.path.join(HERE, "build", "fonts")
    serif_path = os.path.join(fdir, "InstrumentSerif-Regular.ttf")
    sans_path = os.path.join(fdir, "InterTight-500.ttf")
    outdir = os.path.join(OUT, "assets", "og")
    os.makedirs(outdir, exist_ok=True)

    def card(title, kicker, fname, sub=""):
        W, H = 1200, 630
        img = Image.new("RGB", (W, H), "#FBFAF7")
        d = ImageDraw.Draw(img)
        d.line([60, 60, 1140, 60], fill="#E5E1D9", width=1)
        d.line([60, 566, 1140, 566], fill="#E5E1D9", width=1)
        d.line([60, 116, 96, 116], fill="#B3381D", width=3)
        f_kick = ImageFont.truetype(sans_path, 21)
        d.text((110, 106), kicker.upper(), font=f_kick, fill="#8B857B")
        size = 82 if len(title) < 34 else (70 if len(title) < 52 else 58)
        f = ImageFont.truetype(serif_path, size)
        words, lines, cur = title.split(), [], ""
        for w in words:
            t = (cur + " " + w).strip()
            if d.textlength(t, font=f) <= 1010:
                cur = t
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
        lines = lines[:4]
        y = 168
        for ln in lines:
            d.text((60, y), ln, font=f, fill="#16130F")
            y += int(size * 1.04)
        if sub:
            f2 = ImageFont.truetype(sans_path, 25)
            d.text((60, 470), sub, font=f2, fill="#565049")
        d.rectangle([60, 594, 68, 616], fill="#B3381D")
        d.text((80, 594), "Tessera Tools", font=ImageFont.truetype(sans_path, 23), fill="#16130F")
        d.text((936, 596), "muk9292.github.io/tessera-tools", font=ImageFont.truetype(sans_path, 19), fill="#8B857B")
        img.save(os.path.join(outdir, fname), optimize=True)

    labels = {"tool": "Free calculator", "article": "Guide", "page": "Tessera Tools"}
    for it in items:
        card(it["h1"], labels.get(it["type"], "Guide"), slugify(it["h1"])[:60] + ".png",
             it.get("og_sub", ""))
    card("Free calculators for freelancers", "Tessera Tools", "home.png", "Rate · quarterly tax · quotes — no signup")
    card("Free freelance calculators", "Calculators", "tools.png", "Rate, tax and quote — arithmetic shown")
    card("Guides for freelancers", "Guides", "guides.png", "Rates, quarterly tax, invoices, deductions")
    card("Tessera Tools", "Tessera Tools", "default.png", "Free calculators for freelancers")


# ---------------------------------------------------------------- main


def main():
    global BASE, URL, OUT
    args = sys.argv[1:]
    if "--base" in args:
        BASE = args[args.index("--base") + 1]
        URL = ORIGIN + BASE
    if "--out" in args:
        OUT = os.path.join(HERE, args[args.index("--out") + 1])
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT, exist_ok=True)
    write(".nojekyll", "")          # serve the files as-is on GitHub Pages

    items = load_content()

    # copy assets
    shutil.copytree(ASSETS, os.path.join(OUT, "assets"))
    build_favicon()
    shutil.copy(os.path.join(ASSETS, "favicon.svg"), os.path.join(OUT, "assets", "favicon.svg"))
    shutil.copy(os.path.join(ASSETS, "apple-touch-icon.png"), os.path.join(OUT, "assets", "apple-touch-icon.png"))
    if os.path.isdir(STATIC):
        shutil.copytree(STATIC, OUT, dirs_exist_ok=True)

    tools = []
    guides = []
    for it in items:
        path = it["path"]
        if it["type"] == "tool":
            build_tool(it, it["_body"], path)
            tools.append(it)
        elif it["type"] == "page":
            build_page(it, it["_body"], path)
        else:
            build_article(it, it["_body"], path, it["type"])
            guides.append(it)

    build_indexes(items)
    build_sitemap(items, [("/", "1.0"), ("/tools/", "0.9"), ("/guides/", "0.9"),
                          ("/about/", "0.5"), ("/privacy/", "0.3"), ("/terms/", "0.3")])
    build_robots()
    build_feed(guides)
    build_404()
    build_og(items)
    print(f"built {len(items)} content pages into {OUT}")
    print("tools:", ", ".join(t["path"] for t in tools))
    print("guides:", ", ".join(g["path"] for g in guides))


if __name__ == "__main__":
    main()
