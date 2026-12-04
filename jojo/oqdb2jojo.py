#!/usr/bin/env python3
"""Convert OpenQuizzDB quizzes into Jojo series in the Markdown format of FORMAT.md.

Usage: oqdb2jojo.py OQDB_DATA_DIR OUT_DIR

OQDB_DATA_DIR is the data folder of a copy of OpenQuizzDB (for example
https://github.com/Zeuh/OpenQuizzDB): one openquizzdb_N.csv and .txt per quiz.
Each quiz becomes OUT_DIR/NNN-title.md. Only the French questions are kept.

Every OpenQuizzDB question has 4 answers. It goes to an appliance whose answer
length limit fits all 4 answers; among those, the one with the fewest questions so
far, so the series spreads over several appliances. Questions that fit nowhere,
that are too long, or that use characters the game cannot draw are left out.

OpenQuizzDB is published under CC BY-SA: the generated files keep the source,
the author and the licence in their header.
"""

import csv
import glob
import os
import re
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from md2jojo import readable  # noqa: E402

LEVELS = ("Débutant", "Confirmé", "Expert")
LANGS = ("fr", "en", "de", "es", "it", "nl")
MAX_QUESTION = 180

# Appliance, maximum answer length (FORMAT.md). The clock only takes numbers.
APPLIANCES = [
    ("Horloge", 4),
    ("Machine à laver", 9),
    ("Platine disque", 10),
    ("Théière", 14),
    ("Grille-pain", 17),
    ("Radio", 90),
]


def drawable(text):
    """True when every character exists in Windows-1252 and is not the euro sign."""
    try:
        text.encode("cp1252")
    except UnicodeEncodeError:
        return False
    return "€" not in text


def clean(text):
    text = unicodedata.normalize("NFC", text)
    text = text.replace(" ", " ").replace(" ", " ")
    return readable(re.sub(r"\s+", " ", text).strip())


def read_header(txt_path):
    title, author = None, None
    with open(txt_path, encoding="utf-8", errors="replace") as f:
        for line in f:
            m = re.match(r"\*\*\s+Quizz\s*:\s*(.+)", line)
            if m:
                title = clean(m.group(1))
            m = re.match(r"\*\*\s+Rédacteur\s*:\s*(.+)", line)
            if m:
                author = clean(m.group(1))
            if line.startswith("- - -") or line.startswith("["):
                break
    return title, author


def read_questions(csv_path):
    """French questions as (question, good answer, [answers])."""
    out = []
    with open(csv_path, encoding="utf-8", errors="replace") as f:
        for line in f:
            fields = line.rstrip("\r\n").split(";")
            if len(fields) < 8:
                continue
            if fields[1] in LANGS:
                if fields[1] != "fr":
                    continue
                fields = [fields[0]] + fields[2:]
            # id; question; good; wrong; wrong; wrong; level; ...
            # A ';' inside the question shifts the fields: the level check catches it.
            if fields[6] not in LEVELS:
                continue
            question = clean(fields[1])
            answers = [clean(a) for a in fields[2:6]]
            out.append((question, answers[0], answers))
    return out


def appliance_for(answers, counts):
    numeric = all(re.fullmatch(r"\d{1,4}", a) for a in answers)
    longest = max(len(a) for a in answers)
    fits = []
    for name, limit in APPLIANCES:
        if name == "Horloge" and not numeric:
            continue
        if longest <= limit:
            fits.append(name)
    if not fits:
        return None
    if numeric and "Horloge" in fits:
        return "Horloge"
    return min(fits, key=lambda n: counts[n])


def slug(text):
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:40]


def convert(csv_path, out_dir):
    num = int(re.search(r"openquizzdb_(\d+)\.csv$", csv_path).group(1))
    title, author = read_header(csv_path[:-4] + ".txt")
    if not title:
        return None
    sections = {name: [] for name, _ in APPLIANCES}
    counts = {name: 0 for name, _ in APPLIANCES}
    skipped = 0
    for question, good, answers in read_questions(csv_path):
        if (len(question) > MAX_QUESTION or len(set(answers)) < 4 or not question or not all(answers)
                or not all(drawable(t) for t in [question] + answers)):
            skipped += 1
            continue
        name = appliance_for(answers, counts)
        if not name:
            skipped += 1
            continue
        counts[name] += 1
        # OpenQuizzDB lists the good answer first: sort the answers so it moves around
        # (the game shuffles the clock and record player answers anyway).
        order = sorted(answers, key=lambda a: (len(a), a)) if name != "Horloge" else sorted(answers, key=int)
        sections[name].append((question, good, order))
    total = sum(counts.values())
    if total == 0:
        return None
    lines = [
        f"# {title}",
        "",
        f"Série tirée du quizz n° {num} d'OpenQuizzDB (https://www.openquizzdb.org),",
        f"rédigé par {author or 'OpenQuizzDB'}, sous licence Creative Commons BY-SA.",
        "Converti automatiquement par jojo/oqdb2jojo.py.",
        "",
    ]
    for name, _ in APPLIANCES:
        if not sections[name]:
            continue
        lines += [f"## {name}", ""]
        for question, good, order in sections[name]:
            lines.append(f"### {question}")
            for a in order:
                lines.append(f"- [{'x' if a == good else ' '}] {a}")
            lines.append("")
    path = os.path.join(out_dir, f"{num:03d}-{slug(title)}.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return path, title, counts, skipped


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    data_dir, out_dir = sys.argv[1:]
    os.makedirs(out_dir, exist_ok=True)
    rows = []
    for csv_path in sorted(glob.glob(os.path.join(data_dir, "openquizzdb_*.csv")),
                           key=lambda p: int(re.search(r"(\d+)\.csv$", p).group(1))):
        res = convert(csv_path, out_dir)
        if res:
            rows.append(res)
    with open(os.path.join(out_dir, "index.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["fichier", "série", "questions", "appareils jouables (5 questions ou plus)", "écartées"])
        for path, title, counts, skipped in rows:
            playable = [n for n, c in counts.items() if c >= 5]
            w.writerow([os.path.basename(path), title, sum(counts.values()), ", ".join(playable), skipped])
    print(f"{len(rows)} séries écrites dans {out_dir}")


if __name__ == "__main__":
    main()
