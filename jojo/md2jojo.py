#!/usr/bin/env python3
"""Turn a Jojo series written in Markdown (FORMAT.md) into a cast file the game reads.

Usage: md2jojo.py [--template ph.cst] SERIES.md [SERIES.md ...] OUT_DIR

Each SERIES.md becomes OUT_DIR/<same name>.cst. Copy the .cst files into the Jojo
folder of the game (next to ph.cst): the game lists every .cst of that folder,
except ph.cst, when the mosaic lands on the Jojo theme.

The game's own empty series, Jojo/ph.cst on the CD, serves as the template: its
font map and member settings are copied, the questions are added. Without
--template, the script looks for ph.cst next to itself, then in ./Jojo/.

A Jojo series is a Director 6 cast library with:
- member "Nom": the series name;
- member "Info": [1: ["G": [member numbers], "L": [...], ...]], the questions of
  each appliance;
- member "test": a fixed sentence the game checks;
- one text member per question, holding a Lingo list:
  [question, [answers], good answer number, 0, 0, 1, 200, 1, 0, 0, 0]
  (for the fridge, the answers are [left, right] pairs and the good answer is 0).
Text is stored in Mac Roman, as in the game's own casts.
"""

import os
import re
import struct
import sys
import unicodedata

APPLIANCES = {
    "grille-pain": "G", "g": "G",
    "machine à laver": "L", "machine a laver": "L", "lave-linge": "L", "l": "L",
    "platine disque": "D", "platine": "D", "tourne-disque": "D", "d": "D",
    "horloge": "H", "h": "H",
    "radio": "R", "r": "R",
    "théière": "T", "theiere": "T", "t": "T",
    "frigo": "F", "réfrigérateur": "F", "f": "F",
    # The magnetophone reads its answers from sounds of the CD: not convertible
    "magnéto": "M", "magneto": "M", "magnétophone": "M", "m": "M",
}
# Answer count and maximum answer length per appliance: the ranges the CD's own
# questions use (FORMAT.md)
LIMITS = {"G": (3, 5, 17), "L": (3, 5, 9), "D": (3, 6, 10), "H": (3, 6, 4),
          "R": (3, 4, 92), "T": (3, 5, 14), "F": (4, 6, 19)}
INFO_ORDER = ["G", "L", "T", "R", "H", "D", "F"]
MAX_QUESTION = 182
MIN_PER_APPLIANCE = 5
FIRST_QUESTION_MEMBER = 4
LAST_QUESTION_MEMBER = 4999


class SeriesError(Exception):
    pass


# --- Markdown -----------------------------------------------------------------

def parse_markdown(path):
    """Return (name, {letter: [question dicts]}, warnings)."""
    name = None
    appliances = {}
    warnings = []
    letter = None
    current = None
    with open(path, encoding="utf-8") as f:
        lines = f.read().splitlines()
    for num, raw in enumerate(lines, 1):
        line = unicodedata.normalize("NFC", raw.rstrip())
        where = f"{os.path.basename(path)}:{num}"
        if not line.strip() or re.fullmatch(r"[\s-]+", line):
            continue
        if line.startswith("```"):
            continue
        if line.startswith("### "):
            if letter is None:
                raise SeriesError(f"{where}: question hors d'une section d'appareil")
            current = {"text": line[4:].strip(), "answers": [], "good": [], "line": where}
            appliances.setdefault(letter, []).append(current)
            continue
        if line.startswith("## "):
            key = line[3:].strip().lower()
            if key not in APPLIANCES:
                raise SeriesError(f"{where}: appareil inconnu « {line[3:].strip()} »")
            letter = APPLIANCES[key]
            current = None
            continue
        if line.startswith("# "):
            if name is None:
                name = line[2:].strip()
            continue
        line = readable(line)
        m = re.match(r"\s*- \[( |x|X)\] (.*)$", line)
        if m and current is not None:
            current["answers"].append(m.group(2).strip())
            if m.group(1) in "xX":
                current["good"].append(len(current["answers"]))
            continue
        m = re.match(r"\s*- (.+?) = (.+)$", line)
        if m and current is not None and letter == "F":
            current["answers"].append((m.group(1).strip(), m.group(2).strip()))
            continue
        # Anything else is a free note, ignored.
    if not name:
        raise SeriesError(f"{os.path.basename(path)}: pas de ligne « # nom de la série »")
    return name, appliances, warnings


