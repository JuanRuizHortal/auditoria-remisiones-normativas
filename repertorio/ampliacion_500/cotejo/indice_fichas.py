"""Genera el índice conjunto y su inventario reproducible desde las fuentes locales."""

import csv
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime
import os
from pathlib import Path
import re
import sys
import unicodedata

HERE = Path(__file__).resolve().parent
EXTENSION = HERE.parent
ROOT = EXTENSION.parent
AUDIT = ROOT / "control_calidad"
BOE = re.compile(r"BOE-A-\d{4}-\d+")
LOCATION = re.compile(r"(BOE-A-\d{4}-\d+)(?:[#:, ]+([a-z][\w-]*))?(?::(\d+))?")
sys.path.insert(0, str(EXTENSION))
from rastrear import PROJECT, index_data, local_path, xml


def fuente_oficial(cita):
    match = LOCATION.fullmatch(cita)
    if not match:
        return cita
    norma, bloque, _ = match.groups()
    ancla = f"#{bloque}" if bloque else ""
    return f"[{cita}](https://www.boe.es/buscar/act.php?id={norma}{ancla})"


def rows(path, separator=","):
    with path.open(newline="", encoding="utf-8") as file:
        yield from csv.DictReader(file, delimiter=separator)


def normalize(text):
    return "".join(ch for ch in unicodedata.normalize("NFD", text.lower())
                   if not unicodedata.combining(ch)).replace("_", " ")


def show_date(date):
    if re.fullmatch(r"\d{8}", date):
        return datetime.strptime(date, "%Y%m%d").date().isoformat()
    return "fecha pendiente"


def rank_block(title):
    title = normalize(title)
    if title.startswith("art"):
        return 0
    for rank, kind in enumerate(("adicional", "transitoria", "derogatoria", "final"), start=1):
        if title.startswith(f"disposicion {kind}"):
            return rank
    if title.startswith("anexo"):
        return 5
    return 6


def metadata():
    inventory = {row["id"]: row for row in rows(EXTENSION / "corpus" / "inventario.csv")}
    official = index_data()
    orders = {}
    docs = {}
    for ident, rec in official.items():
        local = inventory.get(ident, {})
        range_name = rec.get("rango", {}).get("texto", "")
        territory = ("Asturias" if "Principado de Asturias" in rec["departamento"]["texto"]
                     else local.get("ambito", "Estado"))
        date = local.get("fecha_publicacion", rec.get("fecha_publicacion", ""))
        date_kind = "BOE"
        if local or territory == "Asturias":
            path = PROJECT / local["ruta"] if local else local_path(ident)
            if path.exists():
                blocks = list(xml(path).iter("bloque"))
                orders[ident] = {
                    b.get("id"): (rank_block(b.get("titulo", "")), position, b.get("titulo", ""))
                    for position, b in enumerate(blocks)
                }
                if territory == "Asturias":
                    dates = {v.get("fecha_publicacion") for b in blocks for v in b.findall("version")
                             if v.get("id_norma") == ident and v.get("fecha_publicacion")}
                    if len(dates) == 1:
                        date, = dates
                        date_kind = "BOPA"
                    else:
                        date_kind = "BOE · fecha BOPA pendiente"
            elif territory == "Asturias":
                date_kind = "BOE · fecha BOPA pendiente"
        docs[ident] = (local.get("titulo", rec["titulo"]), local.get("rango", range_name), date, date_kind)
    return docs, orders


@dataclass
class Entry:
    path: Path
    title: str
    citations: set[str] = field(default_factory=set)
    verdicts: set[str] = field(default_factory=set)
    backing: set[str] = field(default_factory=set)
    aliases: set[Path] = field(default_factory=set)


def identify(location):
    fields = location.split(":", maxsplit=2)
    return tuple((fields + ["", ""])[:3])


