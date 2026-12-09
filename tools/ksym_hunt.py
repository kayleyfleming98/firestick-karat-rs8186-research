import struct, sys
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from capstone.arm64 import ARM64_OP_IMM, ARM64_OP_MEM, ARM64_REG_INVALID

data = open(r'C:\analysis\kernel-rs8186.elf','rb').read()
KOFF=0x1c0; KBASE=0xffffffc010000000; KEND=0xffffffc011d80054

def foff(v): return KOFF + (v - KBASE)
def rd(v,n): return data[foff(v):foff(v)+n]
def q(v): return struct.unpack('<Q', rd(v,8))[0]
def d(v): return struct.unpack('<I', rd(v,4))[0]

md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
md.detail = True

def disasm(v, n=80):
    code = rd(v, n*4)
    out=[]
    for i,ins in enumerate(md.disasm(code, v)):
        out.append(ins)
        if i>=n: break
    return out

def scan_refs(v, n=120, lo=0xffffffc011900000, hi=0xffffffc011e00000):
    """find adrp+add/ldr/str pairs resolving to data addrs"""
    insns = disasm(v, n)
    pages = {}
    hits=[]
    for ins in insns:
        if ins.mnemonic=='adrp':
            ops=ins.operands
            if len(ops)>=2 and ops[1].type==ARM64_OP_IMM:
                pages[ops[0].reg]=ops[1].imm
        elif ins.mnemonic in ('add','ldr','ldrb','ldrh','ldrsw','str','strb','strh') :
            ops=ins.operands
            # add xd, xn, #imm  where xn had adrp page
            if ins.mnemonic=='add' and len(ops)>=3 and ops[2].type==ARM64_OP_IMM:
                src=ops[1].reg
                if src in pages:
                    t=pages[src]+ops[2].imm
                    if lo<=t<hi: hits.append((ins.address,ins.mnemonic,ins.op_str,t))
            # ldr/str [xn, #imm] where xn had adrp page
            for op in ops:
                if op.type==ARM64_OP_MEM:
                    base=op.mem.base
                    if base in pages:
                        t=pages[base]+op.mem.disp
                        if lo<=t<hi: hits.append((ins.address,ins.mnemonic,ins.op_str,t))
    return insns,hits

def show(name,v,n=120):
    print('==== %s @ 0x%x ====' % (name,v))
    insns,hits = scan_refs(v,n)
    for ins in insns[:45]:
        print('  %x: %-8s %s'%(ins.address,ins.mnemonic,ins.op_str))
    print('  -- data refs --')
    for a,m,o,t in hits:
        print('  %x: %-6s %-30s -> 0x%x (OFF 0x%x)'%(a,m,o,t,t-KBASE))
    print()

# init_task cred check
IT=0xffffffc010000000+0x1a49d40
print('init_task+0x6e0:',hex(q(IT+0x6e0)))
print('init_task+0x6e8:',hex(q(IT+0x6e8)))
print('init_task+0x770:',hex(q(IT+0x770)))
print('init_task comm:',rd(IT+0x6f8,16))
print()

show('sel_read_enforce',0xffffffc0104c1034)
show('sel_write_enforce',0xffffffc0104c10e4,80)
show('proc_do_uuid',0xffffffc0106a972c,140)
show('log_buf_addr_get',0xffffffc010151f50,40)