def check(appliances, warnings):
    """Validate the questions; drop the bad ones with a warning."""
    kept = {}
    for letter, questions in appliances.items():
        if letter not in LIMITS:
            warnings.append(f"section magnéto ignorée ({len(questions)} questions) : ses réponses sont des sons")
            continue
        lo, hi, maxlen = LIMITS[letter]
        for q in questions:
            where = q["line"]
            problem = None
            n = len(q["answers"])
            if not q["text"]:
                problem = "question vide"
            elif len(q["text"]) > MAX_QUESTION:
                problem = f"question de {len(q['text'])} caractères (max {MAX_QUESTION})"
            elif not lo <= n <= hi:
                problem = f"{n} réponses (il en faut de {lo} à {hi})"
            elif letter == "F":
                if any(not isinstance(a, tuple) for a in q["answers"]):
                    problem = "le frigo attend des paires « - gauche = droite »"
                elif any(len(s) > maxlen for a in q["answers"] for s in a):
                    problem = f"une partie de paire dépasse {maxlen} caractères"
            else:
                if any(isinstance(a, tuple) for a in q["answers"]):
                    problem = "paire « = » hors du frigo"
                elif len(q["good"]) != 1:
                    problem = f"{len(q['good'])} bonnes réponses cochées (il en faut une)"
                elif any(len(a) > maxlen for a in q["answers"]):
                    problem = f"une réponse dépasse {maxlen} caractères"
            texts = [q["text"]] + [s for a in q["answers"] for s in (a if isinstance(a, tuple) else (a,))]
            if not problem:
                for t in texts:
                    try:
                        mac(t)
                    except UnicodeEncodeError as e:
                        problem = f"caractère impossible « {t[e.start]} »"
                        break
            if problem:
                warnings.append(f"{where}: écartée, {problem}")
                continue
            kept.setdefault(letter, []).append(q)
    for letter in INFO_ORDER:
        n = len(kept.get(letter, []))
        if 0 < n < MIN_PER_APPLIANCE:
            warnings.append(f"appareil {letter} : {n} question(s), il en faut {MIN_PER_APPLIANCE} pour qu'il soit tiré")
    return kept


# --- Lingo values ---------------------------------------------------------------

def lingo_string(s):
    # A Lingo string literal cannot hold a straight double quote: use typographic ones.
    s = re.sub(r'"([^"]*)"', "“\\1”", s).replace('"', "”")
    return '"' + s + '"'


def question_value(letter, q):
    if letter == "F":
        answers = "[" + ", ".join(f"[{lingo_string(a)}, {lingo_string(b)}]" for a, b in q["answers"]) + "]"
        good = 0
    else:
        answers = "[" + ", ".join(lingo_string(a) for a in q["answers"]) + "]"
        good = q["good"][0]
    # [question, answers, good, linked questions, comment, ?, points, ?, forced order,
    #  question sound, answer sounds]: same values as most questions of the CD, no sound.
    return f"[{lingo_string(q['text'])}, {answers}, {good}, 0, 0, 1, 200, 1, 0, 0, 0]"


def mac(s):
    return s.encode("mac_roman")


def readable(s):
    """Spell out the few characters the game cannot draw but that read well in words."""
    s = s.replace("\u00ad", "")  # soft hyphen
    def unit(m, word):
        number, name = m.group(1) or "", m.group(2)
        plural = "s" if re.sub(r"\D", "", number or "2") not in ("0", "1") else ""
        return f"{number}{name} {word}{plural}"
    s = re.sub(r"(\d[\d\s,.]*\s?)?(\w+)²", lambda m: unit(m, "carré"), s)
    s = re.sub(r"(\d[\d\s,.]*\s?)?(\w+)³", lambda m: unit(m, "cube"), s)
    return s