def category(entry):
    types = set()
    for raw in entry.verdicts:
        term = normalize(raw)
        if re.search(r"pendient|ambiguedad|indetermin|duda", term):
            types.add("Conclusión pendiente")
        elif re.search(r"error rastreo|nota editorial|error editorial|errata editorial|fals[ao] (positivo|alarma)", term):
            types.add("Incidencia del rastreo o edición")
        elif re.search(r"error formal historico|desajuste historico", term):
            types.add("Incidencia histórica")
        elif re.search(r"error material|tipograf|errata|error formal|error confirmado", term):
            types.add("Error material")
        elif "sustitucion" in term:
            types.add("Sustitución prevista")
        elif re.search(r"desactualiz|desajuste|error|sucesion|discordancia|imprecision|conviene aclarar|defecto de redaccion|actualizacion material", term) and "sin error" not in term:
            types.add("Problema de remisión o coordinación")
        elif re.search(r"histor|transitori|origen derogado|regimen temporal|conservacion expresa|entrada en vigor anterior|alcance especial", term):
            types.add("Referencia histórica o transitoria")
        elif re.search(r"correspondencia|correcta|sin incidencia|cambio irrelevante|sin error|enlace resuelto", term):
            types.add("Cotejo sin incidencia")
    if not types:
        return "Requiere clasificación"
    return " / ".join(sorted(types))


def importance(entry, label, decisions):
    relative = entry.path.relative_to(ROOT).as_posix()
    if relative in decisions:
        decision = decisions[relative]
        return decision["importancia"], decision["criterio"]
    if label == "Cotejo sin incidencia":
        return "Baja", "El dictamen acredita que la cita conserva su función"
    if label == "Referencia histórica o transitoria":
        return "Baja", "El dictamen conserva el contexto temporal descrito"
    if label == "Sustitución prevista":
        return "Baja", "El dictamen identifica una regla de sustitución expresa"
    if label == "Incidencia del rastreo o edición":
        return "Baja provisional", "Primera lectura por categoría. Falta valorar su efecto documental"
    if label == "Incidencia histórica":
        return "Baja provisional", "Primera lectura por categoría. Falta valorar expedientes históricos afectados"
    return "Pendiente de valoración", "Requiere valoración individual de la consecuencia acreditada"


def register(entries, path, citation, verdict, source):
    entry = entries[path.resolve()]
    if citation:
        entry.citations.add(citation)
    if verdict and normalize(verdict) != "cotejada en ficha anterior":
        entry.verdicts.add(verdict)
    entry.backing.add(source.relative_to(ROOT).as_posix())


def fiche_paths():
    folders = (ROOT / "fichas", HERE / "fichas", EXTENSION / "fichas",
               EXTENSION / "muestra" / "fichas", EXTENSION / "muestra" / "seguimiento")
    return [p.resolve() for folder in folders for p in sorted(folder.glob("*.md"))] + [
        EXTENSION / "contraste" / (name + ".md")
        for name in ("HUNOSA", "SINDICATURA", "SUBASTA", "SUBVENCIONES")
    ]


def inventory_entries():
    entries = {}
    content = {}
    for p in fiche_paths():
        contents = p.read_text(encoding="utf-8")
        title = contents.splitlines()[0].removeprefix("# ").strip()
        entries[p] = Entry(p, title)
        content[p] = contents
    roots = [(p, HERE, "pasaje", "dictamen", "\t") for p in sorted(HERE.glob("*.tsv"))]
    roots += [(EXTENSION / "muestra" / "revision_50.csv", EXTENSION / "muestra", "pasaje", "estado", ","),
              (ROOT / "estado_segunda_revision.csv", ROOT, None, "dictamen", ",")]
    for source, base, column, verdict, delimiter in roots:
        for record in rows(source, delimiter):
            if record["ficha"]:
                p = (base / record["ficha"]).resolve()
                cite = record[column] if column else f"{record['origen']}:{record['bloque']}"
                register(entries, p, cite, record[verdict], source)
    source = ROOT / "seguimiento_536.csv"
    for record in rows(source):
        p = ROOT / "fichas" / (record["id"] + ".md")
        if p in entries:
            register(entries, p, f"{record['origen']}:{record['bloque']}", "", source)

    overrides = {r["ficha"]: r for r in rows(AUDIT / "origenes_corregidos.csv")}
    for p, entry in entries.items():
        key = p.relative_to(ROOT).as_posix()
        if key in overrides:
            entry.citations = {overrides[key]["pasaje"]}
        if not entry.citations:
            match = LOCATION.search(content[p])
            if match:
                parts = list(match.groups())
                if parts[1] in {"o", "md", "en", "vigente"}:
                    parts[1] = None
                entry.citations.add(":".join(x for x in parts if x))
        if not entry.verdicts:
            emphasized = re.search(r"^\*\*(.+?)\*\*", content[p], re.M)
            if emphasized:
                entry.verdicts.add(emphasized[1])
    return entries, content


