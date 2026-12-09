import struct
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from capstone.arm64 import ARM64_OP_IMM, ARM64_OP_MEM

data = open(r'C:\analysis\kernel-rs8186.elf','rb').read()
KOFF=0x1c0; KBASE=0xffffffc010000000
def foff(v): return KOFF + (v - KBASE)
def rd(v,n): return data[foff(v):foff(v)+n]
def q(v): return struct.unpack('<Q', rd(v,8))[0]
OFF=lambda v: v-KBASE
md = Cs(CS_ARCH_ARM64, CS_MODE_ARM); md.detail=True

def show(name,v,n=200):
    print('==== %s @ 0x%x ====' % (name,v))
    insns=list(md.disasm(rd(v,n*4),v))[:n]
    pages={}
    for ins in insns:
        note=''
        if ins.mnemonic=='adrp':
            o=ins.operands
            if len(o)>=2 and o[1].type==ARM64_OP_IMM: pages[o[0].reg]=o[1].imm
        else:
            for op in ins.operands:
                if op.type==ARM64_OP_MEM and op.mem.base in pages:
                    t=pages[op.mem.base]+op.mem.disp
                    if 0xffffffc011900000<=t<0xffffffc011e00000:
                        note='  ; -> 0x%x OFF 0x%x'%(t,OFF(t))
                elif ins.mnemonic=='add' and len(ins.operands)>=3 and ins.operands[2].type==ARM64_OP_IMM:
                    src=ins.operands[1].reg
                    if src in pages:
                        t=pages[src]+ins.operands[2].imm
                        if 0xffffffc011900000<=t<0xffffffc011e00000:
                            note='  ; -> 0x%x OFF 0x%x'%(t,OFF(t))
        mark=' <==' if ins.mnemonic in ('ldarb','ldaprb','ldrb','strb','stlrb','stlurb') else ''
        print('  %x: %-9s %-36s%s%s'%(ins.address,ins.mnemonic,ins.op_str,note,mark))
    print()

# avc_has_perm - checks enforcing
show('avc_has_perm',0xffffffc0104b448c,120)