# --- Director RIFX ----------------------------------------------------------------

def read_rifx(path):
    data = open(path, "rb").read()
    if data[:4] != b"RIFX" or data[8:12] != b"MC95":
        raise SeriesError(f"{path} n'est pas un cast Director 6 non protégé (RIFX/MC95)")
    imap_off = 12
    assert data[imap_off:imap_off + 4] == b"imap"
    mmap_off = struct.unpack(">I", data[imap_off + 12:imap_off + 16])[0]
    assert data[mmap_off:mmap_off + 4] == b"mmap"
    hlen, elen, maxc, used = struct.unpack(">HHII", data[mmap_off + 8:mmap_off + 20])
    entries = []
    for i in range(used):
        o = mmap_off + 8 + hlen + i * elen
        tag, ln, off = struct.unpack(">4sII", data[o:o + 12])
        entries.append((tag.decode("latin1"), ln, off))
    chunks = {}
    for i, (tag, ln, off) in enumerate(entries):
        if tag in ("free", "junk") or i < 3:
            continue
        chunks[i] = (tag, data[off + 8:off + 8 + ln])
    return chunks


def cast_info(name):
    """CASt info block holding only a member name (layout of ph.cst's members)."""
    pname = bytes([len(name)]) + name
    if len(pname) % 2:
        pname += b"\0"
    header = struct.pack(">I", 0x20) + b"\0" * 28
    n = len(pname)
    offsets = [0, 0, n, n, n, n, n, n, n]
    return header + struct.pack(">H", 8) + struct.pack(">9I", *offsets) + pname


def text_member(name, spec):
    info = cast_info(name) if name else b""
    return struct.pack(">III", 3, len(info), len(spec)) + info + spec


def stxt(text, fmt):
    body = mac(text)
    return struct.pack(">III", 12, len(body), len(fmt)) + body + fmt


def write_rifx(path, chunks):
    """chunks: list of (tag, data); section ids follow the list, starting at 3."""
    body = []
    pos = 12 + 8 + 24  # RIFX header, imap chunk
    count = 3 + len(chunks)
    mmap_len = 24 + 20 * count
    mmap_off = pos
    pos += 8 + mmap_len
    entries = [("RIFX", 0, 0), ("imap", 24, 12), ("mmap", mmap_len, mmap_off)]
    for tag, data in chunks:
        entries.append((tag, len(data), pos))
        padded = data + (b"\0" if len(data) % 2 else b"")
        body.append(tag.encode("latin1") + struct.pack(">I", len(data)) + padded)
        pos += 8 + len(padded)
    total = pos
    entries[0] = ("RIFX", total - 8, 0)
    imap = struct.pack(">III", 1, mmap_off, 0x4C7) + b"\0" * 12
    mmap = struct.pack(">HHIIiii", 24, 20, count, count, -1, -1, -1)
    for tag, ln, off in entries:
        mmap += tag.encode("latin1") + struct.pack(">IIHHi", ln, off, 0, 0, 0)
    out = b"RIFX" + struct.pack(">I", total - 8) + b"MC95"
    out += b"imap" + struct.pack(">I", len(imap)) + imap
    out += b"mmap" + struct.pack(">I", len(mmap)) + mmap
    out += b"".join(body)
    assert len(out) == total
    with open(path, "wb") as f:
        f.write(out)


