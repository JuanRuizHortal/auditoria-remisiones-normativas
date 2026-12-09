"""Selección trazable y descarga de normas del BOE para el piloto ampliado."""
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date
import json
from pathlib import Path
import re
import subprocess
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parent
PILOT=ROOT.parent
XML=ROOT/"fuentes"
DAY="20261209"
MONTHS=dict(zip("enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split(),range(1,13)))
DATED=re.compile(r",\s+de\s+(\d{1,2})\s+de\s+("+"|".join(MONTHS)+r")\b",re.I)
NUM=re.compile(r"\b\d+/\d{4}\b")
SUBJECT=re.compile(r"contrat|subvenci|procedimiento administrativo|régimen jurídico|sector público|transparencia|buen gobierno|empleo público|función pública|seguridad social|prestaci|presupuest|hacienda|interoperabilidad|servicios sociales",re.I)

def clean(text):
    return " ".join(text.casefold().split())

def index_data():
    data={}
    for path in sorted(ROOT.glob("indice_boe*.json")):
        try:
            records=json.loads(path.read_bytes())["data"]
        except (ValueError, KeyError) as error:
            print("Índice omitido",path.name,error)
            continue
        if not isinstance(records,list):
            continue
        data.update((r["identificador"],r) for r in records)
    return data

def territory(row):
    if not row:
        return None
    if row["ambito"]["codigo"]=="1":
        return "Estado"
    return "Asturias" if "Principado de Asturias" in row["departamento"]["texto"] else row["departamento"]["texto"]

def aliases(index):
    d=defaultdict(list)
    for row in index.values():
        n=row.get("numero_oficial","")
        if NUM.fullmatch(n):
            key=clean(f"{row['rango']['texto']} {n}")
            d[key].append(row)
    return d

def date_in_citation(text, end, number):
    match=DATED.match(text[end:])
    if not match:
        return None
    try:
        return date(int(number.rsplit("/",1)[1]), MONTHS[match[2].casefold()], int(match[1])).strftime("%Y%m%d")
    except ValueError:
        return None

def resolve(label, context, end, db, cited_date=None):
    key=clean(label)
    candidates=db.get(key,[])
    if not candidates:
        return None,"fuera_del_indice"
    date_cited=cited_date or date_in_citation(context,end,key)
    if date_cited:
        same=[r for r in candidates if r["fecha_disposicion"]==date_cited]
        if len(same)==1:
            return same[0],"identificador_y_fecha"
        if same:
            candidates=same
    # El territorio solo se toma de la cita misma, nunca de la ley de origen.
    near=context[end:end+95]
    local=bool(re.match(r"[^;.]{0,20}(?:,\s*)?del Principado de Asturias",near,re.I)) or bool(re.search(r"del Principado de Asturias",label,re.I))
    if local:
        ast=[r for r in candidates if territory(r)=="Asturias"]
        if len(ast)==1:
            return ast[0],"territorio_explicito"
    if len(candidates)==1:
        return candidates[0],"identificador_unico"
    return None,"varios_candidatos"

def select(index):
    base={p.stem for p in (PILOT/"fuentes").glob("*.xml")}
    keep={"BOE-A-2008-2389","BOE-A-2015-5675","BOE-A-2008-3176","BOE-A-2019-13558"}
    def priority(r):
        score=len(SUBJECT.findall(r["titulo"]))
        return (r["identificador"] in (base|keep),bool(score),
                r.get("vigencia_agotada")!="S",score,r.get("fecha_disposicion",""),r["identificador"])
    return {area:sorted((r for r in index.values() if territory(r)==area
                         and r.get("fecha_vigencia","")<=DAY),key=priority,reverse=True)
            for area in ("Estado","Asturias")}

def pending(db):
    output=[]
    for row in json.loads((ROOT/"remisiones_piloto_inicial.json").read_text()):
        if row["estado"]!="destinoNoVerificable":
            continue
        text=row["texto"]
        position=text.casefold().find(row["cita"].casefold())
        target,reason=resolve(row["cita"],text,position+len(row["cita"]) if position>=0 else 0,db,
                              str(row["fecha_citada"]) if row.get("fecha_citada") else None)
        output.append({"id_inicial":row["id"],"origen":row["origen"],"bloque":row["bloque"],
                       "cita":row["cita"],"motivo":reason,
                       "destino":target["identificador"] if target else None,
                       "texto":text,"fecha_version":row["vigencia_version"]})
    assert len(output)==536
    return output

def local_path(ident):
    prev=PILOT/"fuentes"/f"{ident}.xml"
    return prev if prev.exists() else XML/f"{ident}.xml"

def usable(path):
    if not path.exists():
        return False
    try:
        root=ET.parse(path)
        return root.find(".//bloque") is not None
    except ET.ParseError:
        return False

def download(ident):
    path=local_path(ident)
    if usable(path):
        return ident,True
    if path.parent!=XML:
        path=XML/path.name
    tmp=path.with_suffix(".part")
    url=f"https://www.boe.es/datosabiertos/api/legislacion-consolidada/id/{ident}/texto"
    cmd=["curl","-sL","--fail","--retry","1","--max-time","14","-H","Accept: application/xml",url,"-o",str(tmp)]
    if subprocess.run(cmd,check=False).returncode or not usable(tmp):
        return ident,False
    tmp.replace(path)
    return ident,True

def main():
    XML.mkdir(exist_ok=True)
    index=index_data()
    ranked=select(index)
    overdue=pending(aliases(index))
    (ROOT/"resolucion_inicial.json").write_text(json.dumps(overdue,ensure_ascii=False,indent=2)+"\n")
    print("Índice",len(index),"pendientes",Counter(x["motivo"] for x in overdue),flush=True)
    extra=list(dict.fromkeys(r["destino"] for r in overdue if r["destino"]))
    quota={"Estado":130,"Asturias":70}
    corpus={}
    failed=[]
    with ThreadPoolExecutor(max_workers=10) as pool:
        ids=[r["identificador"] for area,rows in ranked.items() for r in rows[:quota[area]]] + extra
        statuses=dict(pool.map(download,dict.fromkeys(ids)))
        print("Primera tanda",sum(statuses.values()),"XML utilizables de",len(statuses),flush=True)
        for area,rows in ranked.items():
            current=[]
            for row in rows:
                ident=row["identificador"]
                if ident not in statuses:
                    _,statuses[ident]=download(ident)
                if statuses[ident]:
                    current.append(ident)
                if len(current)==quota[area]:
                    break
            corpus[area]=current
        failed=[i for i,ok in statuses.items() if not ok]
    assert all(len(corpus[k])==n for k,n in quota.items()),{k:len(v) for k,v in corpus.items()}
    (ROOT/"seleccion.json").write_text(json.dumps({"fuentes":corpus,"destinos_adicionales":[x for x in extra if statuses[x]],
                                                   "descargas_fallidas":failed},ensure_ascii=False,indent=2)+"\n")
    print("Corpus final",{k:len(v) for k,v in corpus.items()},"destinos auxiliares utilizables",sum(statuses[x] for x in extra),flush=True)

if __name__=="__main__":
    main()
