"""Parse plain UTF-8 evidence into revision-local spans."""

import re

MAX_CHARS = 420
MAX_CHUNKS = 10_000
PARAGRAPH = re.compile(r"(?:\r?\n)[ \t]*(?:\r?\n)+")
SENTENCE = re.compile(r"(?<=[.!?])\s+")


def spans(text):
    start = 0
    for end in [*(match.start() for match in PARAGRAPH.finditer(text)), len(text)]:
        # The previous delimiter is stripped with the same logic as leading whitespace.
        paragraph = text[start:end]
        remaining = paragraph.lstrip()
        cursor = start + len(paragraph) - len(remaining)
        remaining = remaining.rstrip()
        while remaining:
            limit = min(len(remaining), MAX_CHARS)
            if len(remaining) > limit:
                boundaries = [match.start() for match in SENTENCE.finditer(remaining, 0, limit + 1)]
                split = max(remaining.rfind(" ", 0, limit + 1), remaining.rfind("\n", 0, limit + 1))
                limit = boundaries[-1] if boundaries else split if split > 0 else limit
            piece = remaining[:limit].rstrip()
            if piece:
                yield cursor, cursor + len(piece), piece
            rest = remaining[limit:].lstrip()
            cursor += len(remaining) - len(rest)
            remaining = rest
        start = end


def replace_chunks(db, domain, source, revision, text):
    db.execute("DELETE FROM source_chunks WHERE domain = ? AND source_id = ?", (domain, source))
    db.executemany(
        """INSERT INTO source_chunks(domain,source_id,revision,ordinal,text,char_start,char_end)
           VALUES (?,?,?,?,?,?,?)""",
        ((domain, source, revision, ordinal, part, start, end)
         for ordinal, (start, end, part) in enumerate(spans(text), 1)),
    )


def backfill(db):
    for domain, source, revision, text in db.execute(
        "SELECT domain,id,revision,text FROM current_sources JOIN sources USING(domain,id,revision)"
    ):
        replace_chunks(db, domain, source, revision, text)
    if db.execute("SELECT count(*) FROM source_chunks").fetchone()[0] > MAX_CHUNKS:
        raise RuntimeError("Existing documents exceed the active chunk limit.")
