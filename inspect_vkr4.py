from pathlib import Path
import fitz
p=Path.home()/'Downloads'/'ВКР (4).pdf'
doc=fitz.open(p)
print('pages', doc.page_count)
for i,page in enumerate(doc):
    imgs=page.get_images(full=True)
    text=page.get_text('text')
    caps=[]
    for line in text.splitlines():
        s=line.strip()
        if s.startswith('Рисунок') or s.startswith('Таблица'):
            caps.append(s)
    if imgs or caps:
        print('PAGE', i+1, 'images', len(imgs), 'captions', ' || '.join(caps[:8]))
doc.close()
