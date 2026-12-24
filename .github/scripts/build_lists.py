"""Write the tool list as JSON and plain text, plus llms.txt, from the data in index.html.

Usage: python .github/scripts/build_lists.py
"""
import json
import pathlib
import re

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
slug = {p: re.sub(r"[^a-z0-9]+", "-", p.lower()) + ".txt" for p in products}

for old in pathlib.Path("lists").glob("*.txt"):
    if old.name not in slug.values():
        old.unlink()
for p, rows in products.items():
    write(f"lists/{slug[p]}", text(f"{p} tools", rows))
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
    f"- [{p}]({SITE}lists/{slug[p]}): {len(products[p])} tools" for p in sorted(products, key=lambda p: (-len(products[p]), p)))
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
print(f"{len(tools)} tools, {len(products)} products")