def build_cast(template, name, kept, out_path):
    t = read_rifx(template)
    by_tag = {}
    for sid, (tag, data) in t.items():
        by_tag.setdefault(tag, []).append((sid, data))
    keep = {tag: by_tag[tag][0][1] for tag in ("DRCF", "Cinf", "Fmap") if tag in by_tag}
    # Template member settings: specific data of a named and an unnamed text member,
    # formatting of a text.
    casts = [(sid, d) for sid, d in by_tag["CASt"]]
    named_spec = None
    plain_spec = None
    for sid, d in casts:
        _, il, sl = struct.unpack(">III", d[:12])
        spec = d[12 + il:12 + il + sl]
        if il and named_spec is None:
            named_spec = spec
        if not il:
            plain_spec = spec
    fmt = None
    for sid, d in by_tag["STXT"]:
        ho, tl, fl = struct.unpack(">III", d[:12])
        if fl:
            fmt = d[ho + tl:ho + tl + fl]
            break
    if named_spec is None or plain_spec is None or fmt is None:
        raise SeriesError(f"{template} ne ressemble pas au ph.cst du CD")

    members = {}  # member number -> (name, text)
    nxt = FIRST_QUESTION_MEMBER
    info = {}
    for letter in INFO_ORDER:
        info[letter] = []
        for q in kept.get(letter, []):
            if nxt > LAST_QUESTION_MEMBER:
                raise SeriesError("trop de questions pour une série")
            members[nxt] = (b"", question_value(letter, q))
            info[letter].append(nxt)
            nxt += 1
    info_text = "[1: [" + ", ".join(f'"{l}": [' + ", ".join(map(str, info[l])) + "]" for l in INFO_ORDER) + "]]"
    members[1] = (b"Nom", name)
    members[2] = (b"Info", info_text)
    members[3] = (b"test", "si il n'y a pas écrit bouffon ici c'est pas bon")
    members[5000] = (b"", '["", ["", "", "", ""], 0, 0, 0, 0, 0, 0, 0, 0, 0]')

    chunks = []
    def add(tag, data):
        chunks.append((tag, data))
        return 3 + len(chunks) - 1
    key_entries = []
    cas = [0] * 5000
    for tag in ("DRCF", "Cinf", "Fmap"):
        if tag in keep:
            sid = add(tag, keep[tag])
            key_entries.append((sid, 1024, tag))
    cas_sid = add("CAS*", b"")  # filled below
    key_entries.append((cas_sid, 1024, "CAS*"))
    for num in sorted(members):
        mname, text = members[num]
        csid = add("CASt", text_member(mname, named_spec if mname else plain_spec))
        ssid = add("STXT", stxt(text, fmt))
        key_entries.append((ssid, csid, "STXT"))
        cas[num - 1] = csid
    chunks[cas_sid - 3] = ("CAS*", struct.pack(">5000I", *cas))
    key = struct.pack(">HHII", 12, 12, len(key_entries), len(key_entries))
    for sid, cid, tag in key_entries:
        key += struct.pack(">II", sid, cid) + tag.encode("latin1")
    add("KEY*", key)
    write_rifx(out_path, chunks)
    return {l: len(v) for l, v in info.items()}


def find_template(arg):
    if arg:
        return arg
    here = os.path.dirname(os.path.abspath(__file__))
    for p in (os.path.join(here, "ph.cst"), os.path.join("Jojo", "ph.cst")):
        if os.path.exists(p):
            return p
    sys.exit("ph.cst introuvable : donner --template CHEMIN/Jojo/ph.cst (dossier Jojo du CD)")


def main():
    args = sys.argv[1:]
    template = None
    if args[:1] == ["--template"]:
        template = args[1]
        args = args[2:]
    if len(args) < 2:
        sys.exit(__doc__)
    template = find_template(template)
    out_dir = args[-1]
    os.makedirs(out_dir, exist_ok=True)
    status = 0
    for md in args[:-1]:
        try:
            name, appliances, warnings = parse_markdown(md)
            kept = check(appliances, warnings)
            if not any(kept.values()):
                raise SeriesError(f"{md}: aucune question")
            out = os.path.join(out_dir, os.path.splitext(os.path.basename(md))[0] + ".cst")
            counts = build_cast(template, name, kept, out)
        except (SeriesError, OSError) as e:
            print(f"ERREUR {e}", file=sys.stderr)
            status = 1
            continue
        summary = ", ".join(f"{l} {n}" for l, n in counts.items() if n)
        print(f"{out} : « {name} », {sum(counts.values())} questions ({summary})")
        for w in warnings:
            print(f"  {w}")
    sys.exit(status)


if __name__ == "__main__":
    main()
