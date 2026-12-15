import json
import re
from pathlib import Path
from urllib.parse import quote

from starlette.responses import HTMLResponse


def number(value):
    try:
        return int(float(value))
    except (ValueError, OverflowError):
        return 0


def read_books(folder, covers):
    for path in folder.glob("*.md"):
        with path.open(encoding="utf-8-sig") as note:
            if note.readline().strip() != "---":
                continue
            fields = {}
            for line in note:
                if line.strip() == "---":
                    break
                key, _, value = line.partition(":")
                fields[key] = value.strip().strip('"')
        if not fields.get("title"):
            continue
        finished = fields.get("date_finished", "")
        if not re.match(r"^\d{4}-\d{2}", finished):
            finished = fields.get("month_finished", "")
        year = number(fields.get("year_finished", "")) or number(finished[:4])
        cover = Path(fields.get("cover", "")).name
        yield dict(title=fields["title"], author=fields.get("author", ""),
                   year=str(year) if year else "Undated", finished=finished,
                   published=number(fields.get("year_published", "")),
                   rating=number(fields.get("rating", "")),
                   pages=number(fields.get("pages", "")),
                   cover="/covers/" + quote(cover) if cover and (covers / cover).is_file() else "",
                   edit="/edit/" + quote(path.stem))


def shelf_page(folder, covers):
    template = Path(__file__).with_suffix(".html").read_text(encoding="utf8")
    data = json.dumps(list(read_books(folder, covers))).replace("<", r"\u003c")
    return HTMLResponse(template.replace("__BOOKS__", data), headers={"Cache-Control": "no-store"})
