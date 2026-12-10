"""Verifica que los índices de control describen los mismos documentos y dictámenes."""
import csv
import re
from collections import Counter
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parent

def load(base):
    with (OUT/base).open(encoding='utf-8-sig', newline='') as source:
        return list(csv.DictReader(source))

def unique(rows, key):
    keys = [r[key] for r in rows]
    if len(set(keys)) != len(keys):
        raise ValueError(f'Fila duplicada en {key}')
    return set(keys)

def main():
    cards=load('inventario_fichas.csv')
    physical=unique(cards,'ficha')
    canonical={r['ficha'] for r in cards if r['principal']==r['ficha']}
    assert canonical=={r['principal'] for r in cards}
    assert all((ROOT/s).is_file() for s in physical)
    for filename in ['registro_juridico.csv','cadena_documental.csv']:
        assert unique(load(filename),'ficha')==physical, filename
    assert {r['ficha'] for r in load('pruebas_por_ficha.csv')}==physical
    index=(ROOT/'ampliacion_500/cotejo/INDICE_POR_NORMA.md').read_text()
    groups=re.findall(r'^.*? · (?:BOE|BOPA) · (\d{4}-\d{2}-\d{2}) · \[(BOE-A-[^\]]+)\]',index,flags=re.M)
    assert groups and len({r[1] for r in groups})==len(groups)
    assert [r[0] for r in groups]==sorted([r[0] for r in groups],reverse=True)
    signals=load('trazabilidad_4238.csv')
    passages={r['pasaje'] for r in signals}
    assert len(passages)==4238
    for r in signals:
        assert r['fundamento'] and r['dictamen'] and (not r['ficha'] or r['ficha'] in physical)
    pilot=load('trazabilidad_piloto.csv')
    assert len(unique(pilot,'fila_de_revision'))==630
    assert all(r['fundamento'] and (not r['ficha'] or r['ficha'] in physical) for r in pilot)
    originals=load('redacciones_origen.csv')
    assert Counter((r['edición'],r['identificador']) for r in originals)==Counter(
        [('ampliación',k) for k in passages]+[('piloto',r['fila_de_revision']) for r in pilot])
    assert all(r['estado_literal']=='coincide en última versión del bloque' for r in originals)
    urls=unique(load('urls_externas.csv'),'url')
    uses=load('apariciones_enlaces.csv')
    assert urls=={r['url'] for r in uses}
    assert all(r['resultado']=='existe' for r in load('enlaces_locales.csv'))
    print(f'{len(physical)} documentos, {len(canonical)} principales, {len(groups)} grupos en orden cronológico.')
    print(f'{len(passages)} pasajes, {len(signals)} señales y {len(pilot)} filas del piloto con trazabilidad.')
    print(f'{len(urls)} URL únicas conciliadas con {len(uses)} apariciones. Todas las rutas internas inventariadas existen.')

if __name__=='__main__':
    main()
