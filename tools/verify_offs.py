import struct, sys

data = open(r'C:\analysis\kernel-rs8186.elf', 'rb').read()
KOFF = 0x1c0
KTRUE = 0xffffffc010000000   # stored-pointer / true base
KSIZE = 0x1d70054
BSS_START_OFF = 0x1d80054    # .bss begins (filesz=0 region)

def raw(off):  # OFF -> file offset
    return KOFF + off

def q(off): return struct.unpack_from('<Q', data, raw(off))[0]
def d(off): return struct.unpack_from('<I', data, raw(off))[0]
def s(off, n=64):
    b = data[raw(off):raw(off)+n]
    return b.split(b'\x00')[0]

def in_file(off): return 0 <= off < KSIZE

OFFS = {
 'RANDOM_MISC_FOPS':0x016d7598,'ASHMEM_MISC_FOPS':0x01be0c10,'ASHMEM_FOPS':0x0173f460,
 'ASHMEM_IOCTL':0x0101e53c,'ASHMEM_COMPAT_IOCTL':0x0101e5dc,'ASHMEM_MMAP':0x0100fd14,
 'ASHMEM_OPEN':0x0101af28,'ASHMEM_RELEASE':0x0101af20,'ASHMEM_SHOW_FDINFO':0x01012c70,
 'ASHMEM_READ_ITER':0x01018c44,'CONFIGFS_READ_FILE':0x0101883c,'CONFIGFS_WRITE_BIN_FILE':0x010128b8,
 'COPY_SPLICE_READ':0x0101c2c4,'NOOP_LLSEEK':0x0100aabc,
 'INIT_TASK':0x01a49d40,'INIT_UTS_NS':0x01a48b28,'EMPTY_ZERO_PAGE':0x01c61000,
 'ROOT_TASK_GROUP':0x01c67b80,'SELINUX_BLOB_SIZES':0x017a3340,'SELINUX_ENFORCING':0x01ca12f8,
 'SECURITY_HOOK_HEADS':0x017a2cb0,'KMALLOC_CACHES':0x017a2810,'ANON_PIPE_BUF_OPS':0x015db8a0,
 'SLIDE_RANDOM_BOOT_ID_DATA':0x01b40580,'SLIDE_SYSCTL_BOOTID':0x01cd2a94,
 'SLIDE_LOGGERS_0_1':0x01a3e330,'SLIDE_NFULNL_LOGGER':0x01a3e400,
 'INIT_CRED':0x01a5ad28,'PANIC_SCRATCH':0x01c64dd8,
}

for name, off in OFFS.items():
    loc = 'file' if in_file(off) else ('BSS!' if off >= BSS_START_OFF else 'PAST-END?')
    print('%-28s OFF=0x%08x %s' % (name, off, loc))

print('\n== INIT_TASK comm check (expect "swapper/0" at +0x6f8) ==')
off = OFFS['INIT_TASK']
print('comm:', s(off + 0x6f8, 16))
print('tasks.next/prev @+0x440:', hex(q(off+0x440)), hex(q(off+0x448)))
print('cred @+0x6e0/+0x6e8:', hex(q(off+0x6e0)), hex(q(off+0x6e8)))
print('pid @+0x540:', d(off+0x540), 'tgid:', d(off+0x544))

print('\n== INIT_CRED check ==')
off = OFFS['INIT_CRED']
print('usage:', d(off), 'uid/gid region +4..+0x24:', data[raw(off)+4:raw(off)+0x28].hex())
print('caps +0x28:', hex(q(off+0x28)), hex(q(off+0x30)))
print('user_ns +0x80:', hex(q(off+0x80)))

print('\n== INIT_UTS_NS check (expect "Linux" sysname) ==')
off = OFFS['INIT_UTS_NS']
print('sysname:', s(off, 70))
print('nodename:', s(off+65, 70))
print('release :', s(off+130, 70))
print('version :', s(off+195, 70))
print('machine :', s(off+260, 70))

print('\n== SELINUX_ENFORCING ==')
off = OFFS['SELINUX_ENFORCING']
print('value:', hex(d(off)), 'neighbors:', [hex(d(off+i*4)) for i in range(-2,6)])

print('\n== EMPTY_ZERO_PAGE (expect zeros) ==')
off = OFFS['EMPTY_ZERO_PAGE']
blk = data[raw(off):raw(off)+256]
print('nonzero bytes in first 256:', sum(1 for b in blk if b))

print('\n== SELINUX_BLOB_SIZES (6 ints) ==')
off = OFFS['SELINUX_BLOB_SIZES']
print([d(off+i*4) for i in range(8)])

print('\n== KMALLOC_CACHES (expect zeros pre-boot) ==')
off = OFFS['KMALLOC_CACHES']
blk = data[raw(off):raw(off)+256]
print('nonzero qwords:', sum(1 for i in range(0,256,8) if q(off+i)))

print('\n== SECURITY_HOOK_HEADS ==')
off = OFFS['SECURITY_HOOK_HEADS']
blk = data[raw(off):raw(off)+128]
print('nonzero qwords:', sum(1 for i in range(0,128,8) if q(off+i)))

print('\n== ANON_PIPE_BUF_OPS ==')
off = OFFS['ANON_PIPE_BUF_OPS']
for i in range(6):
    print('  +0x%x: 0x%x' % (i*8, q(off+i*8)))

print('\n== PANIC_SCRATCH ==')
off = OFFS['PANIC_SCRATCH']
print(repr(s(off, 64)))

print('\n== SLIDE offsets ==')
for n in ('SLIDE_RANDOM_BOOT_ID_DATA','SLIDE_SYSCTL_BOOTID','SLIDE_LOGGERS_0_1','SLIDE_NFULNL_LOGGER'):
    off = OFFS[n]
    print('%-26s 0x%x' % (n, q(off) if in_file(off) else -1))
