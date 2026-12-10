"""Contrasta apartados concretos. Presenta coincidencias para revisión jurídica."""
import csv
from collections import defaultdict
from functools import lru_cache
import re
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from rastrear import PROJECT, editions, link, local_path, xml

def load(file):
    with (HERE.parent/file).open(encoding="utf-8",newline="") as stream:
        return list(csv.DictReader(stream))

def sections(version):
    if version is None:
        return {}
    result = {}
    number = None
    for p in version.findall("p"):
        if p.get("class","").startswith(("nota","articulo","titulo")):
            continue
        body = " ".join("".join(p.itertext()).split())
        start = re.match(r"^(\d+)\.\s*(?!\d)",body)
        if start:
            number = start[1]
            if number in result:
                return {}
            result[number]=[]
        if number is not None:
            result[number].append(body)
    return {n:" ".join(pars) for n,pars in result.items()}

def main():
    locators={r["id"]:PROJECT/r["ruta"] for name in ("inventario","destinos_auxiliares")
              for r in load("corpus/"+name+".csv")}
    @lru_cache(maxsize=None)
    def block(doc, anchor):
        path=locators.get(doc) or local_path(doc)
        if not path.exists():
            return []
        node=xml(path).find(f'.//bloque[@id="{anchor}"]')
        return editions(node) if node is not None else []
    groups=defaultdict(list)
    for r in load("total500/remisiones.csv"):
        groups[r["pasaje"]].append(r)
    result=[]
    for q in load("total500/cola_de_cotejo.csv"):
        rows=groups[q["pasaje"]]
        for r in rows:
            if r["comprobacion"] not in {"cambio_de_contenido","apartado_pendiente_de_cotejo"}:
                continue
            match=re.fullmatch(r"\d+(?:\s+\w+)?\.(\d+)",r["articulo"])
            if not match or not r["ancla_destino"] or not r["desde"]:
                continue
            history=block(r["destino"],r["ancla_destino"])
            prior=[v for v in history if v.get("fecha_vigencia","")<=r["desde"]]
            if not prior:
                continue
            a=sections(prior[-1]).get(match[1],"")
            b=sections(history[-1]).get(match[1],"")
            if a and a==b and not re.search(r"^\d+\.\s*\(?derogad",a,re.I):
                result.append({"pasaje":q["pasaje"],"prioridad":q["orden"],"origen":q["boe"],
                               "destino":link(r["destino"],r["ancla_destino"]),"articulo":r["articulo"],
                               "desde":prior[-1].get("fecha_vigencia"),"hasta":history[-1].get("fecha_vigencia"),
                               "texto_apartado":a,"texto_origen":r["texto"]})
    with (HERE/"apartados_textualmente_iguales.csv").open("w",encoding="utf-8",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=("pasaje","prioridad","origen","destino","articulo","desde","hasta","texto_apartado","texto_origen"))
        writer.writeheader()
        writer.writerows(result)
    print(f"{len(result)} referencias con apartado textualmente coincidente en {len({r['pasaje'] for r in result})} pasajes")

if __name__=="__main__":
    main()
