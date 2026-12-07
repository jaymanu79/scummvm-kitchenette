#!/usr/bin/env python3
"""Write the questions of the Kitchenette CD as Markdown series (FORMAT.md).

Usage: cd2md.py GAME_DIR/DATA/listQ.cxt OUT_DIR

One file per theme of the CD, OUT_DIR/theme-N.md, with every question the game
plays (the #cd lists of listQ), by appliance. The magnetophone questions are
written too, though md2jojo.py skips them: their answers are read aloud from
sounds on the CD. Each question gets a reference line (« Réf. 01G0012 »), and the
questions the game asks as a sequence are marked (« Suite de 01G0012 »).
"""

import os
import re
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from md2jojo import read_rifx  # noqa: E402

THEMES = {1: "Cinéma", 2: "Société", 3: "Télévision", 4: "Musique", 5: "Sport"}
APPLIANCES = [("G", "Grille-pain"), ("L", "Machine à laver"), ("D", "Platine disque"),
              ("H", "Horloge"), ("R", "Radio"), ("T", "Théière"), ("F", "Frigo"),
              ("M", "Magnéto")]

TOKEN = re.compile(r'\s*(?:("[^"]*")|(-?\d+(?:\.\d+)?)|(#\w+)|([\[\]:,]))')


def parse_lingo(text):
    """Parse a Lingo list literal: strings, numbers, symbols, lists, property lists."""
    toks = []
    pos = 0
    while pos < len(text) and text[pos:].strip():
        m = TOKEN.match(text, pos)
        if not m:
            raise ValueError(f"illisible : {text[pos:pos + 30]!r}")
        pos = m.end()
        s, n, sym, p = m.groups()
        toks.append(("s", s[1:-1]) if s is not None else ("n", float(n) if "." in n else int(n))
                    if n is not None else ("y", sym) if sym is not None else ("p", p))
    i = 0

    def value():
        nonlocal i
        kind, v = toks[i]
        i += 1
        if kind != "p":
            return v
        assert v == "["
        if toks[i] == ("p", "]"):
            i += 1
            return []
        if toks[i] == ("p", ":"):
            i += 2
            return {}
        items, props = [], False
        while True:
            a = value()
            if toks[i] == ("p", ":"):
                i += 1
                items.append((a, value()))
                props = True
            else:
                items.append(a)
            _, sep = toks[i]
            i += 1
            if sep == "]":
                break
        return dict(items) if props and all(isinstance(k, (str, int)) for k, _ in items) else items

    return value()


def read_members(path):
    chunks = read_rifx(path)
    by_tag = {}
    for sid, (tag, data) in chunks.items():
        by_tag.setdefault(tag, {})[sid] = data
    key = next(iter(by_tag["KEY*"].values()))
    children = {}
    _, _, _, used = struct.unpack(">HHII", key[:12])
    for k in range(used):
        sid, cid, tag = struct.unpack(">II4s", key[12 + 12 * k:24 + 12 * k])
        if tag == b"STXT":
            children[cid] = sid
    cas = next(iter(by_tag["CAS*"].values()))
    members = {}
    for idx, csid in enumerate(struct.unpack(">%dI" % (len(cas) // 4), cas)):
        if not csid or csid not in by_tag.get("CASt", {}):
            continue
        d = by_tag["CASt"][csid]
        ctype, il, _ = struct.unpack(">III", d[:12])
        name = ""
        if il:
            info = d[12:12 + il]
            off = struct.unpack(">I", info[:4])[0]
            cnt = struct.unpack(">H", info[off:off + 2])[0]
            offs = struct.unpack(">%dI" % (cnt + 1), info[off + 2:off + 6 + 4 * cnt])
            base = off + 6 + 4 * cnt
            if cnt >= 2 and offs[2] > offs[1]:
                raw = info[base + offs[1]:base + offs[2]]
                name = raw[1:1 + raw[0]].decode("mac_roman")
        if ctype != 3 or csid not in children:
            continue
        st = by_tag["STXT"][children[csid]]
        ho, tl, _ = struct.unpack(">III", st[:12])
        members[name] = st[ho:ho + tl].decode("mac_roman").replace("\r", " ")
    return members


def clean(s):
    return re.sub(r"\s+", " ", s).strip()


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    members = read_members(sys.argv[1])
    out_dir = sys.argv[2]
    os.makedirs(out_dir, exist_ok=True)
    total = 0
    for theme, label in THEMES.items():
        lines = [f"# {label} (thème {theme} du CD)", "",
                 "Questions du CD de Kitchenette (Le Lab, 1998), extraites par jojo/cd2md.py.", ""]
        count = 0
        for letter, appl in APPLIANCES:
            lst = members.get(f"{theme}{letter}")
            if not lst:
                continue
            ids = parse_lingo(lst).get("#cd", [])
            if not ids:
                continue
            lines += [f"## {appl}", ""]
            if letter == "M":
                lines += ["Les réponses du magnéto sont des sons du CD : md2jojo.py ne convertit pas cette section.", ""]
            for n in ids:
                ref = f"{theme:02d}{letter}{n:04d}"
                text = members.get("L" + ref)
                if text is None:
                    lines += [f"Réf. {ref} : introuvable", ""]
                    continue
                q = parse_lingo(text)
                question, answers, good, linked = q[0], q[1], q[2], q[3]
                lines.append(f"### {clean(question)}")
                lines.append(f"Réf. {ref}")
                if isinstance(linked, list) and linked:
                    first = linked[0]
                    if first == "0":
                        lines.append("Début d'une suite : " + ", ".join(f"{theme:02d}{x[1:]}" if len(x) == 6 else x for x in linked[1:]))
                    else:
                        lines.append(f"Suite de {theme:02d}{first[1:]}" if len(first) == 6 else f"Suite de {first}")
                for i, a in enumerate(answers, 1):
                    if isinstance(a, list):
                        lines.append(f"- {clean(a[0])} = {clean(a[1])}")
                    else:
                        lines.append(f"- [{'x' if i == good else ' '}] {clean(str(a))}")
                lines.append("")
                count += 1
        path = os.path.join(out_dir, f"theme-{theme}-{label.lower().replace('é', 'e')}.md")
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        print(f"{path} : {count} questions")
        total += count
    print(f"{total} questions en tout")


if __name__ == "__main__":
    main()
