"""Make the website from the pages in wiki/.

    pip install --require-hashes -r website/requirements.txt
    python website/build.py

The result is in website/build/site. The pages in wiki/ stay as they are, so that they also
read well on GitHub. What a website needs differently is changed in a copy:

- the menu comes from the lists in wiki/README.md, which becomes the home page
- the line with the way back at the top is left out, because the website has its own
- pictures come along, and links to files outside wiki/ go to GitHub
"""
import json
import posixpath
import re
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
WIKI = ROOT / "wiki"
STATIC = ROOT / "src" / "static"
BUILD = HERE / "build"
PAGES = BUILD / "pages"
GITHUB = "https://github.com/A7SAB/whats-in-the-box/blob/main/"
LINK = re.compile(r"(\]\()([^)#\s]+)")
FONTS = [f"barlow-latin-{weight}-normal.woff2" for weight in (400, 600, 700)]


def menu():
    """[(section, [(title, file)])] from the lists on the first page. A page that isn't in them is a mistake."""
    sections, listed = [], {"README.md"}
    for line in (WIKI / "README.md").read_text(encoding="utf-8").splitlines():
        if heading := re.fullmatch(r"## (.+)", line):
            sections.append((heading[1], []))
        elif page := re.match(r"- \[(.+?)\]\(([^)]+\.md)\)", line):
            sections[-1][1].append((page[1], page[2]))
            listed.add(page[2])
    sections = [(title, pages) for title, pages in sections if pages]
    forgotten = {p.relative_to(WIKI).as_posix() for p in WIKI.rglob("*.md")} - listed - {"words.md"}
    if forgotten:
        raise SystemExit(f"Not in the lists of wiki/README.md: {', '.join(sorted(forgotten))}")
    return sections


def nav(sections):
    entries = [{"Home": "index.md"}, *({title: [{name: file} for name, file in pages]} for title, pages in sections),
               {"Words": "words.md"}]

    def toml(value):
        if isinstance(value, list):
            return f"[{', '.join(toml(v) for v in value)}]"
        if isinstance(value, dict):
            return f"{{ {', '.join(f'{json.dumps(k)} = {toml(v)}' for k, v in value.items())} }}"
        return json.dumps(value, ensure_ascii=False)

    return toml(entries)


def for_the_website(text, page):
    """The text of a page, with every link changed to where that file is on the website."""
    folder = posixpath.dirname(page)

    def moved(match):
        target = match[2]
        if ":" in target:
            return match[0]
        path = posixpath.normpath(posixpath.join("wiki", folder, unquote(target)))
        if not (ROOT / path).exists():
            raise SystemExit(f"wiki/{page}: the link to {target} leads nowhere")
        if path.startswith("docs/images/"):
            new = posixpath.relpath(f"images/{posixpath.basename(path)}", folder or ".")
        elif path == "wiki/README.md":
            new = posixpath.relpath("index.md", folder or ".")
        elif path.startswith("wiki/"):
            new = target
        else:
            new = GITHUB + path
        return match[1] + new

    text = re.sub(r"^\[Wiki\]\([^)]*README\.md\).*\n\n", "", text, count=1, flags=re.MULTILINE)
    return LINK.sub(moved, text)


def main():
    shutil.rmtree(BUILD, ignore_errors=True)
    for path in WIKI.rglob("*.md"):
        page = path.relative_to(WIKI).as_posix()
        target = PAGES / ("index.md" if page == "README.md" else page)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(for_the_website(path.read_text(encoding="utf-8"), page), encoding="utf-8")
    shutil.copytree(ROOT / "docs" / "images", PAGES / "images")
    shutil.copytree(HERE / "theme", PAGES / "theme")
    for name in ("logo.svg", "favicon.svg", *(f"fonts/{font}" for font in FONTS)):
        shutil.copy(STATIC / name, PAGES / "theme")
    shutil.copy(ROOT / "licenses" / "font-barlow.txt", PAGES / "theme")
    config = (HERE / "zensical.toml").read_text(encoding="utf-8").replace("nav = []", f"nav = {nav(menu())}")
    (BUILD / "zensical.toml").write_text(config, encoding="utf-8")
    subprocess.run([sys.executable, "-m", "zensical", "build", "--clean", "--strict"], cwd=BUILD, check=True)


if __name__ == "__main__":
    main()
