"""Verifica automáticamente citas que identifican el objeto de una reforma."""
import csv
import re
import sys
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0,str(ROOT))
from rastrear import PROJECT, DAY, editions, link, local_path, xml

OPERACION = re.compile(
    r"\b(?:queda(?:n|rá|rán)? (?:redactad[oa]s?|modificad[oa]s?)|se (?:modifica|modifican|añade|añaden|introduce|introducen|da nueva redacción))\b",
    re.I,
)

def read(name):
    with (ROOT/name).open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))

def main():
    locators = {r["id"]:PROJECT/r["ruta"] for name in ("inventario","destinos_auxiliares")
                for r in read(f"corpus/{name}.csv")}

    @lru_cache(maxsize=None)
    def establishments(doc):
        path = locators.get(doc) or local_path(doc)
        result = {}
        if path.exists():
            for block in xml(path).findall(".//bloque"):
                result[block.get("id")] = {
                    v.get("id_norma") for v in editions(block) if v.get("fecha_publicacion","") <= DAY
                }
        return result

    passages = defaultdict(list)
    for r in read("total500/remisiones.csv"):
        passages[r["pasaje"]].append(r)
    output = []
    for q in read("total500/cola_de_cotejo.csv"):
        rr = passages[q["pasaje"]]
        r = rr[0]
        if r["entrecomillada"] == "1" or not r["texto"].endswith(":"):
            continue
        if not OPERACION.search(r["texto"]):
            continue
        if len({ref["destino"] for ref in rr}) != 1:
            continue
        if any(
            not ref["destino"] or not ref["ancla_destino"] or ref["origen"] == ref["destino"]
            or ref["origen"] not in establishments(ref["destino"]).get(ref["ancla_destino"], set())
            for ref in rr
        ):
            continue
        destinations = dict.fromkeys(link(ref["destino"], ref["ancla_destino"]) for ref in rr)
        output.append(dict(pasaje=q["pasaje"], prioridad=q["orden"], origen=q["boe"],
                           destino=" ".join(destinations), texto=r["texto"],
                           control="El XML de destino acredita una versión del bloque atribuida a la norma de origen."))
    with (HERE/"modificaciones_con_correspondencia.csv").open("w",encoding="utf-8",newline="") as file:
        writer=csv.DictWriter(file,fieldnames=("pasaje","prioridad","origen","destino","texto","control"))
        writer.writeheader()
        writer.writerows(output)
    print(f"{len(output)} pasajes con confirmación documental de la operación modificativa")

if __name__ == "__main__":
    main()
