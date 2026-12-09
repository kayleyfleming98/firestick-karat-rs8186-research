import struct, sys, os
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

BS = 4096

class Ext4:
    def __init__(self, path):
        self.f = open(path, 'rb')
        h = self.f.read(2048)
        sb = h[1024:2048]
        self.inodes_count = struct.unpack('<I', sb[0:4])[0]
        self.blocks_count = struct.unpack('<I', sb[4:8])[0]
        self.log_bs = struct.unpack('<I', sb[24:28])[0]
        self.inode_size = struct.unpack('<H', sb[0x58:0x5a])[0]
        self.desc_size = struct.unpack('<H', sb[0xFE:0x100])[0] or 32
        self.inode_table_bg0 = None
        self.groups = self.blocks_count // (BS * 8 * (self.desc_size // 32)) if False else None
        # blocks per group = block_size*8
        self.bpg = BS * 8
        self.ngroups = (self.blocks_count + self.bpg - 1) // self.bpg
        self.gdt_off = BS if self.log_bs == 0 else (1024 << self.log_bs)
        # read group descriptors lazily
        self._gd = {}
        self.f.seek(self.gdt_off)
        raw = self.f.read(self.ngroups * self.desc_size)
        for g in range(self.ngroups):
            o = g * self.desc_size
            self._gd[g] = struct.unpack('<III', raw[o:o+12])  # bitmap_blk, inode_bitmap_blk, inode_table_blk (lo)

    def block(self, n):
        self.f.seek(n * BS)
        return self.f.read(BS)

    def inode_locate(self, ino):
        g = (ino - 1) // (self.inodes_count // self.ngroups if self.ngroups else 1)
        # inodes per group = inodes_count/ngroups
        ipg = (self.inodes_count + self.ngroups - 1) // self.ngroups
        g = (ino - 1) // ipg
        idx = (ino - 1) % ipg
        itable = self._gd[g][2]
        return itable * BS + idx * self.inode_size

    def read_inode(self, ino):
        self.f.seek(self.inode_locate(ino))
        return self.f.read(self.inode_size)

    def extent_blocks(self, inode):
        # i_block at offset 0x28, 60 bytes
        ib = inode[0x28:0x28+60]
        magic, entries, max_, depth = struct.unpack('<HHHH', ib[:8])
        if magic != 0xf30a:
            return []  # not extents (inline/small)
        out = []
        def walk(off, dep):
            hdr = struct.unpack('<HHHH', off[:8])
            magic, entries, max_, depth = hdr
            for i in range(entries):
                if dep == 0:
                    ee_block, ee_len, ee_hi, ee_lo = struct.unpack('<IHHI', off[12+i*12:24+i*12])
                    phys = (ee_hi << 32) | ee_lo
                    out.append((ee_block, phys, ee_len))
                else:
                    ei_block, ei_lo, ei_hi = struct.unpack('<IIH', off[12+i*12:24+i*12])
                    ei = (ei_hi << 32) | ei_lo
                    walk_buf = self.block(ei)
                    walk(walk_buf, dep-1)
        walk(ib, depth)
        out.sort()
        return out

    def read_file(self, ino, size):
        inode = self.read_inode(ino)
        i_size = struct.unpack('<Q', inode[4:12])[0]
        mode = struct.unpack('<H', inode[0:2])[0]
        size = min(size if size else i_size, i_size)
        data = bytearray()
        if (mode & 0xF000) == 0xA000:  # symlink fast
            return inode[0x28:0x28+60][:size]
        for lb, phys, ln in self.extent_blocks(inode):
            need = size - len(data)
            if need <= 0: break
            take = min(need, ln * BS)
            self.f.seek(phys * BS)
            chunk = self.f.read(take)
            data += chunk
            if len(chunk) < take: break
        return bytes(data[:size])

def is_dir(mode): return (mode & 0xF000) == 0x4000
def dtype_name(t):
    return {1:'file',2:'dir',7:'symlink',8:'reg?',0:'unknown'}.get(t,'?')

def iter_dir(e, ino):
    data = e.read_file(ino, 0)
    pos = 0
    while pos + 8 <= len(data):
        ino_d, rec_len, name_len, ftype = struct.unpack('<IHBb', data[pos:pos+8])
        if rec_len < 8 or rec_len > len(data) - pos: break
        name = data[pos+8:pos+8+name_len].decode('utf8','replace')
        if name not in ('.','..') and ino_d:
            yield ino_d, name, ftype
        pos += rec_len

def main():
    img = sys.argv[1] if len(sys.argv)>1 else r'C:\analysis\images\system.img'
    e = Ext4(img)
    print(f'inodes={e.inodes_count} blocks={e.blocks_count} inode_size={e.inode_size} groups={e.ngroups}')
    out = open(r'C:\analysis\system-manifest.txt','w',encoding='utf8')
    count = 0
    stack = [(2, '')]
    while stack:
        ino, path = stack.pop()
        try:
            inode = e.read_inode(ino)
            mode = struct.unpack('<H', inode[0:2])[0]
            size = struct.unpack('<Q', inode[4:12])[0]
        except Exception as ex:
            continue
        if is_dir(mode):
            for cino, name, ft in iter_dir(e, ino):
                p = f'{path}/{name}'
                count += 1
                try:
                    ci = e.read_inode(cino)
                    cm = struct.unpack('<H', ci[0:2])[0]
                    cs = struct.unpack('<Q', ci[4:12])[0]
                    out.write(f'{"d" if is_dir(cm) else "f"} {cs:>10} {p}\n')
                    if is_dir(cm): stack.append((cino, p))
                except Exception:
                    out.write(f'?          {p}\n')
        else:
            out.write(f'f {size:>10} {path}\n')
    out.close()
    print(f'{count} entries -> system-manifest.txt')

main()
