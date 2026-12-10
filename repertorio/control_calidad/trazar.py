"""Relaciona la cola cerrada con el literal que originó cada señal y su dictamen."""
import csv
from collections import defaultdict
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parent
BASE = ROOT / 'ampliacion_500'
COTEJO = BASE / 'cotejo'


def read(path, sep=','):
    with path.open(newline='', encoding='utf-8') as stream:
        return list(csv.DictReader(stream, delimiter=sep))


def evidence(text, citation):
    offset = text.casefold().find(citation.casefold())
    if offset < 0:
        return text
    start = max(0, offset - 75)
    end = min(len(text), offset + len(citation) + 115)
    return ('…' if start else '') + text[start:end] + ('…' if end < len(text) else '')


def main():
    queue = read(BASE / 'total500/cola_de_cotejo.csv')
    signals = defaultdict(list)
    for row in read(COTEJO / 'mesa_de_cotejo.csv'):
        signals[row['pasaje']].append(row)
    decisions = {}
    for path in sorted(COTEJO.glob('*.tsv')):
        for row in read(path, '\t'):
            ident = row['pasaje']
            if ident in decisions:
                raise ValueError(f'Dictamen duplicado: {ident}')
            decisions[ident] = (path, row)
    assert set(decisions) == set(signals) == {q['pasaje'] for q in queue}
    with (OUT / 'trazabilidad_4238.csv').open('w', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['pasaje', 'origen_oficial', 'literal_de_la_cita', 'extracto_de_origen',
                         'destino_candidato_del_detector', 'señal', 'dictamen', 'fundamento',
                         'fuentes_del_dictamen', 'archivo_de_dictamen', 'ficha'])
        for q in queue:
            path, review = decisions[q['pasaje']]
            fiche = ''
            if review['ficha']:
                target = (COTEJO / review['ficha']).resolve()
                if not target.is_file():
                    raise FileNotFoundError(target)
                fiche = target.relative_to(ROOT)
            for s in signals[q['pasaje']]:
                writer.writerow([q['pasaje'], q['boe'], s['cita'], evidence(s['texto'], s['cita']),
                                 s['destino'], s['senal'], review['dictamen'], review['fundamento'],
                                 review['fuentes'], path.relative_to(ROOT), fiche])
    print(f'{len(queue)} pasajes; {sum(map(len, signals.values()))} señales con su dictamen.')

def pilot():
    decisions = read(ROOT / 'estado_segunda_revision.csv')
    source = read(ROOT / 'revision_estructural.csv')
    manifest = read(ROOT / 'seguimiento_536.csv')
    catalog_path = OUT / 'inventario_fichas.csv'
    catalog = {r['ficha']:r for r in read(catalog_path)} if catalog_path.exists() else {}
    keys = ('origen', 'bloque', 'cita', 'ids_piloto', 'avisos')
    with (OUT / 'trazabilidad_piloto.csv').open('w', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['fila_de_revision', *keys, 'origen_oficial', 'literal',
                         'destino_previo', 'dictamen', 'fundamento', 'ficha',
                         'ficha_principal_actual', 'clasificación_actual_de_la_ficha'])
        for idx, (r, s) in enumerate(zip(decisions, source, strict=True), 1):
            if any(r[k] != s[k] for k in keys):
                raise ValueError(f'No se puede asociar la fila {idx} del piloto')
            if r['ficha'] and not (ROOT / r['ficha']).is_file():
                raise FileNotFoundError(r['ficha'])
            writer.writerow([idx, *(r[k] for k in keys),
                             'https://www.boe.es/buscar/act.php?id='+r['origen']+'#'+r['bloque'],
                             evidence(s['texto'], s['cita']), s['destino_previo'],
                             r['dictamen'], r['fundamento_individual'] or ('Fundamento individual en ' + r['ficha'] if r['ficha'] else ''), r['ficha'],
                             catalog.get(r['ficha'], {}).get('principal',''),
                             catalog.get(catalog.get(r['ficha'], {}).get('principal',''), {}).get('categoria','')])
    print(f'{len(decisions)} filas del cotejo del piloto y {len(manifest)} remisiones iniciales.')


if __name__ == '__main__':
    main()
    pilot()
