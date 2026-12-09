import re, sys
x = open(sys.argv[1], encoding='utf8', errors='replace').read()
for m in re.finditer(r'<node[^>]*class="android.widget.EditText"[^>]*>', x):
    tag = m.group(0)
    f = re.search(r'focused="(\w+)"', tag)
    t = re.search(r'text="([^"]*)"', tag)
    print('focused=', f.group(1) if f else '?', '| text=', t.group(1) if t else '')
