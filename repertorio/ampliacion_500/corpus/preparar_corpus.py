"""Conserva las 200 fuentes iniciales, selecciona 300 adiciones y verifica sus XML."""
import argparse
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import unicodedata
import xml.etree.ElementTree as ET
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

HERE = Path(__file__).resolve().parent
AUDIT = HERE.parents[2]
sys.path.insert(0, str(AUDIT / "ampliacion"))
from preparar import DAY, index_data, local_path, territory

XML = AUDIT / "ampliacion_500_fuentes"
PILOT = AUDIT / "repertorio" / "inventario.csv"
FIELDS = ["id", "ambito", "serie", "ruta", "sha256", "sector_seleccion", "sectores_titulo",
          "rango", "titulo", "fecha_publicacion", "fecha_vigencia", "vigencia_agotada_indice",
          "bloques_xml", "url_xml"]
RULES = {
    "contratacion": r"contratacion|contratos? (?:del sector publico|public[oa]s?|administrativ[oa]s?|de (?:obra|suministro|servicios|concesion|las administraciones))|licitacion|concesiones? de obras",
    "procedimiento": r"procedimiento administrativo|procedimientos administrativos|regimen juridico|administracion electronica|sector publico|procedimiento sancionador|procedimientos sancionadores|revision en via administrativa|procedimiento comun|acceso electronico|automatizacion de (?:los )?actos|organizacion de la administracion|procedimiento de creacion de comarcas",
    "subvenciones": r"subvenci|ayudas? (?:publicas?|a |para |de |destinadas?)|bases reguladoras|incentivos regionales",
    "sanidad": r"sanitari|sanidad|salud|hospital|farmac|medicamento|asistencia medica|medicina|personal estatutario|protesicos dentales|podologos",
    "servicios_sociales": r"servicios? sociales?|asistencia social|dependencia|discapacidad|atencion social|proteccion social|ingreso minimo vital|prestaciones? (?:economicas?|sociales?)|inclusion social|renta minima|salario social|proteccion al anciano|supresion de barreras",
}
ENDPOINT = "https://www.boe.es/datosabiertos/api/legislacion-consolidada/id/{}/texto"


def topics(title):
    folded = unicodedata.normalize("NFKD", title.casefold()).encode("ascii", "ignore").decode()
    return [name for name, pattern in RULES.items() if re.search(pattern, folded)]


def row_for(record, path, raw, series, sector):
    ident = record["identificador"]
    root = ET.fromstring(raw)
    blocks = root.findall("./data/texto/bloque")
    if root.tag != "response" or root.findtext("./status/code") != "200" or not blocks:
        raise ValueError(f"{ident} sin respuesta BOE utilizable")
    if not any(version.get("id_norma") == ident for b in blocks for version in b.findall("version")):
        raise ValueError(f"{ident} sin una versión de bloque que acredite su identidad")
    if not any(p.text or len(p) for b in blocks for p in b.findall("version/p")):
        raise ValueError(f"{ident} sin párrafos en el articulado o disposiciones")
    if not record.get("fecha_publicacion") or record["fecha_publicacion"] > DAY:
        raise ValueError(f"{ident} fecha publicación inválida")
    return dict(zip(FIELDS, [ident, territory(record), series, path.relative_to(AUDIT).as_posix(),
                             hashlib.sha256(raw).hexdigest(), sector, "|".join(topics(record["titulo"])),
                             record["rango"]["texto"], record["titulo"], record["fecha_publicacion"],
                             record.get("fecha_vigencia", ""), record.get("vigencia_agotada", ""),
                             len(blocks), ENDPOINT.format(ident)]))


def save_csv(name, rows):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, FIELDS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    dest = HERE / name
    tmp = dest.with_suffix(".tmp")
    tmp.write_bytes(stream.getvalue().encode("utf-8"))
    tmp.replace(dest)


def read_pilot(index):
    with PILOT.open(encoding="utf-8", newline="") as src:
        old = list(csv.DictReader(src))
    selected = json.loads((AUDIT / "ampliacion/seleccion.json").read_bytes())["fuentes"]
    expected = [(area, ident) for area, ids in selected.items() for ident in ids]
    assert [(r["ámbito"], r["norma"]) for r in old] == expected
    assert len({r["norma"] for r in old}) == len(old) == 200
    output = []
    for r in old:
        ident = r["norma"]
        path = local_path(ident)
        new = row_for(index[ident], path, path.read_bytes(), "piloto", "piloto")
        if new["sha256"] != r["sha256"] or new["ambito"] != r["ámbito"]:
            raise ValueError(f"{ident} no coincide con inventario original")
        output.append(new)
    return output


