import heapq
import json
import math
import re
import struct
import unicodedata

from . import catalog
from .errors import missing
from .ollama import bad_model

STOP = frozenset("a an and are can could do does for from how i in is it me of on or please should "
                 "show tell that the this to was what when where which who will with would you".split())
TERMS = re.compile(r"[^\W_]+", re.UNICODE)
SCORE_FLOOR = 0.36


def keywords(text):
    text = "".join(char for char in unicodedata.normalize("NFKD", text.casefold())
                   if not unicodedata.combining(char))
    return tuple(dict.fromkeys(word for word in TERMS.findall(text) if word not in STOP and len(word) > 1))[:24]


def embedding(values, dimensions):
    if not isinstance(values, list) or len(values) != dimensions:
        raise bad_model()
    if any(type(item) not in (float, int) or not -1e6 <= item <= 1e6 for item in values):
        raise bad_model()
    length = math.sqrt(sum(item * item for item in values))
    if not length or not math.isfinite(length):
        raise bad_model()
    return tuple(item / length for item in values)


def provenance(row):
    return {key: row[key] for key in ("source_id", "document_id", "asset_id", "revision", "digest",
                                      "title", "ordinal", "char_start", "char_end", "compartment")}


def anchor_filter(db, access, anchor):
    if not anchor:
        return None, None
    graph = catalog.graph(db, access, anchor, 1)
    root = graph["nodes"][0]
    if root["type"] == "document":
        return [root["id"]], None
    if root["type"] == "equipment":
        return None, [root["id"]]
    if root["type"] == "facility":
        return None, [edge["to"] for edge in graph["edges"]
                      if edge["type"] == "contains" and edge["from"] == anchor]
    raise missing()


PERMITTED = (
    "WITH permitted AS (" + catalog.VISIBLE_SOURCES.format(
        projection=catalog.SOURCE_METADATA + ", s.compartment"
    ) + """), visible_chunks AS (
        SELECT k.*, p.document_id, p.asset_id, p.digest, p.title, p.compartment
        FROM permitted p JOIN source_chunks k
          ON k.domain=? AND k.source_id=p.id AND k.revision=p.revision
        WHERE (? IS NULL OR p.document_id IN (SELECT value FROM json_each(?)))
          AND (? IS NULL OR p.asset_id IN (SELECT value FROM json_each(?)))
    ) """
)


def parameters(db, access, anchor):
    documents, assets = anchor_filter(db, access, anchor)
    docs = None if documents is None else json.dumps(documents)
    equip = None if assets is None else json.dumps(assets)
    return (*catalog.source_params(access), access.domain, docs, docs, equip, equip)


def visible_keys(db, access, anchor, keys):
    rows = db.execute(PERMITTED + "SELECT * FROM visible_chunks WHERE key IN (SELECT value FROM json_each(?))",
                      (*parameters(db, access, anchor), json.dumps(keys)))
    return {row["key"]: row for row in rows}


def pending_vectors(db, access, anchor, model, limit):
    return db.execute(
        PERMITTED + """SELECT k.key,k.text FROM visible_chunks k LEFT JOIN chunk_vectors v
          ON v.chunk_key=k.key AND v.embedding_digest=? AND v.dimensions=?
          WHERE v.chunk_key IS NULL ORDER BY k.key LIMIT ?""",
        (*parameters(db, access, anchor), model.digest, model.dimensions, limit),
    ).fetchall()


def search(db, access, anchor, question, model=None, query_vector=None, limit=4, *, keyword=True):
    args = parameters(db, access, anchor)
    terms = keywords(question)
    lex = []
    semantic = []
    if terms and keyword:
        match = " OR ".join('"' + word + '"' for word in terms)
        rows = db.execute(PERMITTED + """SELECT k.key,k.text,k.title FROM visible_chunks k
                          JOIN chunk_terms ON chunk_terms.rowid=k.key WHERE chunk_terms MATCH ?""", (*args, match))
        def lexical_rank(row):
            words = set(keywords(row["title"] + " " + row["text"]))
            return (-len(words.intersection(terms)), row["key"])

        lex = [row["key"] for row in heapq.nsmallest(24, rows, key=lexical_rank)]
    if query_vector is not None:
        rows = db.execute(
            PERMITTED + """SELECT k.key,v.vector FROM visible_chunks k JOIN chunk_vectors v
              ON v.chunk_key=k.key WHERE v.embedding_digest=? AND v.dimensions=?""",
            (*args, model.digest, model.dimensions),
        )
        unpack = struct.Struct(f"<{model.dimensions}f").unpack
        scores = ((math.sumprod(unpack(row["vector"]), query_vector), row["key"]) for row in rows)
        semantic = [key for score, key in heapq.nsmallest(24, scores, key=lambda item: (-item[0], item[1]))
                    if score >= SCORE_FLOOR]

    ranks = {}
    for name, ranking in (("keyword", lex), ("semantic", semantic)):
        for position, key in enumerate(ranking, 1):
            ranks.setdefault(key, {})[name] = position
    ordered = sorted(ranks, key=lambda key: (-sum(1 / (20 + p) for p in ranks[key].values()), key))[:limit]
    selected = visible_keys(db, access, anchor, ordered)
    return [dict(selected[key], methods=sorted(ranks[key])) for key in ordered]
