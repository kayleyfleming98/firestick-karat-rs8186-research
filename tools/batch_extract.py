import struct, sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ext4dump import Ext4, is_dir, iter_dir
from extract_file import resolve

img, listfile, outroot = sys.argv[1], sys.argv[2], sys.argv[3]
e = Ext4(img)
paths = [l.strip() for l in open(listfile, encoding='utf8') if l.strip()]
ok = fail = 0
for path in paths:
    try:
        ino = resolve(e, path)
        if ino is None:
            print('MISS', path); fail += 1; continue
        inode = e.read_inode(ino)
        mode = struct.unpack('<H', inode[0:2])[0]
        size = struct.unpack('<Q', inode[4:12])[0]
        if (mode & 0xF000) == 0xA000:
            data = e.read_file(ino, 60).split(b'\x00')[0]
            content = ('SYMLINK -> ' + data.decode('utf8','replace') + '\n').encode()
        else:
            content = e.read_file(ino, size)
        out = os.path.join(outroot, path.lstrip('/').replace('/', os.sep))
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, 'wb') as f:
            f.write(content)
        ok += 1
    except Exception as ex:
        print('ERR ', path, ex); fail += 1
print(f'done ok={ok} fail={fail}')
