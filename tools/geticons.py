import os, re, io, zipfile, logging
logging.disable(logging.CRITICAL)
from loguru import logger
logger.remove()
from androguard.core.apk import APK
from androguard.core.axml import AXMLPrinter
from PIL import Image

APKDIR = r'C:\analysis\apk'
OUT = r'C:\analysis\icons'
os.makedirs(OUT, exist_ok=True)

def pick_path(arsc, rid):
    """resource id -> best apk file path (prefer largest density raster, else xml)"""
    cfgs = list(arsc.get_resolved_res_configs(rid))
    if not cfgs:
        return None
    # score: prefer raster over xml, then density parsed from the path itself
    dens_order = {'ldpi': 120, 'mdpi': 160, 'hdpi': 240, 'xhdpi': 320,
                  'xxhdpi': 480, 'xxxhdpi': 640}
    def score(item):
        cfg, path = item
        is_xml = path.endswith('.xml')
        dens = 0
        for k, v in dens_order.items():
            if k in path:
                dens = max(dens, v)
        return (0 if is_xml else 1, dens)
    cfgs.sort(key=score, reverse=True)
    return cfgs[0][1]

def rid_of_ref(arsc, pkg, ref):
    ref = ref.lstrip('@')
    if re.fullmatch(r'[0-9a-fA-F]{8}', ref):
        return int(ref, 16)
    if '/' in ref:
        t, n = ref.split('/', 1)
        try:
            return arsc.get_id(pkg, t, n)
        except Exception:
            return None
    return None

def decode_image(data):
    try:
        im = Image.open(io.BytesIO(data))
        return im.convert('RGBA')
    except Exception:
        return None

def load_ref(ref, zf, arsc, pkg, depth=0):
    if depth > 6 or not ref:
        return None
    rid = rid_of_ref(arsc, pkg, ref)
    if rid is None:
        return None
    path = pick_path(arsc, rid)
    if not path:
        return None
    try:
        data = zf.read(path)
    except KeyError:
        return None
    if path.endswith('.xml'):
        return adaptive_from_xml(data, zf, arsc, pkg, depth + 1)
    return decode_image(data)

def adaptive_from_xml(xml_bytes, zf, arsc, pkg, depth=0):
    try:
        ax = AXMLPrinter(xml_bytes)
        root = ax.get_xml_obj()
    except Exception:
        return None
    refs = []
    AND = '{http://schemas.android.com/apk/res/android}'
    for el in root.iter():
        if el.tag in ('background', 'foreground', 'monochrome'):
            d = el.get(AND + 'drawable')
            if d:
                refs.append(d)
    if not refs:
        return None
    size = 512
    canvas = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    for ref in refs:
        img = load_ref(ref, zf, arsc, pkg, depth + 1)
        if img:
            canvas.alpha_composite(img.resize((size, size), Image.LANCZOS))
    return canvas

for fn in sorted(os.listdir(APKDIR)):
    if not fn.endswith('.apk'):
        continue
    pkg = fn[:-4]
    path = os.path.join(APKDIR, fn)
    try:
        a = APK(path)
        pkgname = a.get_package()
        arsc = a.get_android_resources()
        zf = zipfile.ZipFile(path)
        axml = AXMLPrinter(a.get_file('AndroidManifest.xml'))
        ref = None
        for el in axml.get_xml_obj().iter():
            if el.tag == 'application':
                ref = el.get('{http://schemas.android.com/apk/res/android}icon')
                break
        img = load_ref(ref, zf, arsc, pkgname) if ref else None
        if img:
            out = os.path.join(OUT, pkg + '.png')
            img.save(out)
            print(f'{pkg}: SAVED {img.size} ref={ref}')
        else:
            print(f'{pkg}: FAILED ref={ref}')
    except Exception as e:
        print(f'{pkg}: ERROR {type(e).__name__} {e}')
