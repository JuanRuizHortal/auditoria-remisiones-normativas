"""Escanea una muestra del XML consolidado y genera pruebas Lean verificables."""
from collections import Counter
from datetime import date
import csv
from hashlib import sha256
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
DAY = 20261209
BOE = "https://www.boe.es"
KEYS = {
    "ley 30/1992": "BOE-A-1992-26318",
    "ley 30/2007": "BOE-A-2007-18874",
    "ley 7/2007": "BOE-A-2007-7788",
    "real decreto legislativo 3/2011": "BOE-A-2011-17887",
    "ley 39/2015": "BOE-A-2015-10565",
    "ley 40/2015": "BOE-A-2015-10566",
    "real decreto legislativo 5/2015": "BOE-A-2015-11719",
    "ley 9/2017": "BOE-A-2017-12902",
    "ley 38/2003": "BOE-A-2003-20977",
    "ley 19/2013": "BOE-A-2013-12887",
    "ley orgánica 7/1981": "BOE-A-1982-634",
    "ley 33/2003": "BOE-A-2003-20254",
}
# Fechas cotejadas con el texto de la disposición derogatoria y la entrada
# en vigor. Para Ley 30/1992 subsistieron temporalmente algunos preceptos
# electrónicos hasta 2021. El corte del piloto es posterior a esa excepción.
ENDS = {
    "BOE-A-1992-26318": (20161002, "BOE-A-2015-10565", "ddunica"),
    "BOE-A-2011-17887": (20180309, "BOE-A-2017-12902", "dd"),
    "BOE-A-2007-7788": (20151101, "BOE-A-2015-11719", "ddunica"),
    "BOE-A-2007-18874": (20111216, "BOE-A-2011-17887", "ddunica"),
}
# Fuentes derogadas ajenas a las reglas confirmadas de arriba. Se archivan,
# pero no se integran como emisoras de remisiones vigentes.
HISTORICAL_ONLY = {"BOE-A-1986-6539", "BOE-A-2003-21615"}
ASTURIAS = {"BOE-A-1982-634","BOE-A-1986-6539","BOE-A-1991-7960","BOE-A-1995-10633",
            "BOE-A-1998-23234","BOE-A-2000-3764","BOE-A-2004-11644","BOE-A-2006-18906",
            "BOE-A-2013-8930","BOE-A-2018-14293","BOE-A-2019-7841","BOE-A-2022-11962","BOE-A-2023-10348"}
