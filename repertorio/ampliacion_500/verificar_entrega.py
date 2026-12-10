"""Verifica que los entregables proceden de las mismas fuentes y ejecuciones."""
import csv
import gzip
import json
import re
import tarfile
from collections import Counter
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent

def read(name):
    with (HERE/name).open(encoding="utf-8", newline="") as src:
        return list(csv.DictReader(src))

def main():
    directory = "total500/"
    emitters = read("corpus/inventario.csv")
    auxiliary = read("corpus/destinos_auxiliares.csv")
    assert len({r["id"] for r in emitters}) == len(emitters) == 500
    assert {r["id"] for r in emitters}.isdisjoint(r["id"] for r in auxiliary)
    expected = {r["ruta"]:r["sha256"] for r in emitters if r["serie"]=="ampliacion"}
    expected.update((r["ruta"],r["sha256"]) for r in auxiliary)
    with tarfile.open(HERE/"corpus/xml_ampliacion.tar") as archive:
        actual = {}
        for item in archive.getmembers():
            if item.isfile():
                with gzip.GzipFile(fileobj=archive.extractfile(item)) as f:
                    actual[item.name] = sha256(f.read()).hexdigest()
    assert actual == expected
    stats = json.loads((HERE/directory/"resumen.json").read_text())
    refs = read(directory+"remisiones.csv")
    rev = read(directory+"indice_inverso.csv")
    coverage = read(directory+"cobertura.csv")
    queue = read(directory+"cola_de_cotejo.csv")
    assert {r["origen"] for r in coverage} == {r["id"] for r in emitters}
    assert all(int(r["parrafos"]) > 0 for r in coverage)
    assert sum(int(r["menciones"]) for r in coverage) == len(refs) == stats["menciones"]
    assert len({r["pasaje"] for r in refs}) == stats["pasajes"]
    assert dict(Counter(r["comprobacion"] for r in refs)) == stats["estados"]
    def key(r):
        return tuple(r[k] for k in rev[0])
    assert Counter(map(key, rev)) == Counter(key(r) for r in refs if r["destino"])
    expected_queue = {r["pasaje"] for r in refs if r["comprobacion"] not in {"identidad_documental","articulo_estable"}}
    assert len(expected_queue) == len(queue) and expected_queue == {r["pasaje"] for r in queue}
    assert len(queue) + stats["pasajes_sin_aviso"] == stats["pasajes"]
    # Regresión surgida del cotejo del sorteo: dos destinos distintos en el mismo párrafo.
    coastal = {r["articulo"]:r["comprobacion"] for r in refs if r["pasaje"]=="BOE-A-2004-10070:a135:5"}
    assert coastal == {"132":"articulo_estable","134":"cambio_de_contenido"}
    original = read("base200/muestra_50.csv")
    review = read("muestra/revision_50.csv")
    assert len(review) == 50 and [r["pasaje"] for r in review] == [r["pasaje"] for r in original]
    for name in ("INFORME_500.md","README.md"):
        for target in re.findall(r"\]\(([^ )]+)\)",(HERE/name).read_text()):
            if "://" not in target:
                assert (HERE/target).is_file(),target
    print(f"{len(emitters)} normas, {len(expected)} XML empaquetados, {len(rev)} filas inversas, "
          f"{len(queue)} pasajes con señal, 50 cotejos y enlaces internos verificados.")

if __name__ == "__main__":
    main()
