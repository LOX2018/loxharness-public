import sys, zipfile, re
from pathlib import Path
from xml.etree import ElementTree as ET

src = Path(sys.argv[1])
out = Path(sys.argv[2])
ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
with zipfile.ZipFile(src) as z:
    xml = z.read('word/document.xml')
root = ET.fromstring(xml)
lines = []
for p in root.iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p'):
    texts = []
    for node in p.iter():
        if node.tag == '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t':
            texts.append(node.text or '')
        elif node.tag == '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}tab':
            texts.append('\t')
        elif node.tag in ('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}br', '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}cr'):
            texts.append('\n')
    line = ''.join(texts).strip()
    if line:
        lines.append(line)
out.write_text('\n'.join(lines), encoding='utf-8')
print(f'{len(lines)} paragraphs -> {out}')
