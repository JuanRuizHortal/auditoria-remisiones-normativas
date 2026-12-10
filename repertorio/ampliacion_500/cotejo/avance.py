"""Reúne los dictámenes por pasaje y enumera los pendientes en el orden original."""
import argparse
import csv
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ABIERTOS = {"duda", "duda jurídica", "contraste pendiente", "pendiente"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pendientes", type=int, default=0, metavar="N",
                        help="lista los primeros N pasajes pendientes")
    args = parser.parse_args()
    with (HERE.parent / "total500/cola_de_cotejo.csv").open(newline="", encoding="utf-8") as file:
        queue = list(csv.DictReader(file))
    by_id = {}
    for path in sorted(HERE.glob("*.tsv")):
        with path.open(newline="", encoding="utf-8") as file:
            for review in csv.DictReader(file, delimiter="\t"):
                ident = review["pasaje"]
                if ident in by_id:
                    raise ValueError(f"{ident} aparece dos veces")
                if not review["dictamen"].strip() or not review["fundamento"].strip():
                    raise ValueError(f"Dictamen incompleto para {ident}")
                if review["ficha"] and not (HERE / review["ficha"]).is_file():
                    raise ValueError(f"Falta la ficha de {ident}")
                by_id[ident] = review
    positions = {q["pasaje"] for q in queue}
    if len(positions) != len(queue) or set(by_id) - positions:
        raise ValueError("La cola tiene duplicados o hay dictámenes ajenos a ella")
    remaining = Counter()
    completed = Counter()
    todo = []
    for position, q in enumerate(queue, start=1):
        current = by_id.get(q["pasaje"])
        if not current or current["dictamen"].casefold() in ABIERTOS:
            remaining[q["orden"]] += 1
            todo.append((position, q["orden"], q["pasaje"], q["boe"]))
        else:
            completed[q["orden"]] += 1
    print(f"{len(by_id)} filas de revisión. {sum(completed.values())} dictámenes cerrados. "
          f"{sum(remaining.values())} pasajes pendientes.")
    for priority in sorted(remaining | completed):
        print(f"Prioridad {priority}: {completed[priority]} cerrados, {remaining[priority]} pendientes")
    if args.pendientes > 0:
        print("posición\tprioridad\tpasaje\tboe")
        for position, priority, ident, link in todo[:args.pendientes]:
            print(f"{position}\t{priority}\t{ident}\t{link}")


if __name__ == "__main__":
    main()