QUOTAS = {"Estado": 250, "Asturias": 50}


def select(index, pilot):
    excluded = {r["id"] for r in pilot}
    ordered = []
    for area, quota in QUOTAS.items():
        candidates = [
            r for i, r in index.items() if i not in excluded and territory(r) == area
            and r.get("vigencia_agotada") == "N"
            and "00000000" < (r.get("fecha_publicacion") or "") <= DAY
            and (r.get("fecha_disposicion") or "") <= DAY
            and (r.get("fecha_vigencia") or "") <= DAY
        ]
        # Preferir normas de rango superior y fecha más reciente dentro de cada materia.
        def score(row):
            strength = {"Ley Orgánica": 3, "Ley": 3, "Real Decreto Legislativo": 3,
                        "Decreto Legislativo": 3, "Real Decreto-ley": 2, "Real Decreto": 2}
            return (strength.get(row["rango"]["texto"], 1), row["fecha_publicacion"], row["identificador"])

        candidates.sort(key=score, reverse=True)
        queues = {topic: [r for r in candidates if topic in topics(r["titulo"])] for topic in RULES}
        selected = {}
        while len(selected) < quota:
            before = len(selected)
            for topic, queue in queues.items():
                while queue:
                    r = queue.pop(0)
                    if r["identificador"] not in selected:
                        selected[r["identificador"]] = (r, topic)
                        break
                if len(selected) == quota:
                    break
            if len(selected) == before:
                break
        for r in candidates:
            if len(selected) == quota:
                break
            selected.setdefault(r["identificador"], (r, "otros"))
        if len(selected) != quota:
            raise ValueError(f"{area}: {len(selected)} elegibles para {quota} plazas")
        ordered.extend(selected.values())
    return ordered


def collect(item):
    record, sector = item
    ident = record["identificador"]
    dest = XML / (ident + ".xml.gz")
    # Una fuente auxiliar ya archivada puede pasar a ser origen nuevo. El piloto
    # de 200 se excluye por identificador antes de aplicar el orden de selección.
    if dest.exists():
        return row_for(record, dest, gzip.decompress(dest.read_bytes()), "ampliacion", sector)
    previous = local_path(ident)
    if previous.exists():
        raw = previous.read_bytes()
    else:
        raw = subprocess.run(["curl", "-sLS", "--fail", "--retry", "3", "--max-time", "50",
                              "-H", "Accept: application/xml", ENDPOINT.format(ident)],
                             check=True, stdout=subprocess.PIPE).stdout
    row = row_for(record, dest, raw, "ampliacion", sector)
    tmp = dest.with_suffix(".part")
    tmp.write_bytes(gzip.compress(raw, compresslevel=6, mtime=0))
    tmp.replace(dest)
    return row


def verify_inventory():
    with (HERE / "inventario.csv").open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    index = index_data()
    pilot = read_pilot(index)
    expected = [(r["id"], "piloto") for r in pilot]
    expected.extend((r["identificador"], sector) for r, sector in select(index, pilot))
    assert [(r["id"], r["sector_seleccion"]) for r in rows] == expected
    assert len(rows) == len({r["id"] for r in rows}) == 500
    assert Counter((r["ambito"], r["serie"]) for r in rows) == {
        ("Estado", "piloto"): 130, ("Asturias", "piloto"): 70,
        ("Estado", "ampliacion"): 250, ("Asturias", "ampliacion"): 50,
    }
    for i, row in enumerate(rows):
        if i < len(pilot):
            rebuilt = pilot[i]
        else:
            dest = XML / (row["id"] + ".xml.gz")
            raw = gzip.decompress(dest.read_bytes())
            rebuilt = row_for(index[row["id"]], dest, raw, "ampliacion", row["sector_seleccion"])
        if {k: str(v) for k, v in rebuilt.items()} != row:
            raise ValueError(f"El archivo no coincide con el manifiesto: {row['id']}")
    print("500 identidades, metadatos, rutas, XML y huellas verificados", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verificar", action="store_true", help="Cotejar el manifiesto y cada archivo sin red")
    parser.add_argument("--solo-piloto", action="store_true")
    args = parser.parse_args()
    if args.verificar:
        verify_inventory()
        return
    index = index_data()
    pilot = read_pilot(index)
    save_csv("piloto.csv", pilot)
    if args.solo_piloto:
        return
    selection = select(index, pilot)
    XML.mkdir(exist_ok=True)
    with ThreadPoolExecutor(max_workers=8) as pool:
        added = list(pool.map(collect, selection))
    save_csv("inventario.csv", pilot + added)
    verify_inventory()


if __name__ == "__main__":
    main()
