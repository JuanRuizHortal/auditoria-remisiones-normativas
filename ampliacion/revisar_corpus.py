"""Inventario preliminar reproducible y generación de las fichas cotejadas."""
import csv
import json
from hashlib import sha256
from pathlib import Path
import sys

from preparar import aliases, index_data, local_path, resolve

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from auditar import NORM, outside_quotes, parse

repo = ROOT.parent / "repertorio"
base = "https://www.boe.es/buscar/act.php?id=BOE-A-"
original = "https://www.boe.es/diario_boe/txt.php?id=BOE-A-"
pending = json.loads((ROOT / "resolucion_inicial.json").read_text())
case_ids = {row["id_inicial"]: row for row in pending if not row["destino"]}
with (repo / "casos.tsv").open() as source:
    cases = list(csv.reader(source, delimiter="\t"))
assert len(cases) == len(case_ids) == 12 and {case[0] for case in cases} == set(case_ids)
for ident, target, status, explanation, evidence in cases:
    row = case_ids[ident]
    origin_id = row["origen"].removeprefix("BOE-A-")
    sources = [f"[Pasaje consolidado]({base}{origin_id}#{row['bloque']})",
               f"[Publicación inicial]({original}{origin_id})",
               f"[Destino identificado]({original}{target})"]
    sources += [f"[Fuente complementaria {item}]({base}{item})" for item in evidence.split(",")]
    fiche = f"# {ident} · {row['cita']}\n\n**{status.capitalize()}**\n\n"
    fiche += f"> {row['texto']}\n\n{explanation}\n\n"
    fiche += f"Fecha de la redacción examinada según el XML: {row['fecha_version']}.\n\n"
    fiche += " · ".join(sources) + "\n"
    (repo / "fichas" / f"{ident}.md").write_text(fiche)

index = index_data()
db = aliases(index)
selection = json.loads((ROOT / "seleccion.json").read_text())["fuentes"]
with (repo / "inventario.csv").open("w") as inventory, (repo / "citas.csv").open("w") as citations:
    inv = csv.writer(inventory)
    out = csv.writer(citations)
    inv.writerow(["ámbito", "norma", "sha256", "bloques_examinados"])
    out.writerow(["origen", "bloque", "vigencia_redacción", "cita", "destino_candidato", "criterio"])
    for area, ids in selection.items():
        for ident in ids:
            path = local_path(ident)
            _, blocks = parse(path)
            inv.writerow([area, ident, sha256(path.read_bytes()).hexdigest(), len(blocks)])
            for anchor, _, version, paragraphs in blocks:
                for _, visible in outside_quotes(paragraphs):
                    for match in NORM.finditer(visible):
                        target, reason = resolve(match[0], visible, match.end(), db)
                        destination = target["identificador"] if target else ""
                        out.writerow([ident, anchor, version.get("fecha_vigencia"), match[0], destination, reason])

by_id = {ident: (target, status) for ident, target, status, _, _ in cases}
with (repo / "seguimiento_536.csv").open("w") as file:
    writer = csv.writer(file)
    writer.writerow(["id", "origen", "bloque", "cita", "destino", "estado"])
    for row in pending:
        ident = row["id_inicial"]
        target, status = by_id.get(
            ident, (row["destino"], "Identificación preliminar. Revisión jurídica pendiente")
        )
        if ident in by_id:
            target = "BOE-A-" + target
        writer.writerow([ident, row["origen"], row["bloque"], row["cita"], target, status])
