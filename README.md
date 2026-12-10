# Fire TV Stick 4K Max (karat) — RS8186 firmware research

Reverse-engineering and security research on the **Amazon Fire TV Stick 4K
Max 2nd Gen (2023)**, codename `karat` / model `AFTKRT`, running
**Fire OS 8.1.8.6 (RS8186.3977N)** — kernel `5.10.43-android12-9-gbc545f36ef3a`,
built 2026-11-16.

## Contents

| File | Description |
|---|---|
| `RS8186-GHOSTLOCK-RESEARCH.md` | GhostLock (CVE-2026-43499) port attempt: full offset pipeline, 11 exploit runs, conclusion that the rtmutex fix is backported in this kernel |
| `OFFSETS-RS8186.md` | ~30 verified kernel symbol/data offsets (init_task, init_cred, selinux_state, log_buf, task_struct fields) |
| `TEARDOWN-REPORT.md` | Firmware package teardown: partitions, vbmeta/AVB state, boot/dtbo images, filesystem inventory |
| `FIRMWARE-MAP.md` | Deep map: partition table with flash targets, boot.img internals, SAR rootfs layout, Fire OS init scripts, vbmeta details, jailbreak cheat-sheet |
| `BOOTLOADER.md` | lk.bin reverse-engineering: fastboot command surface (`flash:unlock`, `flash:otucert/otucode`, `oem idme/flags`), Amazon unlock mechanism, IDME store, preloader anti-rollback chain — with verified repro steps |
| `SERVICE-INVENTORY.md` | All 201 init service definitions parsed from the rc files (binary, class, user, seclabel, capabilities, trigger file) |
| `manifests/` | Complete file inventories of the system/vendor/product images (path + size + type, ~4,900 entries) |
| `kernel/kallsyms-rs8186-5.10.43-gbc545f36ef3a.json` | Reconstructed kallsyms table for the RS8186 kernel — 90,120 symbol→address pairs (see caveat in research doc: function addrs need byte-level verification) |
| `FIREOS-QUIRKS.md` | Live-device findings: dev flags, remote keycodes, accessibility quirks, encoder/perf limits, verified-boot notes |
| `registry-rs8186-entry.c` | Drop-in GhostLock `src/registry.c` target entry for RS8186.3977N |
| `tools/` | Python analysis scripts: AVB/vbmeta parsing, dtbo extraction, .dat.br→img conversion, ext4 dump, kallsyms/offset hunting, ELF verification |

## Headline findings

1. **GhostLock cannot root RS8186** — exploit infra (offsets, KASLR leak,
   race chain) fully works, but the kernel post-dates the upstream
   CVE-2026-43499 fix (built ~7 months after it landed). 11 attempts across
   all cores produced zero corruption. Upstream supports karat only up to
   RS8185.3891N. See the research doc for the full evidence table.
2. **Preset app-shortcut buttons on the remote aren't programmable** —
   their key events are consumed by `system_server` before reaching apps.
3. **No hardware encoder is exposed to apps** — software H.264 only;
   ~480p24 is the usable scrcpy ceiling.
4. **Kernel .text is largely identical to RS8182** despite the version bump —
   Amazon's kernel delta is small, but kallsyms reconstruction on this build
   is unreliable for *function* symbols (data symbols must be found by
   structural scanning).

## Reproducing

All analysis derives from the **publicly downloadable** OTA package
(`update-kindle-karat-RS8186_user_3977_*.bin`, cataloged at
Pro-me3us/firestick_firmware and FTVDB). No Amazon binaries or filesystem
contents are included or redistributed — offsets, manifests, and
conclusions can be re-derived with the scripts in `tools/`.

## Credits & attributions

This research stands on the work of others:

- **GhostLock** — [R0rt1z2/GhostLock](https://github.com/R0rt1z2/GhostLock):
  the kernel exploit this repo analyzes. `registry-rs8186-entry.c` is a
  drop-in addition to their `src/registry.c` (Apache/GPL — check their
  license before reusing).
- **avbtool.py** (`tools/`) — verbatim copy of AOSP
  `external/avb/avbtool.py` (Apache License 2.0, The Android Open Source
  Project), used for vbmeta parsing/verification.
- **vmlinux-to-elf** — [marin-m/vmlinux-to-elf](https://github.com/marin-m/vmlinux-to-elf):
  used to reconstruct `kernel-rs8186.elf` from the boot.img kernel (the
  ELF itself is *not* redistributed — regenerate it from the public
  firmware).
- **CVE-2026-43499 / IonStack** — the upstream vulnerability GhostLock
  ports (NebuSec / CyberMeowfia research).
- **mtkclient / amonet** — referenced for the MediaTek BROM route;
  not used here.
- **scrcpy**, **FPS Meter**, **Key Mapper**, **Projectivy**, **Downloader**,
  **SmartTube**, **Stremio**, **Televizo** — third-party apps used on the
  test device; none are redistributed.
- **Android platform-tools** (Google) — adb/fastboot.

Research assisted by Devin (Cognition).
