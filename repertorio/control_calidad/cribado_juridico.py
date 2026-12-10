"""Criba documental de todas las fichas y consolida los cotejos jurídicos individuales."""

import csv
import gzip
import re
import unicodedata
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
COTEJO = ROOT / "ampliacion_500/cotejo"
CORPUS = ROOT / "ampliacion_500/corpus"
OUTPUT = ROOT / "control_calidad"
CUT = "20261209"
BOE = re.compile(r"BOE-A-\d{4}-\d+")
URL = re.compile(r"https?://[^\s<>\])\x22]+")
PASSAGE = re.compile(r"(BOE-A-\d{4}-\d+)[:, ]+([\w-]+)(?::(\d+))?")
AGREED = re.compile(r"error|errata|desactualiza|desajuste|defecto|sustituci", re.I)


def read(path, separator=","):
    with path.open(newline="", encoding="utf-8-sig") as file:
        yield from csv.DictReader(file, delimiter=separator)


def write(path, rows):
    with path.open("w", newline="", encoding="utf8") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def norm(text):
    text = unicodedata.normalize("NFKC", text).casefold()
    return "".join(char for char in text if char.isalnum())


def node_text(node):
    return " ".join("".join(node.itertext()).split())


def get_archives():
    archives = {}
    for folder in (ROOT.parent / "fuentes", ROOT.parent / "ampliacion/fuentes"):
        archives.update({p.stem: p for p in folder.glob("BOE-A-*.xml")})
    for name in ("inventario.csv", "destinos_auxiliares.csv"):
        for row in read(CORPUS / name):
            archives[row["id"]] = ROOT.parent / row["ruta"]
    return archives


ARCHIVES = get_archives()


@lru_cache(maxsize=256)
def get_blocks(ident):
    path = ARCHIVES.get(ident)
    if not path or not path.is_file():
        return {}
    read_file = gzip.open if path.suffix == ".gz" else open
    with read_file(path, "rb") as file:
        doc = ET.parse(file)
    return {element.get("id"): element for element in doc.iter("bloque")}


def dates(ident, anchor):
    node = get_blocks(ident).get(anchor)
    if node is None:
        return "", "", []
    published = [
        (v.get("fecha_vigencia", ""), node_text(v))
        for v in node.findall("version")
        if v.get("fecha_publicacion", "") <= CUT and v.get("fecha_vigencia", "") <= CUT
    ]
    if not published:
        return "", "", []
    published.sort()
    return published[0][0], published[-1][0], [text for _, text in published]


def origin_index():
    references = defaultdict(set)
    verdicts = defaultdict(set)
    for tsv in COTEJO.glob("*.tsv"):
        for row in read(tsv, "\t"):
            if not row.get("ficha"):
                continue
            p = (COTEJO / row["ficha"]).resolve()
            ident, anchor, _ = row["pasaje"].split(":")
            references[p].add((ident, anchor))
            verdicts[p].add(row["dictamen"])
    for row in read(ROOT / "estado_segunda_revision.csv"):
        if not row.get("ficha"):
            continue
        p = (ROOT / row["ficha"]).resolve()
        references[p].add((row["origen"], row["bloque"]))
        verdicts[p].add(row["dictamen"])
    return references, verdicts


def get_origins(path, body, references):
    results = set(references.get(path, set()))
    for ident, anchor, _ in PASSAGE.findall(body.splitlines()[0]):
        if anchor in get_blocks(ident):
            results.add((ident, anchor))
    for label, url in re.findall(r"\[([^\]]+)\]\((https?://[^)]+)\)", body):
        ident = BOE.search(url)
        anchor = unquote(urlsplit(url).fragment)
        if ident and anchor and re.search(r"pasaje|redacción consolidada", label, re.I):
            results.add((ident.group(), anchor))
    if not results:
        found = [(BOE.search(url).group(), unquote(urlsplit(url).fragment))
                 for url in URL.findall(body)
                 if BOE.search(url) and urlsplit(url).fragment]
        if found:
            results.add(found[0])
    return results


