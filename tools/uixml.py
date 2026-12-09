import re, sys
x = open(sys.argv[1], encoding='utf8', errors='replace').read()
for m in re.finditer(r'<node[^>]*>', x):
    tag = m.group(0)
    cls = re.search(r'class="([^"]+)"', tag)
    txt = re.search(r'text="([^"]*)"', tag)
    b = re.search(r'bounds="([^"]*)"', tag)
    clk = re.search(r'clickable="([^"]*)"', tag)
    clsname = cls.group(1).split('.')[-1] if cls else ''
    t = txt.group(1) if txt else ''
    if clsname in ('EditText', 'Button', 'CheckedTextView', 'Switch') or (t.strip() and clk and clk.group(1) == 'true'):
        print(f'{clsname:16s} | {t[:60]:62s} | {b.group(1) if b else ""}')
