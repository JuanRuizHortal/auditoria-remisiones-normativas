"""Clasifica referencias de articulado histórico en normas derogadas expresamente."""
import csv
import re
from collections import defaultdict

from contrastar_modificaciones import HERE, read, link

# Norma de origen, norma derogatoria y salvedades del dictamen.
ABROGACIONES = {
    "BOE-A-1986-6539": ("BOE-A-2023-10348", "dd", "dt",
                         "La disposición derogatoria única de la Ley asturiana 2/2023 "
                         "deroga la Ley 3/1985 desde el 25 de abril de 2023."),
    "BOE-A-1992-26318": ("BOE-A-2015-10565", "dd", "dttercera",
                         "La disposición derogatoria única.2.a de la Ley 39/2015 deroga la Ley 30/1992. "
                         "El régimen de los expedientes iniciados antes de su entrada en vigor "
                         "se determina conforme a la disposición transitoria tercera."),
    "BOE-A-2003-21615": ("BOE-A-2011-16467", "ddunica", "dtprimera",
                         "La disposición derogatoria única.c del RDL 2/2011 deroga la Ley 48/2003. "
                         "Las disposiciones transitorias primera y segunda del texto refundido conservan "
                         "efectos para supuestos determinados, fuera del articulado histórico aquí clasificado."),
    "BOE-A-2007-18874": ("BOE-A-2011-17887", "ddunica", "dtprimera",
                         "Derogada por el apartado 1 de la disposición derogatoria única del RDL 3/2011."),
    "BOE-A-2011-17887": ("BOE-A-2017-12902", "dd", "dtprimera",
                         "Derogado por la Ley 9/2017 desde el 9 de marzo de 2018."),
    "BOE-A-2006-13554": ("BOE-A-2015-8343", "ddunica", "dt",
                         "Derogada por el RDL 1/2015 salvo sus disposiciones finales 2.ª a 4.ª. "
                         "El pasaje está en el articulado derogado."),
    "BOE-A-2013-6732": ("BOE-A-2021-21650", "dd", "dt-1",
                         "Derogada para este precepto por la LO 11/2021 o, para el capítulo III "
                         "del título II, por la disposición derogatoria única.b de la Ley 39/2022."),
    "BOE-A-2017-5271": ("BOE-A-2018-11841", "dd", "",
                         "Derogado por el RD 1047/2018 desde el 25 de agosto de 2018, "
                         "salvo lo establecido en la disposición adicional primera."),
}

ARTICULO = re.compile(r"a(\d+)(?:bis|ter|\.(?:bis|ter)|-\d+)?$")


def main():
    out = HERE / "lote_articulado_historico.tsv"
    used = set()
    for path in HERE.glob("*.tsv"):
        if path != out:
            with path.open(newline="", encoding="utf-8") as file:
                used.update(row["pasaje"] for row in csv.DictReader(file, delimiter="\t"))
    groups = defaultdict(list)
    for row in read("total500/remisiones.csv"):
        groups[row["pasaje"]].append(row)

    count = 0
    with out.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, delimiter="\t", lineterminator="\n")
        writer.writerow(("pasaje", "dictamen", "fundamento", "fuentes", "ficha"))
        for q in read("total500/cola_de_cotejo.csv"):
            ident = q["pasaje"]
            doc, section, _ = ident.split(":")
            match = ARTICULO.fullmatch(section)
            if (ident in used or q["orden"] == "1" or q["contexto"] != "ordinaria"
                or doc not in ABROGACIONES or not match):
                continue
            if doc == "BOE-A-2013-6732" and int(match.group(1)) in {2, 3}:
                continue
            if any(row["entrecomillada"] == "1" for row in groups[ident]):
                continue
            replacement, repeal, transition, reason = ABROGACIONES[doc]
            evidence = [q["boe"], link(replacement, repeal)]
            if transition:
                evidence.append(link(replacement, transition))
            if doc == "BOE-A-2013-6732":
                evidence.append(link("BOE-A-2022-24430", "dd"))
            if doc == "BOE-A-2003-21615":
                evidence.append(link(replacement, "dtsegunda"))
            writer.writerow((ident, "origen_derogado",
                             reason + " No procede corregir su redacción como norma vigente. "
                             "Si el caso está sujeto a una transitoria, se debe cotejar la versión aplicable al expediente.",
                             " ".join(evidence), ""))
            count += 1
    print(f"{count} pasajes en articulado derogado de forma expresa")


if __name__ == "__main__":
    main()