NORM = re.compile(r"\b(?:ley orgánica|ley|real decreto legislativo|real decreto-ley|real decreto)\s+\d+/\d{4}\b", re.I)
ART = r"(\d+(?:\s+(?:bis|ter|quáter|quater|quinquies|sexies|septies|octies|nonies|decies))?)"
INTERNAL = re.compile(r"\bartículo\s+"+ART+r"(?:\.\d+)?\s+de\s+(?:esta(?: misma)?\s+ley(?: orgánica)?|este(?: mismo)?\s+(?:real decreto(?:-ley)?|texto refundido|decreto legislativo))\b",re.I)
BEFORE_NORM = re.compile(r"\bartículo\s+"+ART+r"(?:\.\d+)?\s+(?:de la|del)\s*$",re.I)
MONTHS=dict(zip("enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split(),range(1,13)))
SIGNED={"BOE-A-1992-26318":19921126,"BOE-A-2011-17887":20111114,
        "BOE-A-2007-7788":20070412,"BOE-A-2007-18874":20071030,
        "BOE-A-2015-10565":20151001,"BOE-A-2015-10566":20151001,
        "BOE-A-2015-11719":20151030,"BOE-A-2017-12902":20171108,
        "BOE-A-2003-20977":20031117,"BOE-A-2013-12887":20131209,
        "BOE-A-1982-634":19811230,"BOE-A-2003-20254":20031103}
DATED=re.compile(r",\s+de\s+(\d{1,2})\s+de\s+("+"|".join(MONTHS)+r")\b",re.I)
TITLE = re.compile(r"^artículo\s+"+ART+r"\.?$",re.I)

def clean(text):
    return " ".join(text.split())

def parse(path):
    blocks=[]
    labels=set()
    root=ET.parse(path)
    for block in root.findall(".//bloque"):
        if block.get("tipo")!="precepto":
            continue
        versions=[v for v in block.findall("version") if v.get("fecha_vigencia","").isdigit()
                  and int(v.get("fecha_vigencia"))<=DAY]
        if not versions:
            continue
        version=max(versions,key=lambda v:(v.get("fecha_vigencia"),v.get("fecha_publicacion","")))
        immediate=[clean("".join(p.itertext())) for p in version.findall("p")
                   if p.get("class") not in {"nota_pie","articulo","titulo","centro"}]
        heading=clean(block.get("titulo",""))
        article=TITLE.fullmatch(heading)
        if article:
            labels.add(article[1].casefold())
        if re.match(r"^(?:\(?derogad[oa]\)?|\(?suprimid[oa]\)?|\(?anulad[oa]\)?)\.?$", " ".join(immediate),re.I):
            continue
        key=block.get("id","")
        # No atribuir automáticamente a la ley portadora citas que aparecen
        # dentro de textos modificativos, derogatorios o transitorios.
        if key.startswith(("dt","dd","df")):
            continue
        blocks.append((key,heading,version,immediate))
    return labels,blocks

def outside_quotes(paragraphs):
    """Descarta texto entre comillas angulares, también cuando abarca varios párrafos."""
    depth=0
    for paragraph in paragraphs:
        visible=[]
        for char in paragraph:
            if char=="«":
                depth+=1
                visible.append(" ")
            elif char=="»" and depth:
                depth-=1
                visible.append(" ")
            elif not depth:
                visible.append(char)
        yield paragraph,"".join(visible)


def references(paragraph):
    for match in INTERNAL.finditer(paragraph):
        yield (None,match[1].casefold(),match[0],None)
    for match in NORM.finditer(paragraph):
        key=clean(match[0]).casefold()
        prefix=BEFORE_NORM.search(paragraph[:match.start()])
        target=KEYS.get(key,"?"+key)
        dated=DATED.match(paragraph[match.end():])
        citada=None
        if target in SIGNED and dated:
            year=int(key.rsplit("/",1)[1])
            month=MONTHS[dated[2].casefold()]
            try:
                citada=int(date(year,month,int(dated[1])).strftime("%Y%m%d"))
            except ValueError:
                pass
        yield (target,prefix[1].casefold() if prefix else None,match[0],citada)

def main():
    catalog={}
    blocks={}
    manifest=[]
    for path in sorted((ROOT/"fuentes").glob("*.xml")):
        labels, items = parse(path)
        if items or labels:
            ident=path.stem
            catalog[ident]=labels
            blocks[ident]=items
            manifest.append({"id":ident,"ambito":"Asturias" if ident in ASTURIAS else "Estatal",
                             "archivo":str(path.relative_to(ROOT)),"sha256":sha256(path.read_bytes()).hexdigest(),
                             "preceptos_en_escaneo":len(items)})
    records=[]
    for ident, items in blocks.items():
        if ident in HISTORICAL_ONLY or ident in ENDS:
            continue
        for anchor,heading,version,paragraphs in items:
            for paragraph,visible in outside_quotes(paragraphs):
                for target,article,literal,cited_date in references(visible):
                    target=target or ident
                    if target not in catalog:
                        outcome="destinoNoVerificable"
                    elif target in ENDS and DAY>=ENDS[target][0]:
                        outcome="destinoDerogado"
                    elif article and article not in catalog[target]:
                        outcome="articuloNoEncontrado"
                    else:
                        outcome="compatible"
                    records.append({"id":f"R{len(records)+1:04d}","origen":ident,"bloque":anchor,
                                    "titulo":heading,"vigencia_version":int(version.get("fecha_vigencia")),
                                    "texto":paragraph,"cita":literal,"destino":target,"articulo":article,
                                    "estado":outcome,"fecha_citada":cited_date,"fecha_oficial":SIGNED.get(target),
                                    "fecha_discordante":cited_date is not None and cited_date!=SIGNED.get(target),
                                    "origen_boe":f"{BOE}/buscar/act.php?id={ident}#{anchor}",
                                    "derogacion_boe":f"{BOE}/diario_boe/txt.php?id={ENDS[target][1]}" if target in ENDS else ""})
    known=sorted({r[k] for r in records for k in ("origen","destino") if r[k] in catalog})
    # Los identificadores numéricos evitan reducir comparaciones de cadenas
    # miles de veces en el núcleo de Lean. Los JSON conservan los ID del BOE.
    ids={ident:i for i,ident in enumerate(known,1)}
    article_ids={a:i for i,a in enumerate(sorted(set().union(*catalog.values())),1)}
    lines=["import Auditoria","open Auditoria","","def corpus : List (Nat × Norma) := ["]
    for ident in known:
        end=f"some {ENDS[ident][0]}" if ident in ENDS else "none"
        articles=", ".join(str(article_ids[a]) for a in sorted(catalog[ident]))
        lines.append(f'  ({ids[ident]}, ⟨{end}, [{articles}]⟩), -- {ident}')
    lines+=["]",""]
    for row in records:
        article=f"some {article_ids.get(row['articulo'],0)}" if row["articulo"] else "none"
        lines += [f'/-- {row["origen"]}#{row["bloque"]} → {row["destino"]}. -/',
                  f'theorem {row["id"]} : comprobar corpus {DAY} '
                  f'⟨{ids[row["origen"]]}, {row["vigencia_version"]}, {ids.get(row["destino"],0)}, {article}⟩'
                  f' = .{row["estado"]} := by decide']
        if row["fecha_discordante"]:
            lines.append(f'theorem {row["id"]}_fecha : fechaDiscordante {row["fecha_citada"]} '
                         f'{row["fecha_oficial"]} = true := by decide')
    (ROOT/"Comprobaciones.lean").write_text("\n".join(lines)+"\n")
    (ROOT/"inventario.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n")
    (ROOT/"remisiones.json").write_text(json.dumps(records,ensure_ascii=False,indent=2)+"\n")
    with (ROOT/"remisiones.csv").open("w",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=records[0])
        writer.writeheader()
        writer.writerows(records)
    print("XML:",len(manifest),Counter(x["ambito"] for x in manifest))
    print("Remisiones:",len(records),dict(Counter(r["estado"] for r in records)))
    for row in records:
        if row["estado"] in {"destinoDerogado","articuloNoEncontrado"}:
            print(row["id"],row["origen"],row["bloque"],row["destino"],row["articulo"],row["texto"][:240])

if __name__=="__main__":
    main()
