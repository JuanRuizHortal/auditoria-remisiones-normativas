"""Contrasta el literal del pasaje con las versiones oficiales archivadas del origen."""
import csv
import gzip
import re
import unicodedata
import xml.etree.ElementTree as ET
from collections import defaultdict, Counter
from pathlib import Path
from trazar import ROOT, OUT, BASE, read

CORTE = '20261209'


def normal(text):
    return ' '.join(unicodedata.normalize('NFKC', text).casefold().split())


def main():
    locators = {r['id']: ROOT.parent / r['ruta'] for r in read(BASE/'corpus/inventario.csv')}
    norms = {r['id']:r for r in read(BASE/'corpus/inventario.csv')}
    groups = defaultdict(list)
    for r in read(BASE/'cotejo/mesa_de_cotejo.csv'):
        doc, block, _ = r['pasaje'].split(':')
        groups[doc, block].append(('ampliación', r['pasaje'], r['texto']))
    for i, r in enumerate(read(ROOT/'revision_estructural.csv'), 1):
        groups[r['origen'], r['bloque']].append(('piloto', str(i), r['texto']))
    by_doc = defaultdict(list)
    for (doc, block), rows in groups.items():
        by_doc[doc].append((block, rows))
    stats = Counter()
    with (OUT/'redacciones_origen.csv').open('w', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['edición','identificador','origen','bloque','estado_literal',
                         'primera_publicación_con_literal','última_versión_con_literal',
                         'última_publicación_del_bloque','norma_de_la_última_redacción','caducidad_bloque_xml','vigencia_agotada_norma','situación_origen'])
        for doc, blocks in sorted(by_doc.items()):
            path = locators[doc]
            with (gzip.open if path.suffix=='.gz' else open)(path,'rb') as f:
                nodes = {b.get('id'):b for b in ET.parse(f).iter('bloque')}
            for block, rows in blocks:
                versions = sorted((v for v in nodes[block].findall('version')
                                   if v.get('fecha_publicacion','') <= CORTE
                                   and v.get('fecha_vigencia','') <= CORTE),
                                  key=lambda v:(v.get('fecha_vigencia') or v.get('fecha_publicacion'),v.get('fecha_publicacion')))
                editions = [(v,normal(' '.join(''.join(p.itertext()) for p in v.iter('p')))) for v in versions]
                for kind, ident, literal in dict.fromkeys(rows):
                    needle=normal(literal)
                    hits=[v for v,text in editions if needle and needle in text]
                    state=('coincide en última versión del bloque' if hits and hits[-1] is versions[-1]
                           else 'solo en redacción anterior' if hits else 'sin coincidencia literal íntegra')
                    stats[kind,state]+=1
                    writer.writerow([kind,ident,doc,block,state,
                                     hits[0].get('fecha_publicacion') if hits else '',
                                     hits[-1].get('fecha_publicacion') if hits else '',
                                     versions[-1].get('fecha_publicacion') if versions else '',
                                     versions[-1].get('id_norma') if versions else '',
                                     nodes[block].get('fecha_caducidad',''),norms[doc]['vigencia_agotada_indice'],
                                     'bloque expirado' if '00000000' < nodes[block].get('fecha_caducidad','') <= CORTE else
                                     'norma de vigencia agotada' if norms[doc]['vigencia_agotada_indice']=='S' else 'sin marca de caducidad al corte'])
    print(stats)


if __name__=='__main__':
    main()
