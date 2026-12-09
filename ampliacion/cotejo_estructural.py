"""Contrasta fechas, identidad y artículos explícitos con los XML archivados."""
import csv
import re
import sys
import xml.etree.ElementTree as ET
from functools import lru_cache

from preparar import ROOT, aliases, clean, date_in_citation, index_data, local_path

sys.path.insert(0, str(ROOT.parent))
from auditar import ART, NORM, TITLE

repo = ROOT.parent / "repertorio"
index = index_data()
catalog = aliases(index)
pattern = re.compile(r"\bartículos?\s+" + ART + r"(?:\.\d+[a-z]?)?\s+(?:de la|del)\s*$", re.I)


UNITS = ("cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince "
         "dieciséis diecisiete dieciocho diecinueve veinte veintiuno veintidós veintitrés veinticuatro "
         "veinticinco veintiséis veintisiete veintiocho veintinueve").split()
TENS = "treinta cuarenta cincuenta sesenta setenta ochenta noventa".split()
SMALL = UNITS + [ten + (" y " + UNITS[unit] if unit else "") for ten in TENS for unit in range(10)]
ARTICLE_NUMBERS = {name: str(n) for n, name in enumerate(SMALL) if n}
ARTICLE_NUMBERS["cien"] = ARTICLE_NUMBERS["ciento"] = "100"
for n, name in enumerate(SMALL[1:], 1):
    ARTICLE_NUMBERS["ciento " + name] = str(100 + n)


def article_label(title):
    numeric = TITLE.fullmatch(title)
    if numeric:
        return numeric[1]
    name = title.removeprefix("artículo ").rstrip(".")
    for suffix in (" bis", " ter", " quáter"):
        if name.endswith(suffix) and name.removesuffix(suffix) in ARTICLE_NUMBERS:
            return ARTICLE_NUMBERS[name.removesuffix(suffix)] + suffix
    return ARTICLE_NUMBERS.get(name) if title.startswith("artículo ") else None


@lru_cache
def versions(ident):
    path = local_path(ident)
    if not path.exists():
        return {}
    result = {}
    for block in ET.parse(path).findall(".//bloque"):
        title = article_label(clean(block.get("titulo", "")))
        if not title:
            continue
        editions = [v for v in block.findall("version") if
                    v.get("fecha_vigencia", "").isdigit() and v.get("fecha_vigencia") <= "20261209"]
        if editions:
            edition = max(editions, key=lambda v: (v.get("fecha_vigencia"), v.get("fecha_publicacion", "")))
            body = clean(" ".join("".join(p.itertext()) for p in edition.findall("p")
                                  if p.get("class") not in {"nota_pie","articulo","titulo","centro"}))
            result[title] = (block.get("id"), bool(re.match(r"^\(?derogad[oa]\)?[. ]*$", body)))
    return result


def inspect(row):
    text = row["texto"]
    matches = [m for m in NORM.finditer(text) if clean(m[0]) == row["cita"]]
    if len(matches) != 1:
        return "", "", "", "Varias menciones en el párrafo"
    match = matches[0]
    date = date_in_citation(text, match.end(), row["cita"])
    article = pattern.search(text[:match.start()])
    article = clean(article[1]) if article else ""
    target = row["destino_previo"]
    if not target and date:
        dated = [item["identificador"] for item in catalog[row["cita"]] if item["fecha_disposicion"] == date]
        if len(dated) == 1:
            target = dated[0]
    if not target:
        return "", article, "", "Identidad pendiente"
    if date and index[target]["fecha_disposicion"] != date:
        return target, article, "", "Discordancia de fecha"
    if index[target]["vigencia_agotada"] == "S":
        return target, article, "", "Destino con vigencia agotada"
    if not article:
        return target, "", "", "Identidad localizada. Alcance pendiente"
    anchor, removed = versions(target).get(article, ("", False))
    state = "Artículo localizado" if anchor else "Artículo pendiente de localizar"
    if removed:
        state = "Artículo derogado en el XML"
    return target, article, anchor, state


with (repo / "revision_estructural.csv").open() as source, (repo / "control_articulos.csv").open("w") as out:
    rows = csv.DictReader(source)
    writer = csv.writer(out)
    writer.writerow(["origen","bloque","cita","ids_piloto","avisos","destino","artículo","ancla","control"])
    for row in rows:
        writer.writerow([row[k] for k in ("origen","bloque","cita","ids_piloto","avisos")] + list(inspect(row)))
