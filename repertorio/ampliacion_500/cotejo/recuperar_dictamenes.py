"""Recupera dictámenes del mismo corte cuando coincide la cita y su párrafo."""
import csv
import re
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
REV = HERE.parent
REPO = REV.parent
SIN_AVISO = {"identidad_documental", "articulo_estable"}

def read(path):
    with path.open(encoding="utf-8",newline="") as file:
        return list(csv.DictReader(file))

def normalize(value):
    return " ".join(value.casefold().split())

def key(row):
    return tuple(row[k].strip() for k in ("origen","bloque","cita","ids_piloto","avisos"))

def main():
    old_records = defaultdict(list)
    for row in read(REPO/"estado_segunda_revision.csv"):
        old_records[key(row)].append(row)
    by_literal = defaultdict(list)
    for old in read(REPO/"revision_estructural.csv"):
        matches = old_records[key(old)]
        if len(matches)==1:
            by_literal[(old["origen"],old["bloque"],normalize(old["texto"]),normalize(old["cita"]))].append(matches[0])
    sources = defaultdict(list)
    for row in read(REV/"total500/remisiones.csv"):
        if row["comprobacion"] not in SIN_AVISO:
            sources[row["pasaje"]].append(row)
    out = []
    for q in read(REV/"total500/cola_de_cotejo.csv"):
        # Recuperar una cita única evita extender un dictamen anterior sobre un número
        # a una enumeración de artículos que entonces no se cotejó.
        rows = sources[q["pasaje"]]
        if len(rows) != 1:
            continue
        r = rows[0]
        if not re.fullmatch(r"(?:ley(?: orgánica)?|real decreto(?:-ley| legislativo)?)\s+\d+/\d{4}",
                            r["cita"],re.I):
            continue
        hits = by_literal[(r["origen"],r["bloque"],normalize(r["texto"]),normalize(r["cita"]))]
        if len(hits)!=1:
            continue
        previous=hits[0]
        if not previous["fundamento_individual"] and not previous["ficha"]:
            continue
        out.append(dict(pasaje=q["pasaje"], prioridad=q["orden"], fuente=q["boe"],
                        referencia=r["cita"], dictamen_previo=previous["dictamen"],
                        fundamento_previo=previous["fundamento_individual"], ficha_previa=previous["ficha"]))
    with (HERE/"antecedentes_recuperados.csv").open("w",encoding="utf-8",newline="") as file:
        writer=csv.DictWriter(file,fieldnames=("pasaje","prioridad","fuente","referencia","dictamen_previo","fundamento_previo","ficha_previa"))
        writer.writeheader()
        writer.writerows(out)
    print(f"{len(out)} coincidencias con dictámenes anteriores")

if __name__=="__main__":
    main()
