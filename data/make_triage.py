"""Build a private Markdown compatibility table from local records."""
import argparse
import html
import json
from pathlib import Path
import sys


LOCAL_VERDICTS = {"works": "Tested locally", "broken": "Failed locally"}


def bucket(entry, rating, result):
    if entry.get("type", "game") not in ("game", "demo"):
        return "Tools or DLC"
    if verdict := LOCAL_VERDICTS.get(result.get("status")):
        return verdict
    if entry.get("platforms", {}).get("mac") is True:
        return "Mac version listed"
    if rating.get("rating") in ("Unplayable", "Does not run", "Broken"):
        return "Reported issues"
    if rating.get("tweaks"):
        return "Requires setup"
    if rating.get("rating") in ("Runs great", "Runs well", "Runs"):
        return "Reported working"
    return "Untested"


def cell(value):
    text = html.escape(" ".join(str(value).split()))
    for c in "\\|`*_[]":
        text = text.replace(c, "\\" + c)
    return text


def render(catalog, ratings, results):
    rows = []
    for key, item in catalog.items():
        rating, result = ratings.get(key, {}), results.get(key, {})
        name = item.get("name") or "Unknown title"
        label = bucket(item, rating, result)
        # A published rating may describe a different test or renderer.
        if result.get("status") in LOCAL_VERDICTS:
            rating = {}
        renderer = result.get("renderer") or rating.get("renderer") or "—"
        note = result.get("note") or rating.get("note") or "—"
        rows.append((label, name, renderer, note))
    lines = ["# Game library", "", "| Status | Title | Renderer | Notes |", "| :--- | :--- | :--- | :--- |"]
    for row in sorted(rows, key=lambda x: (x[0], x[1].casefold())):
        lines.append("| " + " | ".join(map(cell, row)) + " |")
    return "\n".join(lines)


def read(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or any(not isinstance(item, dict) for item in data.values()):
        raise ValueError("Expected a dictionary of records")
    return data


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory", type=Path, help="Folder containing catalog.json and optional ratings.json and results.json")
    args = p.parse_args()
    try:
        items = []
        for name in ("catalog", "ratings", "results"):
            source = args.directory / (name + ".json")
            items.append(read(source) if name == "catalog" or source.is_file() else {})
        print(render(*items))
    except (OSError, ValueError, AttributeError, TypeError):
        sys.exit("Check the local catalog and optional results and ratings.")
