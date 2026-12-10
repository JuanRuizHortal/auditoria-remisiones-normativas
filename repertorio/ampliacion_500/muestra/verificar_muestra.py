"""Une los 50 juicios manuales al sorteo congelado y verifica sus localizadores BOE."""
import csv
from functools import lru_cache
import gzip
from hashlib import sha256
from pathlib import Path
import xml.etree.ElementTree as ET

CARPETA = Path(__file__).resolve().parent
RAIZ = CARPETA.parents[2]
SORTEO = CARPETA.parent / "base200" / "muestra_50.csv"
HASH_SORTEO = "6351e617765a56585d4f05647cca3ea33a41c8a40be84ca9e32457af95915bbe"
CORTE = "20261209"
INCIDENCIAS = {3, 11, 28, 50}


def cargar_csv(path, delimitador=","):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter=delimitador))


@lru_cache(maxsize=32)
def versiones(ident):
    nombre = ident + ".xml"
    ubicaciones = [RAIZ / "fuentes" / nombre, RAIZ / "ampliacion" / "fuentes" / nombre,
                   CARPETA / "fuentes" / (nombre + ".gz")]
    archivo = next(p for p in ubicaciones if p.is_file())
    lector = gzip.open if archivo.suffix == ".gz" else open
    with lector(archivo, "rb") as f:
        xml = ET.parse(f)
    assert xml.findtext(".//status/code") == "200", archivo
    salida = {}
    for bloque in xml.iterfind(".//bloque"):
        candidatas = [v for v in bloque.findall("version") if
                      len(v.get("fecha_vigencia", "")) == 8 and v.get("fecha_vigencia") <= CORTE
                      and v.get("fecha_publicacion", "") <= CORTE]
        if candidatas:
            vigente = max(candidatas, key=lambda v: (v.get("fecha_vigencia"), v.get("fecha_publicacion", "")))
            salida[bloque.get("id")] = (bloque.get("titulo", ""), vigente)
    return salida


def url_destino(localizador):
    if localizador.startswith("https://"):
        return localizador
    numero, _, ancla = localizador.partition("#")
    ident = "BOE-A-" + numero
    bloques = versiones(ident)
    assert bloques and (not ancla or ancla in bloques), localizador
    return "https://www.boe.es/buscar/act.php?id=BOE-A-" + localizador


def escribir():
    assert sha256(SORTEO.read_bytes()).hexdigest() == HASH_SORTEO
    seleccion = cargar_csv(SORTEO)
    juicios = cargar_csv(CARPETA / "dictamenes.tsv", "\t")
    assert len(juicios) == len(seleccion) == len({x["pasaje"] for x in seleccion}) == 50
    filas = []
    for n, (original, juicio) in enumerate(zip(seleccion, juicios), 1):
        assert int(juicio["n"]) == n
        ident, ancla, _ = original["pasaje"].split(":")
        titulo, edicion = versiones(ident)[ancla]
        literales = {" ".join("".join(p.itertext()).split()) for p in edicion.iter("p")}
        assert original["texto"] in literales, original["pasaje"]
        ficha = f"fichas/M{n:03}.md" if n in INCIDENCIAS else ""
        if ficha:
            assert (CARPETA / ficha).is_file()
        filas.append({
            "n": n, "pasaje": original["pasaje"], "origen_boe": original["origen_boe"],
            "bloque_origen": titulo, "version_desde": edicion.get("fecha_vigencia"),
            "tipo_pasaje": "nota editorial BOE" if n in (23, 30) else "texto normativo",
            "texto_origen": original["texto"], "destinos_primer_detector": original["destinos"],
            "citas_primer_detector": original["citas"],
            "que_dice_el_origen": juicio["que_dice_el_origen"],
            "destinos_cotejados_boe": " | ".join(url_destino(d) for d in juicio["localizadores"].split()),
            "que_regula_el_destino": juicio["que_regula_el_destino"],
            "estado": juicio["estado"], "juicio_manual": juicio["juicio_manual"],
            "cobertura_primer_detector": juicio["cobertura_primer_detector"], "ficha": ficha,
        })
    with (CARPETA / "revision_50.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=filas[0])
        writer.writeheader()
        writer.writerows(filas)
    print("50 pasajes distintos, literales cotejados con el XML de origen, anclas de destinos XML verificadas y 4 fichas.")


if __name__ == "__main__":
    escribir()
