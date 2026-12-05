"""Per-course figure specs for tools/diagrams/lesson_figures.py."""


def fig(key, name, svg, alt, cap, **kw):
    return {"key": key, "name": name, "svg": svg, "alt": alt, "cap": cap, **kw}
