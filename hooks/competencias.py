"""MkDocs hook: builds the competency map from data/competencias.yaml.

Same pattern as hooks/cursos.py: the page keeps two markers and this hook
replaces them at build time, in the language being built:

- `<!-- competencias -->`: radar, table (level, training, hands-on work, next
  milestone) and what each target level means.
- `<!-- base-tecnica -->`: technical foundations, a table without levels.

Courses are referenced by title: their progress and certificate come from
data/cursos.yaml, so they are never written twice.

The radar is a chart in inline SVG (no JavaScript): one axis per competency,
current level as a filled shape and the target as a dashed outline. Colours
come from CSS classes in docs/stylesheets/extra.css (light and dark).
"""

from __future__ import annotations

import html
import math
from pathlib import Path

import yaml

import cursos

DATA = Path(__file__).resolve().parent.parent / "data" / "competencias.yaml"
MARKER = "<!-- competencias -->"
BASE_MARKER = "<!-- base-tecnica -->"
MAX = 4

MESES = {
    "es": ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"],
    "en": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
}

TEXT = {
    "es": {
        "resumen": "**{ok} de {n}** competencias en su objetivo · nivel medio **{media}** de 4 · meta: todas en su objetivo en {fin}. Actualizado el {act}.",
        "competencia": "Competencia",
        "hoy": "Nivel",
        "formacion": "Formación",
        "practica": "Práctica",
        "siguiente": "Próximo hito",
        "conseguido": "Conseguido",
        "sin": "Nada publicado todavía.",
        "previsto": "previsto",
        "detalle": "Qué significa llegar al objetivo en cada una",
        "escala": "Escala",
        "escala_txt": "0 sin evidencia · 1 lo he estudiado · 2 lo he usado en un proyecto propio · 3 en producción, mantenido y depurado · 4 diseñado con método, medido y publicado.",
        "nivel": "nivel {n} en {fecha}",
        "sin_fecha": "nivel {n}, sin fecha",
        "radar": "Radar de competencias: nivel actual frente al objetivo",
        "hoy_l": "Nivel actual",
        "obj_l": "Objetivo",
    },
    "en": {
        "resumen": "**{ok} of {n}** competencies at their target · average level **{media}** of 4 · goal: all at their target by {fin}. Updated {act}.",
        "competencia": "Competency",
        "hoy": "Level",
        "formacion": "Training",
        "practica": "Hands-on experience",
        "siguiente": "Next milestone",
        "conseguido": "Reached",
        "sin": "Nothing published yet.",
        "previsto": "planned",
        "detalle": "What reaching the target means for each one",
        "escala": "Scale",
        "escala_txt": "0 no evidence · 1 studied · 2 used in an own project · 3 in production, maintained and debugged · 4 designed with method, measured and published.",
        "nivel": "level {n} by {fecha}",
        "sin_fecha": "level {n}, no date yet",
        "radar": "Competency radar: current level against the target",
        "hoy_l": "Current level",
        "obj_l": "Target",
    },
}

# Radar geometry (SVG user units). Wide viewBox so the side labels fit.
RW, RH, RR = 640, 500, 165
CX, CY = RW / 2, RH / 2 + 4


def load(path: Path = DATA) -> dict:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    ids = set()
    for c in data["competencias"]:
        for key in ("id", "es", "en", "nivel", "objetivo", "meta"):
            if key not in c:
                raise ValueError(f"competencias.yaml: missing {key} in {c.get('id')}")
        if c["id"] in ids:
            raise ValueError(f"competencias.yaml: duplicated id {c['id']}")
        ids.add(c["id"])
        for k in ("nivel", "objetivo"):
            if not 0 <= c[k] <= MAX:
                raise ValueError(f"competencias.yaml: {k} out of range in {c['id']}")
        c.setdefault("hitos", {})
        c.setdefault("evidencia", [])
    for b in data["base"]:
        if not b.get("es") or not b.get("en"):
            raise ValueError(f"competencias.yaml: missing es/en in {b}")
    todos = {c["titulo"]: c for c in cursos.load()}
    ocultos = {c["titulo"] for c in yaml.safe_load(cursos.DATA.read_text(encoding="utf-8"))} - set(todos)
    for c in data["competencias"] + data["base"]:
        for txt in [*c.get("evidencia", []), c.get("practica"), c.get("formacion")]:
            if txt and not (txt.get("es") and txt.get("en")):
                raise ValueError(f"competencias.yaml: text needs es and en in {c['es']!r}")
        refs = c.get("cursos", [])
        for ref in refs:
            if ref["titulo"] not in todos and ref["titulo"] not in ocultos:
                raise ValueError(f"competencias.yaml: unknown course {ref['titulo']!r} in {c['es']!r}")
        c["cursos"] = [{**todos[r["titulo"]], "corto": r["corto"]} for r in refs if r["titulo"] in todos]
    return data


