"""Extrae hechos cerrados de versiones de los XML de legislación consolidada del BOE."""
from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET


HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[2]
CUT = 20261209
SOURCES = {
    "lcsp": ("2017-12902", PROJECT / "fuentes"),
    "hunosa_2020": ("2020-4208", HERE / "fuentes"),
    "hunosa_2022": ("2022-22128", HERE / "fuentes"),
    "lgs": ("2003-20977", PROJECT / "fuentes"),
    "gobierno": ("1997-25336", PROJECT / "ampliacion" / "fuentes"),
    "lrjsp": ("2015-10566", PROJECT / "fuentes"),
    "orden": ("2019-4809", HERE / "fuentes"),
    "lec": ("2000-323", PROJECT / "ampliacion" / "fuentes"),
    "lo": ("2025-76", HERE / "fuentes"),
    "sindicatura": ("2003-9510", PROJECT / "ampliacion" / "fuentes"),
    "lpac": ("2015-10565", PROJECT / "fuentes"),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def day(raw):
    require(bool(re.fullmatch(r"[0-9]{8}", raw or "")), f"Fecha desconocida: {raw!r}")
    datetime.strptime(raw, "%Y%m%d")
    return int(raw)


def normalized(text):
    return " ".join(text.split())


def unique(items, description):
    require(len(items) == 1, f"{description}: se esperaba 1 resultado, hay {len(items)}")
    return items[0]


class Evidence:
    def __init__(self):
        self.documents = {}
        self.sources = {}
        self.versions = {}
        self.facts = []

    def versions_for(self, key, anchor):
        if key not in self.documents:
            code, folder = SOURCES[key]
            boe_id = "BOE-A-" + code
            path = folder / (boe_id + ".xml")
            data = path.read_bytes()
            root = ET.fromstring(data)
            doc = root.find("./data/texto")
            require(root.tag == "response" and root.findtext("./status/code") == "200"
                    and doc is not None, f"Formato XML BOE desconocido: {path}")
            self.documents[key] = doc
            self.sources[key] = {
                "id": boe_id,
                "archivo": str(path.relative_to(PROJECT)),
                "sha256": hashlib.sha256(data).hexdigest(),
                "xml": f"https://www.boe.es/datosabiertos/api/legislacion-consolidada/id/{boe_id}/texto",
            }
        doc = self.documents[key]
        block = unique(doc.findall(f"./bloque[@id='{anchor}']"), f"{key}#{anchor}")
        editions = []
        for version in block.findall("version"):
            starts = day(version.get("fecha_vigencia"))
            published = day(version.get("fecha_publicacion"))
            change = version.get("id_norma", "")
            require(re.fullmatch(r"BOE-A-\d{4}-\d+", change), f"Versión desconocida: {key}#{anchor}")
            if max(starts, published) <= CUT:
                editions.append((starts, published, change, version))
        require(editions, f"Faltan versiones dentro del corte: {key}#{anchor}")
        return sorted(editions, key=lambda version: version[:3])

    def version(self, key, anchor, *, starts=None, before=CUT + 1):
        choices = [entry for entry in self.versions_for(key, anchor)
                   if entry[0] < before and (starts is None or entry[0] == starts)]
        require(choices, f"Selección sin versión: {key}#{anchor}, {starts=}, {before=}")
        marker = choices[-1][:2]
        start, publication, change, node = unique(
            [item for item in choices if item[:2] == marker], f"Empate de edición: {key}#{anchor}"
        )
        paragraphs = [normalized("".join(p.itertext())) for p in node.iter("p")
                      if p.get("class") != "nota_pie"]
        require(paragraphs, f"Versión sin párrafos: {key}#{anchor} ({start})")
        location = f"{key}#{anchor}@{start}"
        self.versions[location] = {
            "fuente": key, "bloque": anchor, "publicación": publication,
            "vigencia": start, "acto": change,
            "enlace": f"https://www.boe.es/buscar/act.php?id={self.sources[key]['id']}#"
                      f"{anchor}",
        }
        return location, start, paragraphs

    def add(self, name, value, edition, evidence):
        self.facts.append({"nombre": name, "valor": value,
                           "versión": edition[0], "evidencia": evidence})
        return value

    def extract(self, name, edition, pattern, groups=None):
        hits = [match for p in edition[2] for match in re.finditer(pattern, p, re.I)]
        hit = unique(hits, f"{name} en {edition[0]}")
        value = hit[0] if groups is None else [int(hit[g]) for g in groups]
        if groups and len(groups) == 1:
            value = value[0]
        return self.add(name, value, edition, hit[0])

    def match(self, name, edition, pattern):
        matches = [match[0] for p in edition[2] for match in re.finditer(pattern, p, re.I)]
        require(len(matches) <= 1, f"Patrón ambiguo {name} en {edition[0]}")
        return self.add(name, bool(matches), edition, matches[0] if matches else f"sin coincidencia: {pattern}")

    def date(self, name, edition):
        return self.add(name, edition[1], edition, "Atributo fecha_vigencia de la versión")


def extract():
    ev = Evidence()

    receiver_new = ev.version("lcsp", "da-55")
    receiver_old = ev.version("lcsp", "da-55", before=receiver_new[1])
    carrier_old = ev.version("hunosa_2020", "df-7", starts=receiver_old[1])
    carrier_new = ev.version("hunosa_2022", "df-27", starts=receiver_new[1])
    hunt = r"4\. En lo no previsto en los apartados anteriores .*?artículos (\d+) y (\d+) de la ley (\d+)/(\d+), de 8 de noviembre"
    for name, edition in [
        ("hunosaReceptora2020", receiver_old), ("hunosaPortadora2020", carrier_old),
        ("hunosaReceptoraActual", receiver_new), ("hunosaPortadora2022", carrier_new),
    ]:
        ev.extract(name, edition, hunt, (4,))
    ev.extract("hunosaArticulosActuales", receiver_new, hunt, (1, 2))
    ev.extract("hunosaLeyDeLosEncargos", receiver_new,
               r"artículo 33 de la Ley (\d+)/(\d+), de 8 de noviembre", (2,))
    ev.extract("hunosaObjeto32", ev.version("lcsp", "a3-4"),
               r"^Artículo 32\. Encargos .*?medios propios personificados\.")
    ev.extract("hunosaObjeto33", ev.version("lcsp", "a3-5"),
               r"^Artículo 33\. Encargos .*?medios propios personificados\.")
    ev.date("hunosaVigenciaInicial", receiver_old)
    ev.date("hunosaVigenciaActual", receiver_new)
    ev.extract("hunosaAdicion", carrier_old,
               r"Con vigencia indefinida se añade una disposición adicional a la Ley 9/2017")
    ev.extract("hunosaModificacion", carrier_new,
               r"Catorce\. Se modifica la disposición adicional quincuagésima quinta")

    lgs_new = ev.version("lgs", "a17")
    lgs_old = ev.version("lgs", "a17", starts=20040218)
    cite_government = r"orden ministerial, de acuerdo con el procedimiento previsto en el artículo (\d+) de la Ley 50/1997"
    ev.extract("lgsArticuloInicial", lgs_old, cite_government, (1,))
    ev.extract("lgsArticuloActual", lgs_new, cite_government, (1,))
    ev.extract("lgsInformes", lgs_new, r"previo informe de los servicios jurídicos y de la Intervención Delegada correspondiente")
    ev.extract("lgsPublicacion", lgs_new, r'serán objeto de publicación en el "Boletín Oficial del Estado"')
    ev.extract("lgsExcepcionSectorial", lgs_new, r"No será necesaria la promulgación de orden ministerial cuando las normas sectoriales específicas")
    old24 = ev.version("gobierno", "a24", before=20161002)
    new24 = ev.version("gobierno", "a24")
    first26 = ev.version("gobierno", "a26", starts=new24[1])
    latest26 = ev.version("gobierno", "a26")
    ev.extract("gobiernoRubro24Antes", old24, r"^Artículo 24\. (.*)")
    ev.extract("gobiernoRubro24Ahora", new24, r"^Artículo 24\. (.*)")
    ev.extract("gobiernoRubro26Inicial", first26, r"^Artículo 26\. (.*)")
    ev.extract("gobiernoRubro26Ahora", latest26, r"^Artículo 26\. (.*)")
    ev.date("gobiernoRecodificacion", first26)
    ev.date("gobiernoConsultaReformada", latest26)
    ev.extract("gobiernoReformaTituloV", ev.version("lrjsp", "dftercera"), r"Doce\. El Título V queda redactado del siguiente modo")
    ev.extract("gobiernoDTConsulta", ev.version("gobierno", "dt"),
               r"No será necesaria la consulta pública en aquellos procedimientos de elaboración de normas con rango de ley y reglamentos ya iniciados")
    ev.extract("gobiernoAplicacionOrden", ev.version("orden", "pr"),
               r"artículo (\d+) \(actualmente artículo (\d+)\) de la Ley 50/1997", (1, 2))

    lcsp_auction = ev.version("lcsp", "a2-87")
    lec_new = ev.version("lec", "a671")
    lec_old = ev.version("lec", "a671", before=lec_new[1])
    lec_original_referent = ev.version("lec", "a671", before=lcsp_auction[1] + 1)
    lo_dt = ev.version("lo", "dt-9")
    lo_entry = ev.version("lo", "df-38")
    ev.extract("subastaDestino", lcsp_auction, r"derecho que le atribuye el artículo (\d+) de la Ley 1/2000", (1,))
    prior_right = r"podrá el acreedor, en el plazo de los veinte días siguientes al del cierre de la subasta, pedir la adjudicación del bien"
    ev.match("subastaDerechoAcreedorAlOrigen", lec_original_referent, prior_right)
    ev.match("subastaDerechoAcreedorAntes", lec_old, prior_right)
    ev.match("subastaDerechoAcreedorAhora", lec_new, prior_right)
    ev.match("subastaDesignaEjecutado", lec_new, r"el ejecutado, por sí o a propuesta del ejecutante, puede designar una persona")
    ev.match("subastaAlzamientoAInstancia", lec_new, r"a instancia del ejecutado, procederá al alzamiento del embargo")
    ev.date("subastaVigenciaLCSP", lcsp_auction)
    ev.date("subastaVigenciaLECReforma", lec_new)
    ev.date("subastaVigenciaDT", lo_dt)
    ev.date("subastaVigenciaLO", lo_entry)
    ev.extract("subastaReforma671", ev.version("lo", "a2-4"), r"Setenta y tres\. Se modifica el artículo 671")
    ev.extract("subastaCriterioDT", lo_dt, r"procedimientos incoados con posterioridad a su entrada en vigor")
    ev.extract("subastaCadenciaEntrada", lo_entry, r"entrará en vigor a los tres meses de su publicación")

    syndic = ev.version("sindicatura", "dfsegunda")
    lpac_repeal = ev.version("lpac", "ddunica")
    lpac_substitution = ev.version("lpac", "dfcuaa")
    lpac_temporal = ev.version("lpac", "dttercera")
    ev.date("sindicaturaVigenciaOrigen", syndic)
    ev.extract("sindicaturaCitaEstatal", syndic, r"Ley (\d+)/(\d+), de 26 de noviembre", (1, 2))
    ev.extract("sindicaturaCitaAutonomica", syndic,
               r"Ley del Principado de Asturias (\d+)/(\d+), de 13 de marzo", (1, 2))
    ev.match("sindicaturaSupletoriaNoFiscalizadora", syndic,
             r"funciones no fiscalizadoras, serán de aplicación, en defecto de lo previsto en la presente Ley y sus normas de desarrollo")
    ev.match("sindicaturaFiscalizacionReglaSeparada", syndic,
             r"función fiscalizadora de la Sindicatura de Cuentas serán de aplicación con carácter supletorio.*Ley Orgánica 2/1982")
    ev.extract("sindicaturaDerogada", lpac_repeal, r"^a\) Ley (\d+)/(\d+), de 26 de noviembre", (1, 2))
    ev.date("sindicaturaFechaDerogacionGeneral", lpac_repeal)
    ev.match("sindicaturaSustitucionExpresa", lpac_substitution,
             r"se entenderán hechas a la Ley del Procedimiento Administrativo Común de las Administraciones Públicas o a la Ley de Régimen Jurídico del Sector Público, según corresponda")
    ev.date("sindicaturaFechaSustitucion", lpac_substitution)
    reserva = r"instituciones autonómicas análogas al Tribunal de Cuentas y al Defensor del Pueblo, se regirá por lo previsto en su normativa específica"
    ev.match("sindicaturaReservaLPAC", ev.version("lpac", "daquinta"), reserva)
    ev.match("sindicaturaReservaLRJSP", ev.version("lrjsp", "davigesimosegunda"), reserva)
    ev.match("sindicaturaDTIniciados", lpac_temporal, r"procedimientos ya iniciados antes de la entrada en vigor de la Ley")
    ev.match("sindicaturaDTRecursos", lpac_temporal, r"actos y resoluciones dictados con posterioridad a la entrada en vigor de esta Ley se regirán, en cuanto al régimen de recursos")
    return {"corte": CUT, "fuentes": ev.sources, "versiones": ev.versions, "hechos": ev.facts}


def write_lean(records, path):
    lines = ["-- Generado desde XML por extraer_hechos.py.", "namespace Hechos",
             f"def corte : Nat := {records['corte']}"]
    for fact in records["hechos"]:
        value = fact["valor"]
        if isinstance(value, bool):
            data_type, code = "Bool", str(value).lower()
        elif isinstance(value, int):
            data_type, code = "Nat", str(value)
        elif isinstance(value, list):
            data_type, code = "List Nat", str(value)
        elif isinstance(value, str):
            data_type, code = "String", json.dumps(value, ensure_ascii=False)
        else:
            raise ValueError(f"Tipo de hecho desconocido: {fact['nombre']}")
        lines.append(f"-- {fact['versión']}")
        lines.append(f"def {fact['nombre']} : {data_type} := {code}")
    lines.append("end Hechos")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("salida", type=Path)
    args = parser.parse_args()
    args.salida.mkdir(parents=True, exist_ok=True)
    records = extract()
    (args.salida / "hechos.json").write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_lean(records, args.salida / "Hechos.lean")
    print(f"{len(records['hechos'])} hechos de {len(records['versiones'])} ediciones en {len(records['fuentes'])} XML")


if __name__ == "__main__":
    main()
