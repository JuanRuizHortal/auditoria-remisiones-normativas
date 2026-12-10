"""Muestra las redacciones de un artículo y todas sus remisiones identificadas."""
import argparse
import csv
from rastrear import HERE, PROJECT, clean, editions, link, local_path, paragraphs, xml, TITLE

def consulta(destino, articulo, fecha):
    directory = HERE / "total500"
    inputs = {r["id"]: PROJECT / r["ruta"] for r in csv.DictReader((HERE/"corpus/inventario.csv").open())}
    with (HERE/"corpus/destinos_auxiliares.csv").open() as source:
        inputs.update((r["id"],PROJECT/r["ruta"]) for r in csv.DictReader(source))
    path = inputs.get(destino) or local_path(destino)
    if not path.exists():
        raise SystemExit("Falta el XML del destino. Consultar " + link(destino))
    hits = [b for b in xml(path).findall(".//bloque") if (m := TITLE.fullmatch(b.get("titulo","").strip()))
            and clean(m[1]) == clean(articulo)]
    if len(hits) != 1:
        raise SystemExit("El título de artículo no tiene una correspondencia única en el XML.")
    versions = editions(hits[0])
    matching = [i for i,v in enumerate(versions) if v.get("fecha_vigencia")==fecha]
    if not matching:
        raise SystemExit("Fechas disponibles: "+", ".join(v.get("fecha_vigencia") for v in versions))
    i = matching[-1]
    reforma = versions[i].get("id_norma")
    print("Artículo examinado", link(destino,hits[0].get("id")))
    for name,v in ([("Anterior",versions[i-1])] if i else []) + [("Desde la reforma",versions[i])]:
        print("\n"+name, v.get("fecha_vigencia"))
        print("\n".join(paragraphs(v)))
    print("\nPublicación oficial de la reforma", "https://www.boe.es/diario_boe/txt.php?id="+reforma)
    reform_path = inputs.get(reforma) or local_path(reforma)
    if not reform_path.exists():
        reform_path = HERE/"contraste/fuentes"/(reforma+".xml")
    if reform_path.exists():
        for b in xml(reform_path).findall(".//bloque"):
            if b.get("titulo","").lower().startswith("disposición transitoria"):
                print(b.get("titulo"),link(reforma,b.get("id")))
    else:
        print("Sin XML auxiliar de la reforma. Revisar las transitorias en la publicación oficial.")
    print("\nPasajes del corpus que citan el artículo. Se indica desde cuándo consta el párrafo examinado.")
    seen = set()
    for r in csv.DictReader((directory/"indice_inverso.csv").open()):
        if r["destino"] == destino and r["articulo"].partition(".")[0] == articulo and r["pasaje"] not in seen:
            print(r["desde"], r["pasaje"], link(r["origen"],r["bloque"]))
            seen.add(r["pasaje"])
    print("Total de pasajes",len(seen))

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destino")
    parser.add_argument("articulo")
    parser.add_argument("fecha", help="vigencia de una redacción, AAAAMMDD")
    args = parser.parse_args()
    consulta(args.destino,args.articulo,args.fecha)
