from elftools.elf.elffile import ELFFile
e = ELFFile(open(r'C:\analysis\kernel-rs8186.elf', 'rb'))
print('== PROGRAM HEADERS ==')
for p in e.iter_segments():
    if p['p_type'] == 'PT_LOAD':
        print('off=0x%x vaddr=0x%x filesz=0x%x memsz=0x%x flags=%d' % (
            p['p_offset'], p['p_vaddr'], p['p_filesz'], p['p_memsz'], p['p_flags']))
print('== SECTIONS ==')
for s in e.iter_sections():
    print('%-24s addr=0x%x off=0x%x size=0x%x' % (s.name, s['sh_addr'], s['sh_offset'], s['sh_size']))
