import zipfile, xml.etree.ElementTree as ET
from pathlib import Path

path = Path('TestPlan/Req.docx')
with zipfile.ZipFile(path) as z:
    xml = z.read('word/document.xml').decode('utf-8')
ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
root = ET.fromstring(xml)
texts = []
for p in root.findall('.//w:p', ns):
    parts = [t.text or '' for t in p.findall('.//w:t', ns)]
    txt = ''.join(parts)
    if txt.strip():
        texts.append(txt)
print('\n'.join(texts))
