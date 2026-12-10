"""Coteja derogaciones expresas simples con la redacción del destino en el BOE."""
import csv
import re
from collections import defaultdict
from functools import lru_cache

from contrastar_modificaciones import HERE, PROJECT, read, editions, link, local_path, xml

OPERACION = re.compile(
    r"^(?:\d+\.\s+)?(?:queda(?:n)? derogada?s?|queda(?:n)? derogados?|se deroga)\s+"
    r"|^(?:\d+\.\s+|[a-z]\)\s+)?(?:el |la |los |las )?(?:artículos? |Ley |Real Decreto )",
    re.I,
)
DEROGADA = re.compile(r"^Norma derogada,?\b|\(Derogad[oa]\)\s*\.?(?:\s|$)", re.I)



def main():
    current_file = HERE / "lote_derogaciones_expresas.tsv"
    existing = set()
    for path in HERE.glob("*.tsv"):
        if path != current_file:
            with path.open(encoding="utf-8", newline="") as file:
                existing.update(r["pasaje"] for r in csv.DictReader(file, delimiter="\t"))
    groups = defaultdict(list)
    for r in read("total500/remisiones.csv"):
        groups[r["pasaje"]].append(r)

    locators = {r["id"]: PROJECT / r["ruta"] for name in ("inventario", "destinos_auxiliares")
                for r in read(f"corpus/{name}.csv")}

    @lru_cache(maxsize=None)
    def document(identifier):
        path = locators.get(identifier) or local_path(identifier)
        return xml(path) if path.is_file() else None

    def evidence(ref):
        if ref["entrecomillada"] == "1" or not ref["destino"] or ref["origen"] == ref["destino"]:
            return None
        obj = ref["ancla_destino"] if ref["articulo"] else "no"
        target = document(ref["destino"])
        if not obj or target is None:
            return None
        block = target.find(f".//bloque[@id='{obj}']")
        if block is None:
            return None
        for version in editions(block):
            if version.get("id_norma") != ref["origen"]:
                continue
            phrase = " ".join(" ".join(version.itertext()).split())
            if DEROGADA.search(phrase) and len(phrase) <= 400:
                return link(ref["destino"], "" if obj == "no" else obj), phrase
        return None

    rows = []
    for q in read("total500/cola_de_cotejo.csv"):
        key = q["pasaje"]
        refs = groups[key]
        if q["contexto"] != "derogatoria" or q["orden"] == "1" or key in existing or not refs:
            continue
        if not OPERACION.match(refs[0]["texto"]):
            continue
        confirmations = [evidence(ref) for ref in refs]
        if any(c is None for c in confirmations):
            continue
        rows.append({
            "pasaje": key, "dictamen": "derogacion_historica",
            "fundamento": "La cita identifica el objeto de la derogación. El BOE del destino atribuye su derogación a la propia norma de origen. "
            + " ".join(dict.fromkeys(note for _, note in confirmations)),
            "fuentes": " ".join([q["boe"], *dict.fromkeys(url for url, _ in confirmations)]),
            "ficha": "",
        })
    with current_file.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=("pasaje", "dictamen", "fundamento", "fuentes", "ficha"), delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} derogaciones expresas respaldadas por la versión oficial del destino")


if __name__ == "__main__":
    main()
