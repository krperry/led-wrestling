"""Makes assets/help.html from README.md and ACCESSIBILITY.md.

    uv run make_help.py

It knows only the Markdown those two files use: headings, paragraphs, lists,
tables, indented code, bold, code and links. A test checks that the page is up
to date.
"""
import html
import re
from pathlib import Path

ROOT = Path(__file__).parent
STOP = "## Opening announcement"           # the rest is for programmers
STYLE = """:root { color-scheme: light dark; }
body { max-width: 44rem; margin: 0 auto; padding: 1.5rem;
       font: 1.125rem/1.6 Arial, Helvetica, sans-serif; }
h1, h2, h3 { line-height: 1.2; }
h2 { margin-top: 2.2rem; }
table { border-collapse: collapse; width: 100%; margin: 1rem 0; }
th, td { border: 1px solid; padding: .45rem .7rem; text-align: left;
         vertical-align: top; }
li { margin: .4rem 0; }"""


def name(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def inline(text: str) -> str:
    text = html.escape(text, quote=False)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)

    def link(match):
        words, target = match[1], match[2]
        if target == "ACCESSIBILITY.md":
            return f'<a href="#by-ear">{words}</a>'
        return (f'<a href="{target}">{words}</a>'
                if target.startswith("http") else words)
    return re.sub(r"\[([^]]+)\]\(([^)]+)\)", link, text)


def row(line: str, tag: str) -> str:
    cells = [inline(cell.strip()) for cell in line.strip("|").split("|")]
    if tag == "th":
        return "<tr>" + "".join(f'<th scope="col">{c}</th>'
                                for c in cells) + "</tr>"
    return (f'<tr><th scope="row">{cells[0]}</th>'
            + "".join(f"<td>{c}</td>" for c in cells[1:]) + "</tr>")


def render(text: str) -> str:
    out = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = block.split("\n")
        first = lines[0]
        if first.startswith("#"):
            level = len(first) - len(first.lstrip("#"))
            words = first.lstrip("# ")
            out.append(f'<h{level} id="{name(words)}">{inline(words)}'
                       f"</h{level}>")
        elif first.startswith("    "):
            code = html.escape("\n".join(line[4:] for line in lines))
            out.append(f"<pre><code>{code}</code></pre>")
        elif first.startswith("|"):
            out.append("<table><thead>" + row(first, "th")
                       + "</thead><tbody>"
                       + "\n".join(row(line, "td") for line in lines[2:])
                       + "</tbody></table>")
        elif re.match(r"- |\d+\. ", first):
            tag = "ul" if first.startswith("- ") else "ol"
            items: list[str] = []
            for line in lines:
                start = re.match(r"- |\d+\. ", line)
                if start:
                    items.append(line[start.end():])
                else:
                    items[-1] += " " + line.strip()
            out.append(f"<{tag}>" + "\n".join(
                f"<li>{inline(item)}</li>" for item in items) + f"</{tag}>")
        else:
            out.append(f"<p>{inline(' '.join(lines))}</p>")
    return "\n".join(out)


def build() -> str:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    ear = (ROOT / "ACCESSIBILITY.md").read_text(encoding="utf-8")
    title = readme.split("\n")[0].lstrip("# ")
    body = readme.split("\n", 1)[1].split(STOP)[0]
    ear = ear.replace("\n## ", "\n### ").replace("# ", "## ", 1)
    by_ear = re.sub('<h2 id="[^"]*"', '<h2 id="by-ear"', render(ear),
                    count=1)
    text = render(body) + "\n" + by_ear
    heads = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', text)
    contents = "\n".join(f'<li><a href="#{key}">{words}</a></li>'
                         for key, words in heads)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width">
<title>{title} help</title>
<style>
{STYLE}
</style>
</head>
<body>
<main>
<h1>{title} help</h1>
<nav aria-labelledby="contents">
<h2 id="contents">On this page</h2>
<ul>
{contents}
</ul>
</nav>
{text}
</main>
</body>
</html>
"""


if __name__ == "__main__":
    page = ROOT / "assets" / "help.html"
    page.write_text(build(), encoding="utf-8", newline="\n")
    print(page)
