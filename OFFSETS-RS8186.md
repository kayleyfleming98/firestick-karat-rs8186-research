# GhostLock offsets — karat RS8186.3977N (kernel -gbc545f36ef3a)

Source: `kernel-rs8186` decompressed ARM64 Image -> `vmlinux-to-elf` -> `kernel-rs8186.elf`
-> kallsyms extracted to `kallsyms.json` (CONFIG_KALLSYMS=y, CONFIG_KALLSYMS_ALL **not set**).

## Base convention

- Image start (`_stext`/`efi_header_end`, ELF LOAD vaddr): `0xffffffc010010000`
- OFFs below = `symbol_vaddr - 0xffffffc010010000` (offset from image start).
- CAVEAT: `kimage_text_base` in registry profiles is `0xffffffc010000000` for all
  other karat kernels. vmlinux-to-elf *guessed* the base (no `kallsyms_relative_base`
  symbol). If the true `_text` is `0xffffffc010000000`, every OFF below is **0x10000 too
  small** — try both when building the profile. Everything else stays identical.

## Function offsets (from kallsyms, `.cfi_jt` variants excluded)

| key | symbol | OFF (base ...100000) |
|---|---|---|
| noop_llseek | noop_llseek | 0x0002fb858 |
| panic | panic | 0x0000d9380 |
| ashmem_ioctl | ashmem_ioctl$21768... | 0x000b74ef0 |
| ashmem_compat_ioctl | compat_ashmem_ioctl$21768... | 0x000b755cc |
| ashmem_mmap | ashmem_mmap$21768... | 0x000b75620 |
| ashmem_open | ashmem_open$21768... | 0x000b757ec |
| ashmem_release | ashmem_release$21768... | 0x000b75870 |
| ashmem_show_fdinfo | ashmem_show_fdinfo$21768... | 0x000b758f8 |
| ashmem_read_iter | ashmem_read_iter$21768... | 0x000b74e34 |
| configfs_read_file | configfs_read_file$8deedd... | 0x0003bf684 |
| configfs_write_bin_file | configfs_write_bin_file$8deedd... | 0x0003bfb7c |
| copy_splice_read | **not in kallsyms** (likely inlined/LTO) | ? |

If base is actually `0xffffffc010000000`, add `0x10000` to each OFF above.

## Still missing — all DATA symbols (CONFIG_KALLSYMS_ALL off, so not in kallsyms)

These must be found by pattern-matching / disassembly in `kernel-rs8186.elf`:

- random_misc_fops, ashmem_misc_fops, ashmem_fops  (struct file_operations in .rodata/.data)
- init_cred, init_task, init_uts_ns, root_task_group
- selinux_blob_sizes, selinux_enforcing, security_hook_heads
- kmalloc_caches, anon_pipe_buf_ops, empty_zero_page
- slide_random_boot_id_data, slide_sysctl_bootid, slide_loggers_0_1, slide_nfulnl_logger
- panic_scratch (optional, `#ifdef PANIC_SCRATCH_OFF`)

## Strategy notes for data symbols

- `*_fops` structs: find via function pointers — e.g. `ashmem_fops` contains
  `.unlocked_ioctl = ashmem_ioctl` (OFF 0xb74ef0 above), `.compat_ioctl`, `.mmap`,
  `.open`, `.release`, `.show_fdinfo`, `.read_iter`. Scan .data/.rodata for a qword
  array containing those vaddrs. Same trick for `anon_pipe_buf_ops`, `random_misc_fops`.
- `init_task`: task_struct for swapper; comm = "swapper/0". Find the comm string,
  then find the task_struct containing it (comm offset in task_struct ~0xb50 for 5.10).
- `selinux_enforcing`: int/bool in .data; referenced by `security_` hooks — find via
  disasm of `selinux_` functions or `enforcing` checks near hook heads.
- `kmalloc_caches`: array of kmem_cache*; referenced by `kmalloc_caches` users —
  find via `__kmalloc`/`kmem_cache_alloc` disasm (they index this array).
- `empty_zero_page`: 4KB (or page-size) zero page in .bss/.data — referenced by
  `clear_page`/`get_zeroed_page` paths; also exported via `empty_zero_page` symbol
  normally — absent here.
- `init_cred`: cred struct with uid/gid=0, usage count high; referenced by
  `prepare_creds`/`commit_creds` disasm.
- `init_uts_ns`: uts_namespace struct; `init_uts_ns.name` contains "" release fields.
- `root_task_group`: sched entity; referenced by `sched_` init code.
- `security_hook_heads`: array of hlist_heads for LSM hooks; referenced by
  `call_int_hook`/`security_add_hooks` paths.
- `selinux_blob_sizes`: struct of ints in .rodata near selinux code.
- slide_* offsets: pointers used by slide.c leak logic — check GhostLock src for
  how they're used (`slide_*.c` / references in api.c) to know what to pattern-match.

## Build/run notes

- `make PROJECT=karat` builds `libkallsyms_stub.so` + `libnofc4all.so` for arm32/arm64.
- Userspace is armeabi-v7a → need the 32-bit build; root.ps1 pushes + runs over adb.
- Config override: push `ionstack.conf` (key=value lines, see `ksym_keys` in config.c)
  to `/data/local/tmp/ionstack.conf` OR set `IONSTACK_CONFIG` env — lets us iterate
  offsets WITHOUT rebuilding the .so. Big win: build once, tune offsets via config.
- NDK r29 required (AGP/SDK notes in repo README).

## Update: RS8186 ksym profile COMPLETE (registry entry added)

Kernel .text is byte-identical to RS8182 for all checked functions
(ashmem_*, configfs_*, noop_llseek verified via fops fields + kallsyms cfi_jt).
Data layout differs slightly; verified offsets for RS8186.3977N:

VERIFIED (content-checked in kernel-rs8186.elf):
- INIT_TASK      0x01a49d40  comm="swapper", tasks self-list, cred->init_cred
- INIT_CRED      0x01a5ad28  usage=4, uid/gid=0, caps=0x1ffffffffff, user_ns ptr
- SELINUX_ENFORCING 0x01ca12f8  = selinux_state base (selinux_init: strb [x19],[x19,#1])
- BOOTID fields: ctl_table "boot_id" @0x1b40578, .data field @0x1b40580 -> uuid buf 0x1cd2a94
  => slide_random_boot_id_data_off=0x1b40580, slide_sysctl_bootid_off=0x1cd2a94 (same as RS8182)
- PANIC_SCRATCH  0x01c687c8  = log_buf (128KB printk/panic ring buffer, via log_buf_addr_get)
  NOTE: differs from RS8182's 0x1c64dd8 - .bss layout shifted
- TASK offsets: TASKS=0x440, COMM=0x6f8, REAL_CRED=0x6e0, CRED=0x6e8, PID=0x540 all verified
- KIMAGE_TEXT_BASE=0xffffffc010000000 (stored pointers confirm)

UNUSED by rootchain (vestigial, kept RS8182 values): fops structs, configfs,
pipe_buf_ops, kmalloc_caches, security_hook_heads, selinux_blob_sizes,
init_uts_ns, empty_zero_page, root_task_group, slide_loggers/nfulnl.

Build note: needs Android NDK (arm64 static preload + armv7 static exp32/su).