def _fecha(ym, lang: str) -> str:
    y, m = str(ym).split("-")
    return f"{MESES[lang][int(m) - 1]} {y}"


def _dots(n: int) -> str:
    on = '<span class="lvl lvl--on"></span>' * n
    off = '<span class="lvl"></span>' * (MAX - n)
    return f'<span class="lvl-dots" title="{n}/{MAX}">{on}{off}</span>&nbsp;{n}'


def _next(c: dict, lang: str, t: dict) -> str:
    for ym, lvl in sorted(c["hitos"].items(), key=lambda kv: str(kv[0])):
        if lvl > c["nivel"]:
            return t["nivel"].format(n=lvl, fecha=_fecha(ym, lang))
    return t["conseguido"] if c["nivel"] >= c["objetivo"] else t["sin_fecha"].format(n=c["objetivo"])


def _text(e: dict, lang: str) -> str:
    txt = html.escape(e[lang])
    return f"[{txt}]({e['url']})" if e.get("url") else txt


def _course(c: dict, t: dict) -> str:
    """Short course name plus its state: certificate link, % or planned."""
    corto = html.escape(c["corto"])
    if c["avance"] >= cursos.DONE:
        return "✓ " + (cursos._cert(c, corto) or corto)
    estado = f"{c['avance']}&nbsp;%" if c["avance"] else t["previsto"]
    return f"{corto} <small>({estado})</small>"


def _training(c: dict, lang: str, t: dict) -> str:
    parts = [_text(c["formacion"], lang)] if c.get("formacion") else []
    return "<br>".join(parts + [_course(x, t) for x in c["cursos"]]) or "–"


def _table(cls: str, headers: list[str], rows: list[list[str]]) -> list[str]:
    """Markdown table in a div. On a phone each row becomes a card, and the
    column names reach the CSS as custom properties (--h2, --h3...)."""
    names = ";".join(f"--h{i}:'{h}'" for i, h in enumerate(headers, 1))
    return [
        f'<div class="competency-map {cls}" style="{names}" markdown>', "",
        f"| {' | '.join(headers)} |",
        f"|{' --- |' * len(headers)}",
        *(f"| {' | '.join(r)} |" for r in rows),
        "", "</div>",
    ]


# Fallback presentation attributes: CSS overrides them, but if a stale
# stylesheet is served the chart still reads instead of turning into black fills.
POLY_ATTRS = {
    "rd-grid": 'fill="none" stroke="#b8bdc9" stroke-width="1"',
    "rd-target": 'fill="none" stroke="#0f9d8a" stroke-width="2" stroke-dasharray="6 5"',
    "rd-now": 'fill="#2f4fb3" fill-opacity="0.18" stroke="#2f4fb3" stroke-width="2.5"',
}


def _pt(i: int, n: int, r: float) -> tuple[float, float]:
    a = -math.pi / 2 + 2 * math.pi * i / n
    return CX + r * math.cos(a), CY + r * math.sin(a)


def _poly(vals: list[float], cls: str) -> str:
    n = len(vals)
    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in (_pt(i, n, RR * v / MAX) for i, v in enumerate(vals)))
    attrs = POLY_ATTRS.get(cls.split()[0], "")
    return f'<polygon points="{pts}" class="{cls}" {attrs}/>'


