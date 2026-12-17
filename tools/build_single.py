"""Gera dist/<slug>/index.html autocontido (CSS inline, imagens e audio em data URI)."""
import base64, io, re, pathlib
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = {'up1': 'uptsl', 'down1': 'downtsl'}
MAXW = {'app-outros-programas.jpg': 480, 'app-montamos-seu-caminho.jpg': 520}

def data_uri(rel):
    f = ROOT / rel
    if f.suffix == '.mp3':
        return 'data:audio/mpeg;base64,' + base64.b64encode(f.read_bytes()).decode()
    im = Image.open(f)
    w = MAXW.get(f.name, 640)
    if im.width > w:
        im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    if f.suffix == '.png':
        im.save(buf, 'PNG', optimize=True); mime = 'image/png'
    else:
        im.convert('RGB').save(buf, 'JPEG', quality=76, optimize=True, progressive=True); mime = 'image/jpeg'
    return f'data:{mime};base64,' + base64.b64encode(buf.getvalue()).decode()

css = (ROOT / 'assets/style.css').read_text()
for src, slug in PAGES.items():
    html = (ROOT / src / 'index.html').read_text()
    html = html.replace('<link rel="stylesheet" href="../assets/style.css">', '<style>\n' + css + '\n</style>')
    html = re.sub(r'\.\./assets/([A-Za-z0-9._-]+)', lambda m: data_uri('assets/' + m.group(1)), html)
    html = html.replace('href="../down1/"', 'href="https://joelhoforte.com.br/downtsl/"')
    assert '../assets' not in html and 'href="../' not in html
    out = ROOT / 'dist' / slug / 'index.html'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html)
    print(out.relative_to(ROOT), round(out.stat().st_size / 1024), 'KB')
