import struct, json
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from capstone.arm64 import ARM64_OP_IMM, ARM64_OP_MEM

data = open(r'C:\analysis\kernel-rs8186.elf','rb').read()
KOFF=0x1c0; KBASE=0xffffffc010000000

def foff(v): return KOFF + (v - KBASE)
def rd(v,n): return data[foff(v):foff(v)+n]
def q(v): return struct.unpack('<Q', rd(v,8))[0]
def d(v): return struct.unpack('<I', rd(v,4))[0]
OFF=lambda v: v-KBASE

md = Cs(CS_ARCH_ARM64, CS_MODE_ARM); md.detail=True

def disasm(v,n):
    return list(md.disasm(rd(v,n*4),v))[:n]

def datarefs(v,n=140,lo=0xffffffc011900000,hi=0xffffffc011e00000):
    insns=disasm(v,n); pages={}; hits=[]
    for ins in insns:
        if ins.mnemonic=='adrp':
            o=ins.operands
            if len(o)>=2 and o[1].type==ARM64_OP_IMM: pages[o[0].reg]=o[1].imm
        else:
            for op in ins.operands:
                if op.type==ARM64_OP_MEM and op.mem.base in pages:
                    t=pages[op.mem.base]+op.mem.disp
                    if lo<=t<hi: hits.append((ins.address,ins.mnemonic,ins.op_str,t))
                elif ins.mnemonic=='add' and len(ins.operands)>=3 and ins.operands[2].type==ARM64_OP_IMM:
                    src=ins.operands[1].reg
                    if src in pages:
                        t=pages[src]+ins.operands[2].imm
                        if lo<=t<hi: hits.append((ins.address,ins.mnemonic,ins.op_str,t))
    return insns,hits

# ---- 1. log_buf pointer ----
lp = q(0xffffffc011a5f4d8)
print('log_buf ptr @OFF 0x1a5f4d8 -> 0x%x (OFF 0x%x)'%(lp,OFF(lp)))
print('log_buf_len @0x1a5f4e0 =',hex(d(0xffffffc011a5f4e0)))
print('first bytes of log_buf:',rd(lp,32))

# ---- 2. find "boot_id" string ----
needle=b'boot_id\x00'
idx=[]; st=0
while True:
    i=data.find(needle,st)
    if i<0: break
    # file off -> vaddr: only valid if within .kernel seg (foff- KOFF < KSIZE)
    off=i-KOFF
    if 0<=off<0x1d70054: idx.append(KBASE+off)
    st=i+1
print('\n"boot_id" strings:',[hex(x) for x in idx])

# scan .data/.rodata for qwords pointing at those strings (ctl_table.procname)
cands=[]
for sv in idx:
    pat=struct.pack('<Q',sv)
    st=0
    while True:
        i=data.find(pat,st)
        if i<0: break
        off=i-KOFF
        if 0<=off<0x1d70054:
            entry_v=KBASE+off   # procname field of ctl_table
            # ctl_table: procname@0,data@8,maxlen@0x10,mode@0x14,child@0x18,proc_handler@0x20,poll@0x28,extra@0x30
            dataf=q(entry_v+8); maxl=d(entry_v+0x10); mode=d(entry_v+0x14)&0xffff; handler=q(entry_v+0x20)
            cands.append((entry_v,dataf,maxl,mode,handler))
            print('ctl_table @0x%x OFF 0x%x: data=0x%x maxlen=%d mode=0%o handler=0x%x'%(
                entry_v,OFF(entry_v),dataf,maxl,mode,handler))
        st=i+1

# ---- 3. selinux enforcing via status_update_setenforce / notify_setenforce ----
for nm,v in [('selinux_status_update_setenforce',0xffffffc0104c4144),
             ('selnl_notify_setenforce',0xffffffc0104c3298),
             ('sel_write_enforce_tail',0xffffffc0104c1194)]:
    insns,hits=datarefs(v,140)
    print('\n==== %s ===='%nm)
    for a,m,o,t in hits: print('  %x %-6s %-34s -> 0x%x OFF 0x%x'%(a,m,o,t,OFF(t)))
    # also print insns containing ldarb/strb near end
    for ins in insns:
        if ins.mnemonic in ('ldarb','stlrb','ldrb','strb','ldaprb','stlurb') or ('enforc' in ins.op_str):
            print('  * %x: %s %s'%(ins.address,ins.mnemonic,ins.op_str))
