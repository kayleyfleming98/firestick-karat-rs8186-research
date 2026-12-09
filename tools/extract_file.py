import struct, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ext4dump import Ext4, is_dir, iter_dir

def resolve(e, path):
    """Resolve absolute path inside ext4 image to inode number."""
    parts = [p for p in path.split('/') if p]
    ino = 2  # root
    for part in parts:
        inode = e.read_inode(ino)
        mode = struct.unpack('<H', inode[0:2])[0]
        if not is_dir(mode):
            return None
        found = None
        for cino, name, ft in iter_dir(e, ino):
            if name == part:
                found = cino
                break
        if found is None:
            return None
        ino = found
    return ino

def extract(img, path, outroot):
    e = Ext4(img)
    ino = resolve(e, path)
    if ino is None:
        return None
    inode = e.read_inode(ino)
    mode = struct.unpack('<H', inode[0:2])[0]
    size = struct.unpack('<Q', inode[4:12])[0]
    if (mode & 0xF000) == 0xA000:  # symlink
        data = e.read_file(ino, 60)
        return ('symlink', data.split(b'\x00')[0].decode('utf8','replace'))
    data = e.read_file(ino, size)
    out = os.path.join(outroot, path.lstrip('/').replace('/', os.sep))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'wb') as f:
        f.write(data)
    return ('file', len(data))

if __name__ == '__main__':
    img, path, outroot = sys.argv[1], sys.argv[2], sys.argv[3]
    r = extract(img, path, outroot)
    print(r)
