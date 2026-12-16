#!/usr/bin/env python3
"""Build the Bulgarian New Testament from the complete Chitanka HTML.

Pass the saved whole-text page:
https://chitanka.creativesolutions.bg/text/2256-biblija-nov-zavet/0

The page credits the Holy Synod's Sofia 1992 printing of its Synodal
translation, first published complete in 1925, and marks it public domain.
"""

import argparse
import base64
import json
import re
import zlib
from html.parser import HTMLParser
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "data" / "bible.v4.bg.b64"
EDITION = "Bulgarian Synodal Bible (1992 printing)"
SOURCE = "https://chitanka.creativesolutions.bg/text/2256-biblija-nov-zavet/0"
FIXES = Path(__file__).with_name("scripture_bg_transcription_fixes.json")
# The Synodal source places the Catholic Epistles ahead of Romans.
BOOKS = (
    ("Matthew", 28, 1071), ("Mark", 16, 678), ("Luke", 24, 1151),
    ("John", 21, 879), ("Acts", 28, 1006), ("James", 5, 108),
    ("1 Peter", 5, 105), ("2 Peter", 3, 61), ("1 John", 5, 105),
    ("2 John", 1, 13), ("3 John", 1, 15), ("Jude", 1, 25),
    ("Romans", 16, 433), ("1 Corinthians", 16, 437), ("2 Corinthians", 13, 255),
    ("Galatians", 6, 149), ("Ephesians", 6, 155), ("Philippians", 4, 104),
    ("Colossians", 4, 95), ("1 Thessalonians", 5, 89), ("2 Thessalonians", 3, 47),
    ("1 Timothy", 6, 113), ("2 Timothy", 4, 83), ("Titus", 3, 46),
    ("Philemon", 1, 24), ("Hebrews", 13, 303), ("Revelation", 22, 404),
)
HEADINGS = (
    "ОТ МАТЕЯ СВЕТО ЕВАНГЕЛИЕ",
    "ОТ МАРКА СВЕТО ЕВАНГЕЛИЕ",
    "ОТ ЛУКА СВЕТО ЕВАНГЕЛИЕ",
    "ОТ ИОАНА СВЕТО ЕВАНГЕЛИЕ",
    "ДЕЯНИЯ НА СВЕТИТЕ АПОСТОЛИ",
    "СЪБОРНО ПОСЛАНИЕ НА СВЕТИ АПОСТОЛ ИАКОВА",
    "ПЪРВО СЪБОРНО ПОСЛАНИЕ НА СВЕТИ АПОСТОЛ ПЕТРА",
    "ВТОРО СЪБОРНО ПОСЛАНИЕ НА СВЕТИ АПОСТОЛ ПЕТРА",
    "ПЪРВО СЪБОРНО ПОСЛАНИЕ НА СВЕТИ АПОСТОЛ ИОАНА БОГОСЛОВА",
    "ВТОРО СЪБОРНО ПОСЛАНИЕ НА СВЕТИ АПОСТОЛ ИОАНА БОГОСЛОВА",
    "ТРЕТО СЪБОРНО ПОСЛАНИЕ НА СВЕТИ АПОСТОЛ ИОАНА БОГОСЛОВА",
    "СЪБОРНО ПОСЛАНИЕ НА СВЕТИ АПОСТОЛ ИУДА",
    "ПОСЛАНИЕ НА СВЕТИ АПОСТОЛ ПАВЛА ДО РИМЛЯНИ",
    "ПЪРВО ПОСЛАНИЕ НА СВЕТИ АПОСТОЛ ПАВЛА ДО КОРИНТЯНИ",
    "ВТОРО ПОСЛАНИЕ НА СВЕТИ АПОСТОЛ ПАВЛА ДО КОРИНТЯНИ",
    "ПОСЛАНИЕ НА СВЕТИ АПОСТОЛ ПАВЛА ДО ГАЛАТЯНИ",
    "ПОСЛАНИЕ НА СВЕТИ АПОСТОЛ ПАВЛА ДО ЕФЕСЯНИ",
    "ПОСЛАНИЕ НА СВЕТИ АПОСТОЛ ПАВЛА ДО ФИЛИПЯНИ",
    "ПОСЛАНИЕ НА СВЕТИ АПОСТОЛ ПАВЛА ДО КОЛОСЯНИ",
    "ПЪРВО ПОСЛАНИЕ НА СВЕТИ АПОСТОЛ ПАВЛА ДО СОЛУНЯНИ",
    "ВТОРО ПОСЛАНИЕ НА СВЕТИ АПОСТОЛ ПАВЛА ДО СОЛУНЯНИ",
    "ПЪРВО ПОСЛАНИЕ НА СВЕТИ АПОСТОЛ ПАВЛА ДО ТИМОТЕЯ",
    "ВТОРО ПОСЛАНИЕ НА СВЕТИ АПОСТОЛ ПАВЛА ДО ТИМОТЕЯ",
    "ПОСЛАНИЕ НА СВЕТИ АПОСТОЛ ПАВЛА ДО ТИТА",
    "ПОСЛАНИЕ НА СВЕТИ АПОСТОЛ ПАВЛА ДО ФИЛИМОНА",
    "ПОСЛАНИЕ НА СВЕТИ АПОСТОЛ ПАВЛА ДО ЕВРЕИТЕ",
    "ОТКРОВЕНИЕ НА СВЕТИ ИОАНА БОГОСЛОВА",
)
CHAPTER = re.compile(r"ГЛАВА\s+(\d+)\.?", re.I)
VERSE = re.compile(r"^(\d+)\.\s+(.+)$", re.S)
NOTE = re.compile(r"^\[\d+\](?:\s|$)")
DASHES = str.maketrans({"\u2013": "-", "\u2014": "-"})