def join_aliases(entries, content):
    path = AUDIT / "duplicados_confirmados.csv"
    aliases = {}
    reasons = {}
    for r in rows(path):
        old = (ROOT / r["ficha_anterior"]).resolve()
        target = (ROOT / r["ficha_principal"]).resolve()
        assert old in entries and target in entries, r
        aliases[old] = target
        reasons[old] = r["fundamento"]
    similar = defaultdict(list)
    for p, entry in entries.items():
        if p.parent == HERE / "fichas" and p.stem.startswith("P"):
            body = content[p].partition("\n\n")[2].split("\n\n", 1)[0].strip()
            origins = tuple(sorted({c.split(":")[0] for c in entry.citations}))
            similar[(origins, entry.title, body)].append(p)
    for paths in similar.values():
        principal = min(paths)
        for old in sorted(paths):
            if old != principal and old not in aliases and principal not in aliases:
                aliases[old] = principal
                reasons[old] = "Misma norma, título y fundamento literal"
    for old, target in aliases.items():
        seen = {old}
        while target in aliases:
            if target in seen:
                raise ValueError(f"Referencia circular de fichas desde {old}")
            seen.add(target)
            target = aliases[target]
        entries[target].aliases.add(old)
        entries[target].citations.update(entries[old].citations)
        entries[target].backing.update(entries[old].backing)
        if not entries[target].verdicts:
            entries[target].verdicts.update(entries[old].verdicts)
    return aliases, reasons


def sort_citation(citation, orders):
    ident, anchor, paragraph = identify(citation)
    default = (6, 100000, "")
    if anchor not in orders.get(ident, {}) and anchor:
        default = (rank_block(anchor), 100000, "")
    rank, position, _ = orders.get(ident, {}).get(anchor, default)
    return rank, position, anchor, int(paragraph or 0)


def link(path, label):
    return f"[{label}]({os.path.relpath(path, HERE)})"


