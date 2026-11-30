"""One-off helper: turn section 5 of the master blueprint into curriculum/divisions.json.

    python tools/blueprint_to_divisions.py path/to/blueprint.md

Kept in the repo so the conversion can be repeated if the blueprint changes.
"""
import json
import re
import sys
from pathlib import Path


def slugify(s: str) -> str:
    s = s.lower().replace("&", " ").replace("/", " ")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def split_outside_parens(text: str, seps: str) -> list[str]:
    out, buf, depth = [], [], 0
    for ch in text:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth = max(0, depth - 1)
        if ch in seps and depth == 0:
            out.append("".join(buf))
            buf = []
        else:
            buf.append(ch)
    out.append("".join(buf))
    return [x.strip(" .") for x in out if x.strip(" .")]


def groups_from(paragraph: str) -> list[dict]:
    # Sentences: a period followed by a space and a capital letter.
    sentences = [s.strip() for s in re.split(r"\.\s+(?=[A-Z])", paragraph.strip()) if s.strip()]
    groups = []
    for s in sentences:
        label = None
        m = re.match(r"^([A-Z][\w /&()+-]{1,40}):\s+(.*)$", s)
        if m:
            label, s = m.group(1).strip(), m.group(2)
        topics = []
        for chunk in split_outside_parens(s, ";"):
            # "paradigms: procedural, ..." inside a chunk keeps its label as the first topic word
            topics += split_outside_parens(chunk, ",")
        topics = [t[0].upper() + t[1:] if t else t for t in topics]
        groups.append({"label": label, "topics": topics})
    return groups


SUMMARIES = json.loads((Path(__file__).resolve().parent.parent / "curriculum" / "division_summaries.json").read_text(encoding="utf-8"))


def main(path: str) -> None:
    text = Path(path).read_text(encoding="utf-8")
    section = text.split("# 5. Master curriculum", 1)[1].split("\n# 6.", 1)[0]
    blocks = re.findall(r"## Division (\d+) — (.+?)\n(.+?)(?=\n## Division |\Z)", section, re.S)
    divisions = []
    for num, name, body in blocks:
        paragraph = body.strip().split("\n\n")[0]
        note = None
        safety = re.search(r"\*\*Safety rule:\*\*\s*(.+)", body)
        if safety:
            note = safety.group(1).strip()
            note = note[:1].upper() + note[1:]
        groups = groups_from(paragraph)
        first = [t for g in groups for t in g["topics"]][:4]
        total = sum(len(g["topics"]) for g in groups)
        summary = f"Topics include {', '.join(t[0].lower() + t[1:] if not t[:2].isupper() else t for t in first[:3])} and {first[3][0].lower() + first[3][1:] if not first[3][:2].isupper() else first[3]}." if len(first) == 4 else ""
        summary = SUMMARIES.get(num.lstrip("0"), summary)
        d = {"slug": slugify(name), "number": int(num), "name": name.strip(), "summary": summary,
             "topic_groups": groups, "topic_count": total}
        if note:
            d["safety_note"] = note
        divisions.append(d)
    assert len(divisions) == 50, len(divisions)
    out = Path(__file__).resolve().parent.parent / "curriculum" / "divisions.json"
    out.write_text(json.dumps({"schema": 1, "divisions": divisions}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Wrote {len(divisions)} divisions, {sum(d['topic_count'] for d in divisions)} topics -> {out}")


if __name__ == "__main__":
    main(sys.argv[1])
