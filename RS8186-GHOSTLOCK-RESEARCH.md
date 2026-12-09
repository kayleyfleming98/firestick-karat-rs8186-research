# GhostLock on Fire TV Stick 4K Max (karat) — RS8186.3977N research notes

**Result: exploit infrastructure fully works; the vulnerability appears patched in this kernel.**

Date: 2026-12-09
Device: Amazon Fire TV Stick 4K Max 2nd Gen (2023), codename `karat`, model AFTKRT
Firmware: Fire OS 8.1.8.6 (RS8186.3977N / 0033085688196), kernel `5.10.43-android12-9-gbc545f36ef3a`
Exploit: GhostLock 5.10 (R0rt1z2/GhostLock), adapted from CVE-2026-43499 (NebuSec IonStack / CyberMeowfia)

> Everything in this document is *derived analysis* of the publicly downloadable
> firmware package (`update-kindle-karat-RS8186_user_3977_*.bin`, still hosted on
> Amazon's CloudFront — see Pro-me3us/firestick_firmware and FTVDB). No Amazon
> binaries are redistributed here; all offsets and conclusions can be reproduced
> from the public package.

---

## TL;DR

We added a complete, verified RS8186.3977N profile to GhostLock 5.10, built all
binaries with NDK r29, and ran 11+ exploit attempts across all 4 CPU cores.
Every stage of the exploit works — target matching, KASLR slide leak, the
futex-PI race chain — but the race **never produces kernel corruption**
(`Root chain: no ionroot near newest, slots left 0`, every time).

The most likely explanation: **CVE-2026-43499 (the rtmutex `remove_waiter()`
proxy-lock bug) is patched in this kernel.** The kernel was built
**2026-11-16** — ~7 months *after* the fix landed upstream (Linux 7.1,
April 2026, commit `3bfdc63936dd` "rtmutex: Use waiter::task instead of
current in remove_waiter()"). Amazon's android12-5.10 stable branch had
ample time to receive the backport.

Upstream GhostLock supports karat builds only up to **RS8185.3891N**
(kernel `-g8b4baa819147`, community-confirmed working) with an open PR for
RS8185.3898N. RS8186 (`-gbc545f36ef3a`) is the first karat build whose kernel
post-dates the public fix.

## Evidence the kernel is patched (not a config/offset problem)

| Check | Result |
|---|---|
| All runtime-used ksym offsets | Verified structurally against `kernel-rs8186.elf` (see OFFSETS-RS8186.md) — `init_task` comm="swapper", cred chain, ctl_table→boot_id, log_buf all correct |
| KASLR slide leak | Works every attempt (HW_CPU_CYCLES strategy, ~17 MB text span, consistent densest bucket) |
| Futex-PI race chain | Executes fully, 30+ stage cycles per attempt, all "chain complete" |
| `CONFIG_FUTEX_PI` / `CONFIG_RT_MUTEXES` / `CONFIG_PREEMPT` | All `=y` in `/proc/config.gz` — exploit requirements met |
| CPU core variation | Failed identically on cores 0, 1, 2, 3 (pinned via `IONSTACK_CORE`) |
| Attempt count | 8-attempt scripted cycle + 3 manual runs = 11 total, zero corruption |
| Kernel build date | `ro.build.date` = 2026-11-16 (post-fix) |
| Security patch label | `ro.build.version.security_patch` = 2025-12-01 (labels lag; kernel hash changed vs RS8185) |

If the bug were present but mistimed, 11 clean failures across all cores would
be unusual — these races are probabilistic and typically land within a few
dozen stage cycles when the bug exists.

## What is confirmed working (reusable for future kernels)

- **Offset extraction pipeline**: decompressed `kernel-rs8186` ARM64 Image →
  `vmlinux-to-elf` → `kernel-rs8186.elf` → kallsyms + structural data-symbol
  recovery. `CONFIG_KALLSYMS=y` is set (full symbol table embedded);
  `CONFIG_KALLSYMS_ALL` is **not** (data symbols absent — must be found by
  pattern matching).
- **Verified data offsets for RS8186** (offsets from `KIMAGE_TEXT_BASE
  0xffffffc010000000`):
  - `init_task` 0x01a49d40 (comm="swapper", tasks self-list, cred→init_cred)
  - `init_cred` 0x01a5ad28 (usage=4, uid/gid=0, caps=0x1ffffffffff)
  - `selinux_enforcing` 0x01ca12f8 (= `selinux_state` base)
  - `slide_random_boot_id_data` 0x01b40580, `slide_sysctl_bootid` 0x01cd2a94
  - `panic_scratch` 0x01c687c8 (log_buf ring buffer — differs from RS8182's
    0x1c64dd8; .bss layout shifted)
  - task_struct offsets: TASKS=0x440, COMM=0x6f8, REAL_CRED=0x6e0,
    CRED=0x6e8, PID=0x540 — all verified
- **Registry patch**: a complete `RS8186.3977N` target entry was added to
  `src/registry.c` (label "Fire OS 8.1.8.6 (RS8186.3977N / 0033085688196)",
  `device_match=karat`, `fp_match=RS8186.3977N`, `banner_match=-gbc545f36ef3a`).
  Runtime match confirmed: `Target: matched Fire OS 8.1.8.6`.

## Caveats for anyone reproducing this

1. **vmlinux-to-elf kallsyms function symbols are unreliable on this kernel.**
   The reconstructed `.symtab` assigns plausible-looking addresses, but
   disassembly at e.g. `remove_waiter`, `noop_llseek`, `rt_mutex_start_proxy_lock`
   lands on unrelated code (CFI jump tables / scheduler functions). Treat
   *data* symbols (found by structural scanning) as trustworthy; do **not**
   trust kallsyms-derived *function* addresses without byte-level verification.
   This also means we could not definitively disassemble `remove_waiter()` to
   prove the fix is present — the "patched" conclusion is inferential (build
   date + upstream support boundary + 11 clean failures), not disassembly-proven.
2. **The `0x10000` ELF base ambiguity is real but harmless for offsets**:
   vmlinux-to-elf guessed image base `0xffffffc010010000` vs the
   `0xffffffc010000000` used by all karat profiles. Since all registry offsets
   are *differences* within the same ELF, the error cancels — but if you
   hand-compute offsets from raw symbol vaddrs, watch for it.
3. **Kernel .text is byte-identical to RS8182** for all spot-checked functions
   (ashmem_*, configfs_*, noop_llseek) — but this does NOT prove the
   rtmutex/futex code is identical; those regions were not compared (no
   RS8182 kernel image available for diffing).
4. **GhostLock's unused offsets are harmless**: the `*_fops`, `configfs_*`,
   `copy_splice_read`, `noop_llseek`, `kmalloc_caches`, `security_hook_heads`,
   `selinux_blob_sizes`, `init_uts_ns`, `empty_zero_page`, `root_task_group`,
   `slide_loggers_*` fields are populated in the registry but not consumed by
   the root chain on this target — only INIT_TASK, INIT_CRED, PANIC_SCRATCH,
   SELINUX_ENFORCING, SLIDE_SYSCTL_BOOTID, BOOTID_DATA are used.

## Build & run notes (karat)

- `make PROJECT=karat` — **not** `sunstone` (root.ps1 falls back to
  `build/sunstone` only; pass the karat path explicitly or copy the binary).
- NDK r29 required. Outputs: `build/karat/bin/preload` (static aarch64,
  ~5.5 MB, embeds exp32 + su_daemon blobs).
- Device userspace is **armeabi-v7a only** on an arm64 kernel — exp32/su are
  32-bit static binaries; preload is 64-bit.
- Runtime tunables via env (no rebuild needed): `IONSTACK_DRAIN` (default 268),
  `IONSTACK_MM_PARTIALS` (5), `IONSTACK_CORE` (3). We tried all cores 0–3.
- Offset override without rebuild: `/data/local/tmp/ionstack.conf`
  (`IONSTACK_CONFIG` env), key=value per `ksym_keys` in `src/config.c`.
- Log: `/data/local/tmp/ghostlock.log`; success marker: `ghostlock.proof`
  containing "ROOTED".

## Device-side quirks found along the way

- `ro.build.date` = 2026-11-16 UTC; fingerprint
  `Amazon/karat/karat:11/RS8186.3977N/0033085688196:user/amz-p,release-keys`.
- `security_patch` = 2025-12-01 (system), vendor 2022-07-05 — SPL labels lag
  the actual kernel build.
- `/proc/config.gz` confirms `CONFIG_FUTEX_PI=y`, `CONFIG_RT_MUTEXES=y`,
  `CONFIG_PREEMPT=y`, `CONFIG_RANDOMIZE_BASE=y`, `CONFIG_KALLSYMS=y`,
  `CONFIG_KALLSYMS_ALL` unset, `CONFIG_USER_NS` unset, `CONFIG_STATIC_USERMODEHELPER=y`.
- Kernel command line / boot params: phys_offset `0x40000000`,
  kernel_phys_load `0x40080000`.

## Suggested next steps for the community

1. **Confirm the patch**: obtain the RS8186 `kernel-rs8186` Image (public
   firmware), locate `remove_waiter()`/`rt_mutex_start_proxy_lock()` by
   *pattern* (not kallsyms — see caveat 1) and check whether it uses
   `waiter->task` vs `current` for `pi_blocked_on`. If confirmed, mark
   RS8186+ as unsupported-by-patch in the registry README.
2. If a future karat build ships a kernel *without* the backport (unlikely —
   Amazon tracks stable), the offset pipeline documented here gets a working
   profile in ~a day.
3. The BROM/mtkclient hardware route remains the only path to *permanent*
   root on RS8186 — independent of kernel CVEs.

## Files in this research bundle

- `OFFSETS-RS8186.md` — full offset table + verification notes
- `TEARDOWN-REPORT.md` — complete firmware/partition/kernel teardown
- `registry-rs8186.patch` — the `src/registry.c` target entry (drop-in)
- `tools/` — extraction/analysis scripts used (avb, dtbo, kallsyms hunting,
  ELF offset verification)
