"""Actualiza la sección del blog del README a partir del sitemap de mgrlajarin.es."""

import html
import re
import urllib.request
from pathlib import Path

SITE = "https://www.mgrlajarin.es"
LIMIT = 5
README = Path("README.md")
START, END = "<!--START_SECTION:blog-->", "<!--END_SECTION:blog-->"


def get(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "profile-readme"})
    with urllib.request.urlopen(req, timeout=30) as res:
        return res.read().decode("utf-8")


def meta(page: str, prop: str) -> str:
    m = re.search(rf'<meta property="{prop}" content="([^"]*)"', page)
    return html.unescape(m.group(1)) if m else ""


posts = []
for url in re.findall(r"<loc>([^<]+/blog/[^<]+)</loc>", get(f"{SITE}/sitemap.xml")):
    page = get(url)
    title = meta(page, "og:title")
    if title:
        posts.append((meta(page, "article:published_time"), title, url))

posts.sort(reverse=True)
lines = "\n".join(f"- [{title}]({url})" for _, title, url in posts[:LIMIT])

text = README.read_text(encoding="utf-8")
new = re.sub(
    rf"{re.escape(START)}.*?{re.escape(END)}",
    f"{START}\n{lines}\n{END}",
    text,
    flags=re.S,
)
if posts and new != text:
    README.write_text(new, encoding="utf-8")
    print(f"Blog actualizado: {len(posts[:LIMIT])} artículos")
else:
    print("Sin cambios")
