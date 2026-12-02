"""Publishes the guides whose date has come: their pages, the guide list, translations and the sitemap.

Translations of queued guides wait in i18n/queue/<lang>.json and move into i18n/<lang>.json on the day their
texts appear on the site. Run daily by .github/workflows/publish.yml; prints the new URLs, one per line.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
I18N = ROOT / "i18n"


def run(*args):
    subprocess.run([sys.executable, *args], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)


def sitemap():
    path = ROOT / "public" / "sitemap.xml"
    return set(re.findall(r"<loc>([^<]+)</loc>", path.read_text())) if path.exists() else set()


before = sitemap()
run("tools/pages.py")
run("tools/i18n.py", "extract")
source = json.loads((I18N / "source.json").read_text())
for queue in sorted((I18N / "queue").glob("*.json")):
    table_path = I18N / queue.name
    table, waiting = json.loads(table_path.read_text()), json.loads(queue.read_text())
    moved = [k for k in source if k not in table and k in waiting]
    if not moved:
        continue
    for k in moved:
        table[k] = waiting.pop(k)
    table_path.write_text(json.dumps(table, ensure_ascii=False, indent=1) + "\n")
    queue.write_text(json.dumps(waiting, ensure_ascii=False, indent=1) + "\n")
run("tools/i18n.py", "build")
print("\n".join(sorted(sitemap() - before)))
