"""Write the tool list as JSON and plain text, a page for each product, llms.txt and the sitemap, from the data in index.html.

Usage: python .github/scripts/build_lists.py
"""
import json
import pathlib
import re
from html import escape
from urllib.parse import urlsplit

SITE = "https://tools.msportals.io/"
html = pathlib.Path("index.html").read_text(encoding="utf-8")
tools = json.loads(re.search(r"const tools = (\[.*?\]);\r?\n", html, re.S).group(1))
access = dict(re.findall(r'\b(\w):"([^"]*)"', re.search(r"const ACCESS = \{(.*?)\}", html).group(1)))


def entry(t):
    """One tool, with readable names and only the fields that say something."""
    e = {
        "name": t["n"],
        "url": t["u"],
        "description": t["d"],
        "products": t["t"],
        "type": t["k"],
        "access": access[t["a"]],
        "madeBy": [c[0] for c in t["c"]],
        "madeByMicrosoft": t["m"],
        "canChangeTenant": t["w"],
        "includes": t.get("i"),
        "freeTier": t["f"],
        "notes": " ".join(n.rstrip(".") + "." for n in (t["x"], t.get("tx")) if n),
        "sourceCode": t["s"],
    }
    return {k: v for k, v in e.items() if v not in (None, "", [])}


def line(t):
    parts = [t["n"], t["u"], t["d"], t["k"], access[t["a"]]]
    if t["w"]:
        parts.append("Can change your tenant")
    if t["f"]:
        parts.append("Free tier: " + t["f"])
    if t.get("i"):
        parts.append("Includes: " + ", ".join(t["i"]))
    return "- " + " | ".join(parts)


def text(title, rows):
    return (
        f"# {title}\n\n"
        f"{len(rows)} free tools, from {SITE} (a community list, not run by Microsoft).\n"
        "Each line is: name | address | what it does | type | access it needs | other notes.\n"
        "Nobody has signed in to these tools to confirm the access labels, so check what a tool asks for before approving it.\n\n"
        + "\n".join(map(line, rows)) + "\n"
    )


