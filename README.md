# Tools.MSPortals.io

[**tools.msportals.io**](https://tools.msportals.io/) is a searchable list of more than 2,000 free tools for people who look after Microsoft 365, Entra, Intune, Azure, Windows and other Microsoft products. The tools come from the community and from Microsoft, and each one is labelled with the access it needs.

It's part of [MSPortals.io](https://msportals.io/), which lists Microsoft's own portals. Neither site is owned or endorsed by Microsoft.

## Using the list

- **Search and filter** on the [main page](https://tools.msportals.io/) by product, type of tool, access needed, who made it and price. The address updates as you go, so you can share a search, such as [Intune PowerShell tools](https://tools.msportals.io/?product=intune&type=powershell).
- **Browse one product** from the [product pages](https://tools.msportals.io/products/).
- **Check the labels** before you use a tool. The [FAQ](https://tools.msportals.io/faq.html#labels) explains what they mean.

The labels come from each tool's public pages and code, and most tools haven't been installed or signed in to. Being listed isn't an endorsement, so check a tool yourself before you give it data or access.

## Suggestions and feedback

- [Suggest a tool](https://github.com/adamfowlerit/tools.msportals.io/issues/new?template=suggest-tool.yml). Your own is fine, just say that it's yours.
- [Question a listed tool](https://github.com/adamfowlerit/tools.msportals.io/issues/new?template=query-listing.yml) if the link is broken, a label is wrong, it isn't free any more or it looks unsafe. Use this one too if it's your tool and you want it changed or removed.
- [Give feedback](https://github.com/adamfowlerit/tools.msportals.io/issues/new?template=feedback.yml) about the site itself.

The [FAQ](https://tools.msportals.io/faq.html) has the full rules for what gets listed. In short, a tool has to be free, work, be useful to a Microsoft admin and say what it does. Trials, attack tools, licence bypasses and one-off scripts aren't listed.

For a missing or wrong Microsoft portal, use the [MSPortals.io repo](https://github.com/adamfowlerit/msportals.io/issues) instead.

## Using the data

The list is also published in formats that scripts and AI apps can read:

| File | What's in it |
| --- | --- |
| [tools.json](https://tools.msportals.io/tools.json) | Every tool, with its maker, access, products and source code link |
| [tools.txt](https://tools.msportals.io/tools.txt) | Every tool, one per line |
| [lists/](lists) | The same text format, with one file for each product |
| [llms.txt](https://tools.msportals.io/llms.txt) | A short index of the lists for AI apps |

For example, in PowerShell:

```powershell
$list = Invoke-RestMethod https://tools.msportals.io/tools.json
$list.tools | Where-Object products -contains 'Intune' | Select-Object name, url, access
```

## How the site works

It's a static site on GitHub Pages, with no framework and nothing to install.

| Path | What it does |
| --- | --- |
| `index.html` | The main page. The tools are JSON on the single line that starts `const tools =` |
| `faq.html`, `style.css` | The FAQ, and the styles for every page |
| `.github/scripts/build_lists.py` | Builds the data files, product pages and sitemap from `index.html` |
| `.github/scripts/check_links.py` | Checks every listed link |

Two GitHub Actions workflows look after it:

- **Update tool lists** runs when the tools in `index.html` change, and commits the rebuilt files.
- **Weekly link check** requests every link once a week and puts any dead ones in an issue.

Don't edit `tools.json`, `tools.txt`, `llms.txt`, `sitemap.xml`, `lists/` or `products/` by hand, because the next build overwrites them.

To run the site on your own computer, you need Python 3 (the workflows use 3.12):

```shell
git clone https://github.com/adamfowlerit/tools.msportals.io.git
cd tools.msportals.io
python -m http.server
```

Then open <http://localhost:8000>. To rebuild the generated files after changing a tool, run `python .github/scripts/build_lists.py`.

## Licence

The site's code and the list itself are under the [MIT License](LICENSE). You can use, change and share them, including at work, as long as you keep the copyright and licence notice.

That doesn't cover the tools on the list. Each one belongs to its maker and has its own licence and terms, so check those before you use it. Product names and trademarks belong to their owners.

Set up and owned by [Adam Fowler](https://adamfowlerit.com).
