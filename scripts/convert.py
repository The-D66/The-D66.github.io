"""Prepare only shared Enveloppe posts, without writing to the input tree."""
from datetime import date
from pathlib import Path
from urllib.parse import quote, unquote
import json
import re
import shutil

import yaml

POSTS = Path("content/posts")
OUTPUT = Path("src/content/posts")
MEDIA = Path("public/media")
LEGACY = json.loads(Path("scripts/legacy.json").read_text())
PREFIX = re.compile(r"^(\d{4}-\d{2}-\d{2})[-_ ]+")


def values(value):
    items = value if isinstance(value, list) else [value]
    return [str(x).strip() for x in items if x is not None and str(x).strip()]


def metadata(data, stem):
    name = str(data.get("file_name") or stem).removesuffix(".md")
    prefix = PREFIX.match(name)
    published = data.get("published") or (prefix and prefix[1]) or data.get("created")
    categories = list(dict.fromkeys(values(data.get("category"))))
    tags = dict.fromkeys(values(data.get("tags")) + categories[1:])
    result = {
        "title": str(data.get("title") or PREFIX.sub("", name)),
        "published": date.fromisoformat(str(published)[:10]),
        "category": categories[0] if categories else "",
        "tags": list(tags),
        "description": str(data.get("description") or ""),
    }
    if data.get("updated"):
        result["updated"] = date.fromisoformat(str(data["updated"])[:10])
    return result


def slug(stem):
    return re.sub(r"[^\w-]+", "-", stem.lower()).strip("-")


def read_post(path):
    raw = path.read_text(encoding="utf-8-sig")
    if not raw.startswith("---\n"):
        return
    front, body = re.split(r"^---[ \t]*$", raw[4:], maxsplit=1, flags=re.M)
    data = yaml.safe_load(front) or {}
    if data.get("share") is True and not data.get("draft"):
        return data, body


def asset(target):
    if target.startswith(("https://", "http://")):
        return target
    name = Path(unquote(target)).name
    source = Path("content/assets") / name
    if source.is_symlink() or not source.is_file():
        raise ValueError(f"Missing attachment: {name}")
    shutil.copyfile(source, MEDIA / name)
    return "/media/" + quote(name)


def convert(body, links):
    def card(match):
        url = re.search(r"^url: *(https?://\S+)", match[1], re.M)
        title = re.search(r"^title: *(.+)", match[1], re.M)
        if not url:
            return match[0]
        label = title[1].strip('"') if title else url[1]
        return f"[{label}]({url[1]})"

    body = re.sub(r"^```cardlink\n(.*?)^```[ \t]*$", card, body, flags=re.M | re.S)

    def resolve(target, label, embed):
        path, _, anchor = target.partition("#")
        name = Path(unquote(path)).name.removesuffix(".md")
        if not path or re.match(r"^\w+:", path):
            return None
        if name in links:
            url = "/posts/" + quote(links[name]) + "/"
            if anchor:
                url += "#" + quote(unquote(anchor).lower().replace(" ", "-"))
            return f"[{label or name}]({url})"
        if (Path("content/assets") / name).is_file() or (embed and Path(name).suffix):
            return f"{'!' if embed else ''}[{label or name}]({asset(path)})"
        return label or name

    def wiki(m):
        target, _, label = m[2].partition("|")
        return resolve(target, label, m[1]) or m[0]

    def markdown(m):
        target = m[3].strip("<>")
        if target.startswith(("/media/", "/posts/")):
            return m[0]
        if not m[1] and not re.search(r"\.md($|#)", target) and "/assets/" not in target:
            return m[0]
        return resolve(target, m[2], m[1]) or m[0]

    parts = re.split(r"(^```.*?^```[ \t]*$|^~~~.*?^~~~[ \t]*$|`[^`\n]*`)", body, flags=re.M | re.S)
    for i in range(0, len(parts), 2):
        text = re.sub(r"(!?)\[([^\]\n]*)\]\(([^)\n]+)\)", markdown, parts[i])
        parts[i] = re.sub(r"(!?)\[\[([^\]\n]+)\]\]", wiki, text)
    return "".join(parts)


def main():
    for folder in (OUTPUT, MEDIA):
        if folder.exists():
            shutil.rmtree(folder)
        folder.mkdir(parents=True)
    posts = {}
    links = {}
    for path in sorted(POSTS.rglob("*.md")):
        post = read_post(path)
        if not post:
            continue
        key = slug(path.stem)
        if not key or key in posts:
            raise ValueError(f"Duplicate or empty URL: {path}")
        data, body = post
        info = metadata(data, path.stem)
        if data.get("image"):
            info["image"] = asset(str(data["image"]).strip("![]"))
        posts[key] = info, body
        links[path.stem] = links[info["title"]] = key
    if not posts:
        raise ValueError("No published posts found")
    for old, name in LEGACY.items():
        if name in links:
            links[Path(old).name] = links[name]
    for key, (info, body) in posts.items():
        text = convert(body, links)
        first = re.search(r"!\[[^\]]*\]\((/media/[^)]+)\)", text)
        if first and not info.get("image"):
            info["image"] = first[1]
        if not info["description"]:
            plain = re.sub(r"```.*?```|!\[.*?\]\(.*?\)", "", text, flags=re.S)
            plain = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", plain)
            info["description"] = " ".join(plain.replace("#", "").replace("*", "").split())[:105]
        header = yaml.safe_dump(info, allow_unicode=True, sort_keys=False)
        (OUTPUT / f"{key}.md").write_text(f"---\n{header}---\n{text}")
    print(f"Converted {len(posts)} posts")


if __name__ == "__main__":
    main()
