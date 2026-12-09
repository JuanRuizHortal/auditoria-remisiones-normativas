"""Detecta apartados citados cuyo texto cambió tras la redacción de la cita."""
import csv
from difflib import SequenceMatcher
from functools import lru_cache
import json
import re
import xml.etree.ElementTree as ET

from cotejo_estructural import ROOT, article_label, local_path, repo

CITES = re.compile(r"artículo\s+(\d+(?:\s+bis)?)\.(\d+)\s+(?:de la|del)\s+(?P<norma>[^,;]+?\d+/\d{4})", re.I)


@lru_cache
def target_blocks(ident):
    path = local_path(ident)
    if not path.exists():
        return {}
    return {article_label(block.get("titulo", "").strip().lower()): block
            for block in ET.parse(path).findall(".//bloque")}


def sections(version):
    current = None
    result = {}
    for p in version.findall("p"):
        if p.get("class") in {"articulo", "nota_pie"}:
            continue
        content = " ".join("".join(p.itertext()).split())
        start = re.match(r"^(\d+)\.\s", content)
        if start:
            current = start[1]
        if current:
            result[current] = (result.get(current, "") + " " + content).strip()
    return result


dates = {r["id_inicial"]: str(r["fecha_version"]) for r in json.loads((ROOT / "resolucion_inicial.json").read_text())}
with (repo / "revision_estructural.csv").open() as source, (repo / "cambios_apartados.csv").open("w") as out:
    writer = csv.writer(out)
    writer.writerow(["origen","bloque","ids","destino","artículo","apartado","texto anterior","texto en corte",
                     "apartado actual más parecido","similitud apartado citado","similitud máxima"])
    for row in csv.DictReader(source):
        ids = row["ids_piloto"].split()
        if not ids or not row["destino_previo"]:
            continue
        for match in CITES.finditer(row["texto"]):
            if match["norma"].casefold() != row["cita"]:
                continue
            article, subsection = match.group(1, 2)
            block = target_blocks(row["destino_previo"]).get(article)
            if block is None:
                continue
            versions = sorted((v for v in block.findall("version") if
                               v.get("fecha_vigencia", "").isdigit() and v.get("fecha_vigencia") <= "20261209"),
                              key=lambda v: (v.get("fecha_vigencia"), v.get("fecha_publicacion", "")))
            earlier = [v for v in versions if v.get("fecha_vigencia") <= dates[ids[0]]]
            if not earlier or earlier[-1] is versions[-1]:
                continue
            old = sections(earlier[-1]).get(subsection, "")
            new = sections(versions[-1])
            if not old or not new or old == new.get(subsection):
                continue
            similarities = {k: SequenceMatcher(None, old[3:1003], txt[3:1003]).ratio() for k,txt in new.items()}
            highest = max(similarities, key=similarities.get)
            writer.writerow([row["origen"],row["bloque"],row["ids_piloto"],row["destino_previo"],article,subsection,
                             old,new.get(subsection, ""),highest,round(similarities.get(subsection,0),3),
                             round(similarities[highest],3)])