def main():
    docs, orders = metadata()
    entries, content = inventory_entries()
    aliases, reasons = join_aliases(entries, content)
    assert all(BOE.fullmatch(identify(c)[0]) for entry in entries.values() for c in entry.citations)
    assert all(identify(c)[0] in docs for entry in entries.values() for c in entry.citations)
    decisions = {r["ficha"]: r for r in rows(AUDIT / "importancia.csv")}
    overrides = {r["ficha"]: r for r in rows(AUDIT / "criterios_fichas.csv")}
    by_law = defaultdict(list)
    inventory = []
    for p, entry in entries.items():
        override = overrides.get(p.relative_to(ROOT).as_posix(), {})
        label = override.get("categoria") or category(entry)
        priority, criterion = importance(entry, label, decisions)
        if override.get("importancia") and p.relative_to(ROOT).as_posix() not in decisions:
            priority = override["importancia"]
            criterion = "Valoración individual del contenido y efecto descritos en la propia ficha"
        canonical = p
        while canonical in aliases:
            canonical = aliases[canonical]
        inventory.append({
            "ficha": p.relative_to(ROOT).as_posix(),
            "principal": canonical.relative_to(ROOT).as_posix(),
            "citas": " | ".join(sorted(entry.citations)),
            "dictamenes": " | ".join(sorted(entry.verdicts)),
            "categoria": label,
            "importancia": priority,
            "criterio_importancia": criterion,
            "registros": " | ".join(sorted(entry.backing)),
            "motivo_alias": reasons.get(p, ""),
            "trazabilidad": "Dictamen en registro" if entry.backing else (
                "Antecedente de ficha principal" if p in aliases else "Hallazgo independiente documentado"
            ),
        })
        if p in aliases:
            continue
        origins = sorted({c.split(":")[0] for c in entry.citations}) or ["Sin origen identificado"]
        for ident in origins:
            matching = sorted((c for c in entry.citations if c.startswith(ident + ":") or c == ident),
                              key=lambda c: sort_citation(c, orders))
            sort_key = sort_citation(matching[0], orders) if matching else (6, 100000, "", 0)
            by_law[ident].append((sort_key, entry, matching, label, priority))

    count_appearances = sum(map(len, by_law.values()))
    lines = [
        "# Fichas por norma de origen",
        "",
        f"{len(entries)} fichas físicas y {len(entries) - len(aliases)} fichas principales, "
        f"con {count_appearances} entradas en {len(by_law)} grupos. "
        "Las cifras incluyen antecedentes y cotejos sin incidencia.",
        "",
        "Las normas se ordenan de más reciente a más antigua por publicación oficial. "
        "Para Asturias, la fecha BOPA procede de la versión original en los XML oficiales. "
        "El identificador del boletín estatal permite consultar la norma consolidada. "
        "Dentro de cada norma se agrupan los artículos y las disposiciones por orden jurídico.",
        "",
        "Las fichas equivalentes se enlazan desde la principal para conservar las referencias antiguas. "
        "La importancia indeterminada identifica una incertidumbre concreta descrita en la ficha. "
        "La importancia baja en las citas correctas, históricas y sustituciones previstas "
        "se asigna por categoría. El inventario conserva el criterio de cada fila.",
        "",
    ]

    def sort_law(ident):
        date = docs.get(ident, ("", "", "", ""))[2]
        return (-int(date or 0), ident)

    for ident in sorted(by_law, key=sort_law):
        title, range_name, date, kind = docs.get(ident, (ident, "Rango pendiente", "", ""))
        lines.extend([f"## {title}", ""])
        if BOE.fullmatch(ident):
            citation = f"[{ident}](https://www.boe.es/buscar/act.php?id={ident})"
            lines.extend([f"{range_name} · {kind or 'Boletín pendiente'} · {show_date(date)} · {citation}", ""])
        for _, entry, citations, label, priority in sorted(by_law[ident], key=lambda v: (v[0], v[1].title.casefold())):
            line = f"- {link(entry.path, entry.title)} · {label} · Importancia {priority.lower()}"
            if citations:
                blocks = {identify(c)[1]: None for c in citations}
                labels = [orders.get(ident, {}).get(a, (6, 100000, ""))[2] for a in blocks]
                meaningful = ", ".join(dict.fromkeys(t for t in labels if t))
                if meaningful:
                    line += " · " + meaningful
                line += " · " + ", ".join(fuente_oficial(c) for c in citations)
            if entry.aliases:
                line += " · Antecedentes " + ", ".join(link(p, p.stem) for p in sorted(entry.aliases))
            lines.append(line)
        lines.append("")
    (HERE / "INDICE_POR_NORMA.md").write_text("\n".join(lines), encoding="utf-8")
    with (AUDIT / "inventario_fichas.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(inventory[0]))
        writer.writeheader()
        writer.writerows(inventory)
    print(f"{len(entries)} fichas físicas, {len(entries) - len(aliases)} principales, "
          f"{count_appearances} entradas y {len(by_law)} grupos.")


if __name__ == "__main__":
    main()
