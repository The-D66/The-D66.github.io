"""Keep old MkDocs article URLs working on GitHub Pages."""
from pathlib import Path
from urllib.parse import quote
from convert import LEGACY, slug

for old, name in LEGACY.items():
    path = Path("dist/posts") / slug(name)
    if not (path / "index.html").exists():
        continue
    dest = Path("dist") / old
    dest.mkdir(exist_ok=True, parents=True)
    url = "/posts/" + quote(slug(name)) + "/"
    (dest / "index.html").write_text(
        f'<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0;url={url}">'
        f'<link rel="canonical" href="{url}"><a href="{url}">查看文章</a>'
    )
