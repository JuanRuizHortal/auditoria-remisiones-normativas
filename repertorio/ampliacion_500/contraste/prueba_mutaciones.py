"""Comprueba que cuatro alteraciones XML cambian los hechos y hacen fallar Lean."""
from pathlib import Path
import os
import shutil
import subprocess
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET

from extraer_hechos import HERE, PROJECT, SOURCES


CASES = (
    ("lcsp", "da-55", "20230101", "9/2007", "9/2017",
     "hunosaReceptoraActual : Nat := 2017", "Diagnostico.compatible"),
    ("lgs", "a17", "20180522", "artículo 24 de la Ley", "artículo 26 de la Ley",
     "lgsArticuloActual : Nat := 26", "Diagnostico.requiereCotejo"),
    ("lec", "a671", "20250403", "puede designar una persona", "puede consultar a una persona",
     "subastaDesignaEjecutado : Bool := false", "Diagnostico.requiereCotejo"),
    ("lpac", "dfcuaa", "20161002", "se entenderán hechas", "podrán entenderse hechas",
     "sindicaturaSustitucionExpresa : Bool := false", "Diagnostico.requiereCotejo"),
)


def run(command, cwd, *, env=None, check=True):
    return subprocess.run(command, cwd=cwd, env=env, check=check, text=True,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT)


def checked_action(base, files, lean, case):
    key, anchor, start, old_text, new_text, fact, result = case
    source_path = files[key].relative_to(PROJECT)
    altered = base / source_path
    tree = ET.parse(altered)
    target = tree.find(f".//bloque[@id='{anchor}']/version[@fecha_vigencia='{start}']")
    if target is None:
        raise RuntimeError(f"No se localiza el precepto {key} {anchor} {start}")
    matches = [p for p in target.iter("p") if old_text in (p.text or "")]
    if len(matches) != 1 or matches[0].text.count(old_text) != 1:
        raise RuntimeError(f"Mutación ambigua de {key} {anchor}: {len(matches)} párrafos")
    matches[0].text = matches[0].text.replace(old_text, new_text)
    tree.write(altered, encoding="utf-8", xml_declaration=True)

    copy_here = base / HERE.relative_to(PROJECT)
    out = base / "salida"
    run(["python3", str(copy_here / "extraer_hechos.py"), str(out)], base)
    if f"def {fact}" not in (out / "Hechos.lean").read_text(encoding="utf-8"):
        raise RuntimeError(f"El hecho {fact} no se reflejó en el resultado")
    run([lean, "-o", "Hechos.olean", "Hechos.lean"], out)
    verification = run([lean, str(HERE / "Contraste.lean")], out,
                       env={**os.environ, "LEAN_PATH": str(out)}, check=False)
    if verification.returncode != 1 or "tactic 'decide' proved that the proposition" not in verification.stdout or result not in verification.stdout:
        raise RuntimeError(f"Lean debía rechazar {key} por su aserción:\n{verification.stdout}")
    print(f"{key}#{anchor}@{start}: hecho cambiado, {result}; Lean rechazó el fichero")


def main():
    lean = os.environ.get("LEAN_BIN", "lean")
    sources = {key: folder / f"BOE-A-{code}.xml"
               for key, (code, folder) in SOURCES.items()}
    for case in CASES:
        with TemporaryDirectory(prefix="auditoria500_contraste_") as folder:
            cwd = Path(folder)
            for path in [*sources.values(), HERE / "extraer_hechos.py"]:
                replica = cwd / path.relative_to(PROJECT)
                replica.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(path, replica)
            checked_action(cwd, sources, lean, case)


if __name__ == "__main__":
    main()
