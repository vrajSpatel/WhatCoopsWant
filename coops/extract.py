"""Find skills from skills.yaml in posting text."""
import re
from pathlib import Path

import yaml


def load_skills(path):
    """Return {skill: (category, compiled pattern)}."""
    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    skills = {}
    for category, entries in raw.items():
        for skill, synonyms in entries.items():
            if skill in skills:
                raise ValueError(f"{skill} is listed twice")
            skills[skill] = (category, compile_pattern(synonyms))
    return skills


def compile_pattern(synonyms):
    parts = []
    for synonym in synonyms:
        if synonym.startswith("re:"):
            parts.append(f"(?:{synonym[3:]})")
        else:
            # The dot in the lookbehind keeps "js" from matching inside "Node.js".
            text = re.escape(synonym).replace(r"\ ", r"[ -]")
            parts.append(rf"(?<![\w.])(?i:{text})s?(?![\w+#])")
    return re.compile("|".join(parts))


def extract_skills(sentences, skills):
    """Return one row per skill: (skill, category, section, sentence).

    A posting can mention a skill several times. It counts once, and the strongest
    mention wins: must-have, then nice-to-have, then anywhere else.
    """
    order = {"must": 0, "nice": 1, "other": 2}
    ranked = sorted(sentences, key=lambda s: order[s[0]])
    rows = []
    for skill, (category, pattern) in skills.items():
        for section, sentence in ranked:
            if pattern.search(sentence):
                rows.append((skill, category, section, sentence))
                break
    return rows
