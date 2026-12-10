"""Reúne las pruebas oficiales y sus resultados técnicos por ficha y norma de origen."""
import csv
from collections import defaultdict
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

OUT = Path(__file__).resolve().parent

def read(name):
    with (OUT/name).open(newline='', encoding='utf-8-sig') as source:
        return list(csv.DictReader(source))

def main():
    fichas = {r['ficha']: r for r in read('inventario_fichas.csv')}
    urls = {r['url']: r for r in read('urls_externas.csv')}
    apariciones = defaultdict(list)
    for row in read('apariciones_enlaces.csv'):
        if row['archivo'] in fichas:
            apariciones[row['archivo']].append(row)
    with (OUT/'pruebas_por_ficha.csv').open('w', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['ficha','principal','norma_y_bloque_de_origen','rótulo','función_documentada','url','resultado_técnico','encabezado_oficial','observación'])
        for name, card in fichas.items():
            origins = {tuple(c.split(':')[:2]) for c in card['citas'].split(' | ')}
            for row in apariciones[name]:
                final = urls[row['url']]
                parts = urlsplit(row['url'])
                law = parse_qs(parts.query).get('id',[''])[0]
                origin = (law, parts.fragment) in origins
                title = final['encabezado_ancla_html'] or final['título_ancla_xml'] or final['título_página']
                function = 'origen según registro' if origin else row['función']
                writer.writerow([name,card['principal'],card['citas'],row['rótulo'],function,row['url'],final['resultado'],title,''])
            if not apariciones[name]:
                writer.writerow([name,card['principal'],card['citas'],'','','','','','Sin enlace externo extraído del documento'])
if __name__ == '__main__':
    main()
