import sys, os, brotli

BLOCK = 4096

def rangeset(s):
    nums = [int(x) for x in s.split(',')]
    assert len(nums) == nums[0] + 1, f'rangeset parse error: {s}'
    return [(nums[i], nums[i+1]) for i in range(1, len(nums), 2)]

def convert(tlist_path, dat_path, out_path):
    commands = []
    with open(tlist_path) as f:
        version = int(f.readline())
        new_blocks = int(f.readline())
        f.readline(); f.readline()  # stash lines (v>=2)
        for line in f:
            parts = line.split()
            if not parts: continue
            cmd = parts[0]
            if cmd in ('new', 'zero', 'erase'):
                commands.append((cmd, rangeset(parts[1])))
    print(f'{os.path.basename(out_path)}: v{version} blocks={new_blocks} commands={len(commands)}')
    nd = open(dat_path, 'rb')
    out = open(out_path, 'wb')
    zero_blk = b'\0' * BLOCK
    written = 0
    for cmd, ranges in commands:
        for start, end in ranges:
            n = end - start
            if cmd == 'zero' or cmd == 'erase':
                out.seek(start * BLOCK)
                for _ in range(n):
                    out.write(zero_blk)
            else:  # new
                out.seek(start * BLOCK)
                remaining = n * BLOCK
                while remaining > 0:
                    chunk = nd.read(min(1 << 22, remaining))
                    if not chunk:
                        raise IOError(f'new.dat exhausted at out block {start}')
                    out.write(chunk)
                    remaining -= len(chunk)
            written += n
    out.truncate(new_blocks * BLOCK)
    out.close(); nd.close()
    print(f'  wrote {written} blocks ({written*BLOCK/1e9:.2f} GB)')

if __name__ == '__main__':
    base = r'C:\analysis\firmware\RS8186-extracted'
    outdir = r'C:\analysis\images'
    os.makedirs(outdir, exist_ok=True)
    for part in ('system', 'vendor', 'product'):
        br = os.path.join(base, f'{part}.new.dat.br')
        dat = os.path.join(base, f'{part}.new.dat')
        if not os.path.exists(dat):
            print(f'decompressing {part}...')
            brotli.decompress(open(br,'rb').read()) if False else None
            data = brotli.decompress(open(br,'rb').read())
            open(dat,'wb').write(data)
            print(f'  {part}.new.dat = {len(data)/1e6:.0f} MB')
        convert(os.path.join(base, f'{part}.transfer.list'), dat, os.path.join(outdir, f'{part}.img'))
