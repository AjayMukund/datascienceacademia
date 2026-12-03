"""Shared helpers for enhancing portal courses (content/lessons/*.js) — used by tools/course_enhancements/<course>.py.

Lesson files are JS: L['key'] = { duration_mins, sections: [ {type:'text'|'code'|...}, ... ] };
These helpers insert/append sections by text position, idempotently, without a JS parser.
"""
from __future__ import annotations

import json
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KEY = re.compile(r"\nL\['([^']+)'\]\s*=\s*\{")
SEC = re.compile(r"\{\s*type:\s*'")


def js_str(s: str) -> str:
    """A JS template literal."""
    return "`" + s.replace("\\", "\\\\").replace("`", "\\`").replace("${", "\\${") + "`"


def js_val(v) -> str:
    if isinstance(v, str):
        return js_str(v)
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return str(v)
    if isinstance(v, list):
        return "[" + ", ".join(js_val(x) for x in v) + "]"
    if isinstance(v, dict):
        return "{ " + ", ".join(f"{k}:{js_val(x)}" for k, x in v.items()) + " }"
    raise TypeError(v)


def section(obj: dict) -> str:
    return "{ " + ", ".join(f"{k}:{js_val(v)}" for k, v in obj.items()) + " }"


class LessonFile:
    def __init__(self, name: str):
        self.path = ROOT / "content" / "lessons" / name
        self.text = self.path.read_text(encoding="utf-8")

    def span(self, key: str) -> tuple[int, int]:
        keys = [(m.group(1), m.start()) for m in KEY.finditer(self.text)]
        for i, (k, s) in enumerate(keys):
            if k == key:
                return s, (keys[i + 1][1] if i + 1 < len(keys) else len(self.text))
        raise KeyError(key)

    def body(self, key: str) -> str:
        s, e = self.span(key)
        return self.text[s:e]

    def section_starts(self, key: str) -> list[int]:
        s, e = self.span(key)
        first = self.text.index("sections:", s)
        return [m.start() for m in SEC.finditer(self.text, first, e)]

    def insert_after(self, key: str, idx: int, obj: dict) -> None:
        """Insert a section after section number idx (0-based; -1 = append at end)."""
        starts = self.section_starts(key)
        s, e = self.span(key)
        if idx == -1 or idx + 1 >= len(starts):
            close = self.text.rindex("]", s, self.text.rindex("};", s, e))
            pos = self.text.rstrip()[:0] or close
            before = self.text[:pos].rstrip()
            sep = "" if before.endswith(",") else ","
            self.text = before + sep + "\n    " + section(obj) + "\n  " + self.text[pos:]
        else:
            pos = starts[idx + 1]
            self.text = self.text[:pos] + section(obj) + ",\n    " + self.text[pos:]

    def insert_before_exercise(self, key: str, obj: dict) -> None:
        """Insert a section just before the lesson's first exercise (or at the end if it has none)."""
        starts = self.section_starts(key)
        for i, st in enumerate(starts):
            head = self.text[st:st + 30].replace(" ", "")
            if head.startswith("{type:'exercise'") or head.startswith("{type:`exercise`"):
                if i > 0:
                    self.insert_after(key, i - 1, obj)
                else:
                    self.text = self.text[:st] + section(obj) + ",\n    " + self.text[st:]
                return
        self.insert_after(key, -1, obj)

    def insert_before_heading(self, key: str, heading_text: str, obj: dict) -> bool:
        """Insert before the section whose body contains heading_text (e.g. an <h3>); fallback: after first section."""
        s, e = self.span(key)
        hit = self.text.find(heading_text, s, e)
        if hit == -1:
            return False
        starts = [p for p in self.section_starts(key) if p < hit]
        pos = starts[-1]
        self.text = self.text[:pos] + section(obj) + ",\n    " + self.text[pos:]
        return True

    def has(self, key: str, needle: str) -> bool:
        return needle in self.body(key)

    def set_top_field(self, key: str, field: str, value: str) -> None:
        s, e = self.span(key)
        b = self.text[s:e]
        if re.search(rf"\n\s*{field}:", b[:400]):
            b = re.sub(rf"(\n\s*{field}:\s*)'[^']*'", lambda m: m.group(1) + f"'{value}'", b, count=1)
        else:
            b = b.replace("{", "{\n  " + f"{field}: '{value}',", 1)
        self.text = self.text[:s] + b + self.text[e:]

    def save(self) -> None:
        self.path.write_text(self.text, encoding="utf-8", newline="\n")


def shuffled_quiz(q: str, right: str, wrong: list[str], seed: str) -> tuple[list[str], int]:
    """Put the right answer at a varied (but reproducible) position."""
    opts = [right] + wrong
    rnd = random.Random(seed)
    order = list(range(len(opts)))
    rnd.shuffle(order)
    new = [opts[i] for i in order]
    return new, new.index(right)


def sql_text(s: str | None) -> str:
    if s is None:
        return "null"
    return "'" + s.replace("'", "''") + "'"


def notebook(cells: list[tuple[str, str]], title: str, kernel: str = "python") -> str:
    """kernel='r' makes Colab open the notebook with its R runtime (IRkernel)."""
    spec = ({"name": "ir", "display_name": "R", "language": "R"}, {"name": "R"}) if kernel == "r" else \
           ({"name": "python3", "display_name": "Python 3", "language": "python"}, {"name": "python"})
    nb = {
        "nbformat": 4, "nbformat_minor": 5,
        "metadata": {"kernelspec": spec[0], "language_info": spec[1], "colab": {"provenance": [], "toc_visible": True}},
        "cells": [],
    }
    for i, (kind, src) in enumerate(cells):
        cell = {"cell_type": kind, "metadata": {}, "id": f"c{i:03d}",
                "source": [l + "\n" for l in src.rstrip("\n").split("\n")]}
        cell["source"][-1] = cell["source"][-1].rstrip("\n")
        if kind == "code":
            cell.update(execution_count=None, outputs=[])
        nb["cells"].append(cell)
    return json.dumps(nb, ensure_ascii=False, indent=1) + "\n"
