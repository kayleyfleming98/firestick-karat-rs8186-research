import json, re, sys

BASE = 0xffffffc010000000
syms = json.load(open(r'C:\analysis\kallsyms.json'))
norm = {}
for n, v in syms.items():
    base = re.sub(r'\$[0-9a-f]{32}$', '', n)
    base = re.sub(r'\.cfi_jt$', '', base)
    norm.setdefault(base, []).append((n, v))

want = ['ashmem_ioctl','ashmem_compat_ioctl','ashmem_mmap','ashmem_open','ashmem_release',
        'ashmem_show_fdinfo','ashmem_read_iter','configfs_read_file','configfs_write_bin_file',
        'copy_splice_read','noop_llseek','panic','_stext','_text','_end']
for w in want:
    hits = norm.get(w)
    if hits:
        n, v = hits[0]
        print(f'{w:26s} -> 0x{v-BASE:x}   ({n[:60]})')
    else:
        print(f'{w:26s} NOT FOUND')