def write(path, content):
    path = pathlib.Path(path)
    path.parent.mkdir(exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")


products = {}
for t in tools:
    for p in t["t"]:
        products.setdefault(p, []).append(t)
slug = {p: re.sub(r"[^a-z0-9]+", "-", p.lower()) for p in products}
by_size = sorted(products, key=lambda p: (-len(products[p]), p))

for old in [*pathlib.Path("lists").glob("*.txt"), *pathlib.Path("products").glob("*.html")]:
    if old.stem not in slug.values():
        old.unlink()
for p, rows in products.items():
    write(f"lists/{slug[p]}.txt", text(f"{p} tools", rows))
write("tools.txt", text("Community tools for Microsoft admins", tools))
write("tools.json", json.dumps({
    "name": "Community tools for Microsoft admins",
    "description": "Free tools from the community and from Microsoft. A community list, not run by Microsoft.",
    "source": SITE,
    "help": "Access labels come from public pages and code, not from signing in. "
            "canChangeTenant means the tool can change or delete things in a Microsoft tenant. "
            "includes names the tools inside a bundle.",
    "count": len(tools),
    "tools": [entry(t) for t in tools],
}, ensure_ascii=False, indent=0) + "\n")

by_product = "\n".join(
    f"- [{p}]({SITE}lists/{slug[p]}.txt): {len(products[p])} tools" for p in by_size)
write("llms.txt", f"""# Community tools for Microsoft admins

> {len(tools)} free tools for people who run Microsoft 365, Entra, Intune, Azure, Windows and related products, from the community and from Microsoft. A community list, not run by Microsoft.

Use it to find a free tool for a Microsoft admin job. Each entry says what the tool does and what access it needs. The lists are rebuilt whenever the site changes. The full lists are large, so start with one product if you can.

## Tools by product

{by_product}

## Full list

- [All tools as text]({SITE}tools.txt): one tool per line
- [All tools as JSON]({SITE}tools.json): the same tools, plus who makes them and links to source code

## About

- [FAQ]({SITE}faq.html): what a tool needs to be listed, and how to suggest or question one
- [MSPortals.io](https://msportals.io/llms.txt): a directory of Microsoft portals
""")

# --- Product pages: plain HTML that needs no script, so search engines and links can use them ---
stylesheet = re.search(r'href="(style\.css[^"]*)"', html).group(1)
analytics = re.search(r"<!-- Google Analytics -->.*?gtag\('config'.*?</script>\r?\n", html, re.S).group(0).replace("\r\n", "\n")
SUGGEST = "https://github.com/adamfowlerit/tools.msportals.io/issues/new?template=suggest-tool.yml"
FEEDBACK = "https://github.com/adamfowlerit/tools.msportals.io/issues/new?template=feedback.yml"


def link(url, label):
    return f'<a href="{escape(url)}" target="_blank" rel="noopener noreferrer">{escape(label)}</a>'


def card(t):
    """The same card that index.html draws."""
    by = "by " + " &amp; ".join(link(url, name) if url else escape(name) for name, url in t["c"]) if t["c"] else "Creator not listed here"
    out = [
        f'<div class="card"><h2>{link(t["u"], t["n"])}</h2>',
        f'<div class="by">{by}</div>',
        f'<div class="host">{escape(re.sub("^www[.]", "", urlsplit(t["u"]).hostname))}</div>',
        f'<p>{escape(t["d"])}</p>',
    ]
    if t.get("i"):
        attributes = 'class="bundle long" tabindex="0"' if len(t["i"]) > 80 else 'class="bundle"'
        out.append(f'<div {attributes}><b>{len(t["i"])} tools inside: </b>{escape(", ".join(t["i"]))}</div>')
    labels = ['<span class="writes">Can write to your tenant</span>'] if t["w"] else []
    labels += [f'<span class="access a-{t["a"]}">{escape(access[t["a"]])}</span>', f'<span class="tag">{escape(t["k"])}</span>']
    if t["m"]:
        labels.append('<span class="tag">Made by Microsoft</span>')
    if t["f"]:
        labels.append('<span class="flag">Free tier</span>')
    out.append(f'<div class="labels">{"".join(labels)}</div>')
    notes = [t["f"], t["x"], t.get("tx"), t.get("b") and "Evidence: " + t["b"].lower()]
    out += [f'<span class="basis">{escape(n)}</span>' for n in notes if n]
    if t["s"]:
        out.append(f'<div class="basis">{link(t["s"], "Source code")}</div>')
    tags = t["t"] + (["Bundles"] if t.get("i") else [])
    out.append(f'<div class="tags">{"".join(f"""<span class="tag">{escape(x)}</span>""" for x in tags)}</div></div>')
    return "".join(out)


def page(path, title, description, sub, body, current=False):
    """A page in products/, in the same shell as the FAQ page."""
    here = ' aria-current="page"' if current else ""
    write(path, f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} - Tools.MSPortals.io</title>
<meta name="description" content="{escape(description)}">
<link rel="canonical" href="{SITE}{path.removesuffix("index.html")}">
<link rel="stylesheet" href="../{stylesheet}">
<link rel="describedby" type="text/plain" href="/llms.txt" title="Tool lists for AI apps">
{analytics}</head>
<body>
<header><div class="wrap">
  <h1>{escape(title)}</h1>
  <p class="sub">{sub}</p>
  <nav><a href="../">Tools</a> <a href="../faq.html">FAQ</a> <a href="{SUGGEST}">Suggest a tool</a> <a href="{FEEDBACK}">Feedback</a> <a href="https://msportals.io/">MSPortals.io</a> <a href="https://github.com/adamfowlerit/tools.msportals.io">GitHub</a></nav>
</div></header>
<div class="wrap">
{body}
  <footer>Listing a tool is not an endorsement. These tools are run by other people: check what you paste or grant before using one.<br>
  <a href="https://msportals.io/">MSPortals.io</a> &middot; <a href="./"{here}>Products</a> &middot; <a href="../faq.html">FAQ</a> &middot; <a href="{SUGGEST}">Suggest a tool</a><br>
  Using an AI assistant? <a href="../llms.txt">Tool lists for AI</a></footer>
</div>
</body>
</html>
""")


def pills(current=None):
    here = ' aria-current="page"'
    links = "".join(
        f'<a class="chip" href="{slug[p]}.html"{here if p == current else ""}>{escape(p)}<span>{len(products[p])}</span></a>'
        for p in by_size)
    return f'  <div class="products" role="group" aria-label="Product">{links}</div>'


BANNER = ("""  <div class="banner"><b>Before you use one:</b> check what it asks for before you approve it, and don't paste real secrets. """
          """Our labels come from public pages and code, not from signing in. <a href="../faq.html#labels">What the labels mean</a></div>""")
for p, rows in products.items():
    page(
        f"products/{slug[p]}.html",
        f"Free {p} tools",
        f"{len(rows)} free {p} tools for Microsoft admins, from the community and from Microsoft, with labels showing what access each one wants.",
        f'{len(rows)} tools, A to Z. <a href="../?product={slug[p]}">Search and filter them on the main list</a>.',
        "\n".join([BANNER, pills(p), '  <div id="list">', *map(card, rows), "  </div>"]),
    )
page(
    "products/index.html",
    "Free tools by product",
    f"{len(tools)} free tools for Microsoft admins, sorted by product: {', '.join(by_size[:8])} and more.",
    f'Pick a product to see its tools, or <a href="../">search all {len(tools)}</a>.',
    pills(),
    current=True,
)

urls = ["", "faq.html", "products/", *sorted(f"products/{s}.html" for s in slug.values())]
write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
      + "".join(f"  <url><loc>{SITE}{u}</loc></url>\n" for u in urls) + "</urlset>\n")
print(f"{len(tools)} tools, {len(products)} products")