class ReadingText(HTMLParser):
    """Read numbered verse paragraphs without the linked editorial notes."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.depth = 0
        self.tag = None
        self.annotation = False
        self.parts = []
        self.blocks = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "div" and (self.depth or attrs.get("id") == "textstart"):
            self.depth += 1
        if not self.depth:
            return
        if tag in {"h2", "h3", "p"}:
            if self.tag is not None:
                raise ValueError(f"Unclosed {self.tag} at {tag}")
            self.tag = tag
            self.parts = []
        if tag == "sup" and "ref" in attrs.get("class", "").split():
            self.annotation = True
        if tag == "br" and self.tag:
            self.parts.append(" ")

    def handle_endtag(self, tag):
        if not self.depth:
            return
        if tag == "sup":
            self.annotation = False
        if tag == self.tag:
            self.blocks.append((tag, " ".join("".join(self.parts).split())))
            self.tag = None
        if tag == "div":
            self.depth -= 1

    def handle_data(self, data):
        if self.tag and not self.annotation:
            self.parts.append(data)


def parse(html):
    parser = ReadingText()
    parser.feed(html)
    parser.close()

    result = {}
    book = chapter = None
    index = 0
    for tag, value in parser.blocks:
        if tag == "h2":
            if index >= len(HEADINGS) or value != HEADINGS[index]:
                raise ValueError(f"Unexpected book heading {value!r}")
            book = BOOKS[index][0]
            result[book] = {}
            chapter = None
            index += 1
        elif tag == "h3":
            match = CHAPTER.fullmatch(value)
            if not book or not match:
                raise ValueError(f"Unexpected chapter heading {value!r}")
            chapter = match[1]
            if chapter != str(len(result[book]) + 1):
                raise ValueError(f"Unexpected chapter {book} {chapter}")
            result[book][chapter] = {}
        elif value and not NOTE.match(value):
            match = VERSE.fullmatch(value)
            if chapter is None or not match:
                raise ValueError(f"Unexpected paragraph in {book} {chapter}")
            number, verse = match.groups()
            chapter_verses = result[book][chapter]
            if number != str(len(chapter_verses) + 1):
                raise ValueError(f"Unexpected verse {book} {chapter}:{number}")
            if not re.search("[А-Яа-я]", verse) or "\ufffd" in verse:
                raise ValueError(f"Invalid text at {book} {chapter}:{number}")
            chapter_verses[number] = verse.translate(DASHES)

    for book, chapter_count, verse_count in BOOKS:
        chapters = result.get(book, {})
        if len(chapters) != chapter_count or sum(map(len, chapters.values())) != verse_count:
            raise ValueError(f"Unexpected number of chapters or verses in {book}")
    # Repair only the identified digital transcription errors. The proof
    # table cites both the printed verse and the Patriarchate's online text.
    used = set()
    for fix in json.loads(FIXES.read_text(encoding="utf-8")):
        book, chapter, verse = fix["book"], str(fix["chapter"]), str(fix["verse"])
        reference = (book, chapter, verse)
        before, after = fix["before"], fix["after"]
        pattern = r"(?<!\w)" + re.escape(before) + r"(?!\w)"
        verses = result[book][chapter]
        revised, changes = re.subn(pattern, lambda match: after, verses[verse])
        if changes != 1 or reference in used:
            raise ValueError(f"Unmatched or duplicate transcription repair: {book} {chapter}:{verse}")
        verses[verse] = revised
        used.add(reference)

    result["__metadata__"] = {
        "edition": EDITION, "license": "Public domain", "dir": "ltr", "source": SOURCE,
    }
    return {"bg": result}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("html", type=Path, help="saved complete Chitanka text page")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    try:
        result = parse(args.html.read_text(encoding="utf-8"))
        packed = base64.b64encode(zlib.compress(
            json.dumps(result, ensure_ascii=False, separators=(",", ":")).encode("utf-8"), 9,
        )) + b"\n"
    except (ValueError, OSError) as error:
        parser.error(str(error))
    if args.write:
        OUTPUT.write_bytes(packed)
        print(f"Wrote {OUTPUT.relative_to(ROOT)}")
    elif not OUTPUT.exists() or packed != OUTPUT.read_bytes():
        parser.error("Bulgarian bundle is missing or differs from the inspected source")
    print(f"27 books, {sum(b[1] for b in BOOKS)} chapters, {sum(b[2] for b in BOOKS):,} verses")


if __name__ == "__main__":
    main()