def radar(comps: list[dict], lang: str, t: dict) -> str:
    n = len(comps)
    e = html.escape
    out = [
        f'<div class="rd"><svg class="rd-svg" viewBox="0 0 {RW} {RH}" width="{RW}" height="{RH}" style="max-width:100%;height:auto" role="img" '
        f'aria-label="{e(t["radar"])}"><title>{e(t["radar"])}</title>'
    ]
    for lvl in range(1, MAX + 1):
        out.append(_poly([lvl] * n, "rd-grid rd-grid--outer" if lvl == MAX else "rd-grid"))
    for i in range(n):
        x, y = _pt(i, n, RR)
        out.append(f'<line x1="{CX}" y1="{CY}" x2="{x:.1f}" y2="{y:.1f}" class="rd-axis" stroke="#b8bdc9"/>')
    for lvl in range(1, MAX + 1):
        out.append(f'<text x="{CX + 4}" y="{CY - RR * lvl / MAX + 11:.1f}" class="rd-tick">{lvl}</text>')
    out.append(_poly([c["objetivo"] for c in comps], "rd-target"))
    out.append(_poly([c["nivel"] for c in comps], "rd-now"))
    for i, c in enumerate(comps):
        x, y = _pt(i, n, RR * c["nivel"] / MAX)
        out.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" class="rd-pt" fill="#2f4fb3">'
            f'<title>{e(c[lang])}: {c["nivel"]}/{MAX}</title></circle>'
        )
        lx, ly = _pt(i, n, RR + 24)
        cos = math.cos(-math.pi / 2 + 2 * math.pi * i / n)
        anchor = "middle" if abs(cos) < 0.2 else ("start" if cos > 0 else "end")
        sin = math.sin(-math.pi / 2 + 2 * math.pi * i / n)
        dy = -6 if sin < -0.9 else (16 if sin > 0.9 else 5)
        label = c.get("corto", {}).get(lang) or c[lang]
        out.append(
            f'<text x="{lx:.1f}" y="{ly + dy:.1f}" text-anchor="{anchor}" class="rd-lbl">'
            f'{e(label)} <tspan class="rd-lvl">{c["nivel"]}</tspan></text>'
        )
    out.append("</svg>")
    out.append(
        '<div class="rd-legend">'
        f'<span class="rd-key rd-key--now"></span>{e(t["hoy_l"])}'
        f'<span class="rd-key rd-key--target"></span>{e(t["obj_l"])}'
        "</div></div>"
    )
    return "".join(out)


def render(data: dict, lang: str) -> str:
    t = TEXT.get(lang, TEXT["es"])
    comps = data["competencias"]
    media = f"{sum(c['nivel'] for c in comps) / len(comps):.1f}"
    if lang == "es":
        media = media.replace(".", ",")
    rows = [
        [
            f"**{html.escape(c[lang])}**",
            _dots(c["nivel"]),
            _training(c, lang, t),
            "<br>".join(_text(e, lang) for e in c["evidencia"]) or f"<em>{t['sin']}</em>",
            _next(c, lang, t),
        ]
        for c in comps
    ]
    out = [
        radar(comps, lang, t),
        "",
        t["resumen"].format(
            ok=sum(c["nivel"] >= c["objetivo"] for c in comps), n=len(comps), media=media,
            fin=_fecha(data["fin"], lang), act=data["actualizado"],
        ),
        "",
        *_table("competency-map--levels", [t[k] for k in ("competencia", "hoy", "formacion", "practica", "siguiente")], rows),
        "",
        f"<small>**{t['escala']}:** {t['escala_txt']}</small>",
        "",
        f'??? note "{t["detalle"]}"',
        "",
    ]
    out += [f"    - **{html.escape(c[lang])}** ({c['objetivo']}): {html.escape(c['meta'][lang])}" for c in comps]
    return "\n".join(out) + "\n"


def render_base(data: dict, lang: str) -> str:
    t = TEXT.get(lang, TEXT["es"])
    rows = [
        [
            f"**{html.escape(b[lang])}**",
            _training(b, lang, t),
            _text(b["practica"], lang) if b.get("practica") else "–",
        ]
        for b in data["base"]
    ]
    return "\n".join(_table("competency-map--base", [t[k] for k in ("competencia", "formacion", "practica")], rows)) + "\n"


def on_page_markdown(markdown, page, config, files):
    if MARKER not in markdown and BASE_MARKER not in markdown:
        return markdown
    data, lang = load(), config["theme"]["language"]
    return markdown.replace(MARKER, render(data, lang)).replace(BASE_MARKER, render_base(data, lang))


if __name__ == "__main__":
    # Self-test, run by CI: the YAML parses and both languages render.
    data = load()
    for lang in ("es", "en"):
        assert "|" in render(data, lang)
        assert "|" in render_base(data, lang)
    print(f"ok: {len(data['competencias'])} competencies, {len(data['base'])} foundations")