def main():
    references, verdicts = origin_index()
    annotations = {}
    for group in ("cotejo_juridico_indice.csv", "cotejo_juridico_v2.csv", "cotejo_juridico_individual.csv", "cotejo_defensa.csv", "cotejo_cierre_1.csv", "cotejo_cierre_2.csv"):
        for record in read(OUTPUT / group):
            annotations[record["ficha"]] = record
    folders = (ROOT / "fichas", COTEJO / "fichas", ROOT / "ampliacion_500/fichas",
               ROOT / "ampliacion_500/contraste", ROOT / "ampliacion_500/muestra/fichas",
               ROOT / "ampliacion_500/muestra/seguimiento")
    files = sorted(path for folder in folders for path in folder.glob("*.md") if path.name != "README.md")
    inventory = {row["ficha"]: row for row in read(OUTPUT / "inventario_fichas.csv")}
    importance = {row["ficha"]: row for row in read(OUTPUT / "importancia.csv")}
    proof_by_file = defaultdict(list)
    for row in read(OUTPUT / "pruebas_por_ficha.csv"):
        proof_by_file[row["ficha"]].append(row)
    result = []
    for path in files:
        body = path.read_text(encoding="utf-8")
        name = path.relative_to(ROOT).as_posix()
        check = annotations.get(name, {})
        item = inventory[name]
        manual_rank = importance.get(name, {})
        evidence = proof_by_file[name]
        urls = list(dict.fromkeys(URL.findall(body)))
        literal = " ".join(re.findall(r"^> (.+)", body, flags=re.M))
        origins = {
            (i, a) for i, a, _ in PASSAGE.findall(item["citas"])
        } or get_origins(path, body, references)
        premises = []
        known = []
        for ident, anchor in sorted(origins):
            first, final, texts = dates(ident, anchor)
            if texts:
                premises.extend(norm(text) for text in texts)
                known.append(f"{ident}#{anchor} [{first or '?'}–{final or '?'}]")
        verdict = " | ".join(sorted(verdicts.get(path, set())))
        relevant = bool(AGREED.search(verdict or body.split("\n\n")[0]))
        if literal and premises:
            source_result = "localizable" if any(norm(literal) in text for text in premises) else "requiere cotejo de literal o versión"
        else:
            source_result = "sin cita literal indexable" if not literal else "sin XML para el pasaje"
        unresolved = [
            link for link in evidence
            if link["resultado_técnico"] not in {"ancla_html_comprobada", "página_comprobada"}
        ]
        if check:
            review_state = "cotejo jurídico adicional con evidencia individual"
        elif manual_rank:
            review_state = "dictamen y consecuencia revisados en el índice"
        elif item["principal"] != name:
            review_state = "antecedente de la ficha principal"
        elif item["categoria"] in {"Conclusión pendiente", "Requiere clasificación"}:
            review_state = "conclusión o clasificación por verificar"
        elif premises:
            review_state = "dictamen anterior con evidencia de origen contrastada"
        else:
            review_state = "dictamen anterior con comprobación documental limitada"
        result.append({
            "ficha": name,
            "principal": item["principal"],
            "dictamen_heredado": verdict or item["dictamenes"],
            "categoria": item["categoria"],
            "prioridad_cotejo": "incidencia o sustitución" if relevant else "resto",
            "origenes": " | ".join(f"{i}#{a}" for i, a in sorted(origins)),
            "versiones_origen_xml": " | ".join(known),
            "verificacion_literal_origen": source_result,
            "fuentes_distintas": len(urls),
            "enlaces_con_resultado_tecnico_en_el_registro": len(evidence),
            "enlaces_con_validacion_tecnica_pendiente": len(unresolved),
            "enlaces_tecnicos_pendientes": " | ".join(
                f"{u['función_documentada']} {u['url']} ({u['resultado_técnico']})"
                for u in unresolved
            ),
            "estado_juridico": review_state,
            "dictamen_cotejado": check.get("estado", ""),
            "importancia_cotejada": check.get("importancia", manual_rank.get("importancia", "")),
            "alcance_de_la_importancia": manual_rank.get("criterio", item["criterio_importancia"]),
            "resultado_cotejo": check.get("resultado", ""),
            "fuentes_del_cotejo_individual": check.get("boe", ""),
        })
    write(OUTPUT / "registro_juridico.csv", result)
    print(f"{len(result)} fichas y documentos de contraste")
    for field in ("prioridad_cotejo", "verificacion_literal_origen", "estado_juridico"):
        print(field, Counter(row[field] for row in result))


if __name__ == "__main__":
    main()
