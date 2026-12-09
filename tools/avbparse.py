import struct, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

def align4(n): return (n + 3) & ~3

def parse(path):
    d = open(path, 'rb').read()
    def u32(o): return struct.unpack('>I', d[o:o+4])[0]
    def u64(o): return struct.unpack('>Q', d[o:o+8])[0]
    auth = u64(0x0c); aux = u64(0x14); algo = u32(0x1c)
    desc_off = u64(0x60); desc_size = u64(0x68)
    flags = u32(0x78); rb = u64(0x70)
    rel = d[0x80:0x80+48].split(b'\0')[0].decode('ascii','replace')
    print(f'file={path}')
    print(f'algo={algo} auth_blk={auth} aux_blk={aux} desc_off={desc_off} desc_size={desc_size}')
    print(f'flags=0x{flags:x} rollback_index={rb} release="{rel}"')
    print(f'flags: HASHTREE_DISABLED={bool(flags&1)} VERIFICATION_DISABLED={bool(flags&2)}')
    base = 256 + auth + desc_off
    end = base + desc_size
    while base < end:
        tag = u64(base); following = u64(base+8)
        body = base + 16
        if tag == 0:  # AvbHashDescriptor
            image_size = u64(body); hash_alg = u32(body+8)
            name_len = u32(body+12); salt_len = u32(body+16)
            digest_len = u32(body+20); dflags = u32(body+24)
            p = body + 28
            name = d[p:p+align4(name_len)].rstrip(b'\0').decode('utf8','replace'); p += align4(name_len)
            salt = d[p:p+align4(salt_len)]; p += align4(salt_len)
            digest = d[p:p+align4(digest_len)]
            print(f'  HASH     {name:20s} size={image_size:<12d} digest={digest[:8].hex()}.. flags=0x{dflags:x}')
        elif tag == 2:  # AvbChainPartitionDescriptor
            name_len = u32(body); p = body + 4
            name = d[p:p+align4(name_len)].rstrip(b'\0').decode('utf8','replace'); p += align4(name_len)
            # public_key_len u32 then key, then rollback_index u64 + flags u32 at end
            pk_len = u32(p); p += 4 + align4(pk_len)
            rollback = u64(p); cflags = u32(p+8)
            print(f'  CHAIN    {name:20s} rollback={rollback} flags=0x{cflags:x}')
        elif tag == 3:  # AvbPropertyDescriptor
            klen = u64(body); vlen = u64(body+8); p = body + 16
            key = d[p:p+align4(klen)].rstrip(b'\0').decode('utf8','replace'); p += align4(klen)
            val = d[p:p+align4(vlen)]
            print(f'  PROP     {key} = {val[:80]!r}')
        elif tag == 1:
            print(f'  HASHTREE (deprecated) at {hex(base)}')
        else:
            print(f'  tag={tag} at {hex(base)} size={following}')
        if following == 0: break
        base += 16 + following

parse(sys.argv[1])
