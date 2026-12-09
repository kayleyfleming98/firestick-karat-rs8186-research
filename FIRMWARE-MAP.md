# karat (Fire TV Stick 4K Max) — Firmware Map
## Where everything lives in RS8186.3977N / Fire OS 8.1.8.6

A navigation guide for anyone wanting to modify, port, or security-research
this device. All paths verified against the public OTA package and a live
device. See TEARDOWN-REPORT.md for the high-level summary and
RS8186-GHOSTLOCK-RESEARCH.md for the kernel-exploit findings.

---

## 1. The OTA package (`update-kindle-karat-RS8186_user_3977_*.bin`)

It's a signed ZIP. Top-level contents:

```
boot.img                  40 MB   kernel + ramdisk (more below)
vbmeta.img                4 KB    AVB footer + descriptors
dtbo is NOT here          → lives in images/dtbo.img
*.new.dat.br              brotli-compressed sparse images for super partitions
*.transfer.list           block-allocation maps used by update-binary
*.patch.dat               empty (0 bytes) — full-image updates only
dynamic_partitions_op_list  super partition layout ops (see §4)
ota.prop                  build metadata
META-INF/com/amazon/android/
    target.blocklist       verified-boot key blocklist (JSON)
    target.system.file_map 224 KB per-file block map for /system
    target.system.map      caremap (see §6)
    target.system.devicepath  "system"
META-INF/com/android/
    otacert                OTA signing cert
    updater-script         recovery install script (see §7)
    update-binary          ~1.7 MB flasher binary
system/build.prop         the "template" build.prop shipped in the zip
```

`ota.prop` quirks worth knowing:
- `version_number=0033085688196` but `description=` embeds
  `0033085688064` — **two different build numbers circulate in the same
  package**. `ro.build.fingerprint` on-device resolves to `.../0033085688196`.
  Match on `RS8186.3977N`, never on the numeric suffix.
- `binary_type=full` — every release is a complete image, no delta OTAs.

## 2. Partition table (eMMC, `/dev/block/mmcblk0`)

| Part | Node | Role | Written by OTA? |
|---|---|---|---|
| p1 | `recovery` | stock recovery (sideload-only, no shell) | no |
| p2 | `misc` | BCB bootloader-control block | no |
| p3 | `expdb` | MTK exception/NV database — **likely holds seccfg/lock state** (unverified) | no |
| p4 | `vbmeta` | AVB metadata, flags=0 | yes |
| p5 | `metadata` | update_engine scratch | no |
| p6 | `boot_para` | MTK "para" partition — boot params + likely **seccfg unlock flag + NVRAM** | no |
| p7 | `mcupm` | microcontroller PM firmware (`tinysys-mcupm-RV33_A`) | yes |
| p8 | `lk` | Little Kernel bootloader (MTK secure-boot header `88 16 88 58`) | yes |
| p9 | `boot` | kernel + ramdisk | yes |
| p10 | `logo` | boot splash | yes |
| p11 | `dtbo` | device-tree overlay (1 entry: thermal zones/cooling) | yes |
| p12 | `tee1` | TrustZone (`tz.img`, ATF) | yes — same image as tee2 |
| p13 | `tee2` | TrustZone (redundant copy) | yes |
| p14 | `super` | dynamic partitions: system+vendor+product | yes |
| p15 | `cache` | recovery/update scratch | no |
| p16 | `userdata` | /data — **FBE aes-256-xts:v2 + fsverity + metadata encryption** | no |
| — | `mmcblk0boot0` | eMMC boot partition 0 → **preloader.img** | yes |
| — | `mmcblk0boot1` | eMMC boot partition 1 (backup/unused?) | no |

Two by-name trees exist: `/dev/block/by-name/*` and
`/dev/block/platform/soc/bootdevice/by-name/*` (the updater-script uses the
latter). `preloader.img` is flashed to `mmcblk0boot0`, not a named partition.

**Lock-state hunting grounds:** on MTK devices the seccfg/unlock bit and
calibration NVRAM conventionally live in `para`/`boot_para`, `expdb`, or a
dedicated `seccfg` — karat has no `seccfg` by-name entry, so `boot_para` and
`expdb` are the prime suspects. Vendor ships `libnvram.so`,
`libnvram_platform.so`, `libcustom_nvram.so` in `/vendor/lib`.

## 3. `boot.img` internals

- Header version 0, page size `0x800`
- Kernel: gzip at `0x800`, 11.3 MB → 30.9 MB ARM64 `Image`
  (`kernel-rs8186`), phys load `0x40080000`, memstart `0x40000000`
- Ramdisk: gzip at `0xACA000`, 745 KB → ~1.3 MB cpio
- Kernel text base (virtual): `0xffffffc010000000` — all GhostLock offsets
  are relative to this
- Ramdisk contents: `init`, `fstab.emmc`, `fstab.mt8696`,
  `avb/{q,r,s}-gsi.avbpubkey` (3 RSA-2048 AVB public keys for GSI),
  `debug_ramdisk/`
- `fstab.mt8696`: system/vendor/product are `ext4 ro avb=vbmeta,logical,
  first_stage_mount`; userdata adds `fileencryption=aes-256-xts:
  v2,inlinecrypt,fsverity` + metadata encryption

## 4. `super` → dynamic partitions

From `dynamic_partitions_op_list` (group `main`, max 1,623,195,648 bytes):

| Logical part | Size | Contents |
|---|---|---|
| `system` | 1,236,115,456 (1.15 GiB) | rootfs — **system-as-root** (see §5) |
| `vendor` | 136,675,328 | HALs, firmware blobs, nvram libs |
| `product` | 17,121,280 | priv-apps, overlay, media |

All three use **dm-verity hashtree v1** with FEC roots=2. The vbmeta
descriptor for `product` oddly reports fingerprint `user/dev-keys` while
the other partitions are `amz-p,release-keys`.

`.new.dat.br` = brotli-compressed sparse ext4; `.transfer.list` maps new
blocks. `tools/sdat2img.py` converts to raw images; `tools/ext4dump.py`
lists contents without mounting.

## 5. Rootfs layout — it's system-as-root

`system.img` is NOT mounted at `/system` — it **is** `/`. The image root
contains the usual SAR bind-mount points plus Fire OS additions:

```
/ (in system.img)
├── system/            real /system tree (app, priv-app, framework, lib, apex…)
├── system_ext/        Fire OS extensions — sensors daemon, neo-init services
├── vendor → symlink   real vendor in vendor partition
├── product → symlink  real product partition
├── init, init.*.rc    first-stage + Fire OS rc files
├── fstab.mt8696, fstab.emmc
├── ueventd.karat.rc   device-specific uevent rules
├── default.prop       ro.* build props (see §8)
├── apex/              APEX mount point (com.android.adbd, art, conscrypt…)
├── debug_ramdisk/     extra debug tools image
├── bugreports, d, oem, data_mirror, cache, mnt, storage, sdcard …
└── acct, bin, config, dev, etc, lost+found, metadata, odm, proc, sys …
```

### Fire OS–specific init scripts (gold for modders)

| File | What it does |
|---|---|
| `/init.fosflags.sh` | Reads `/proc/idme` FOS flags: `ADB_ON=0x1`, `CONSOLE_ON=0x4`, `RAMDUMP_ON=0x8`, `VERBOSITY_ON=0x10`, `ADB_AUTH_DISABLE=0x20`, `BOOT_DEXOPT=0x100`; `wipe_fos_flags` binary exists |
| `/init.mt8696.rc` | Model triggers (AFTKM/AFTKRT/AFTMA08C15/AFTKA); sets `service.adb.tcp.port 5555` — why wireless ADB is always on |
| `/init.perfmonitord_fos8.rc` | performance-monitor daemon |
| `/init.cloudpairingd.rc` | cloud pairing daemon |
| `/init.whad_cc.rc` | warehouse/daemon service |
| `/init.wlan_stats.rc` | WiFi stats collection |
| `/init.recovery.mt8696.rc` | recovery-side init |
| `/system/etc/init/init.neo-init.rc`, `init.neo-service-coordinator.rc` | Fire OS "neo" service stack |
| `/system/etc/init/blank_screen.rc`, `rss_hwm_reset.rc`, `lpdumpd.rc`, `smarthomed.rc`, `incidentd.rc` | assorted Amazon services |
| `/system/system_ext/etc/init/amznsensorsdynamicpersistenced.init.rc` | sensor persistence daemon |

## 6. vbmeta / verified boot

- AVB0 footer, avbtool 1.1.0, **SHA256_RSA2048**, rollback_index=2,
  **flags=0 — full verification, nothing disabled**
- Descriptors: chain partition `boot`; hash descriptor `dtbo`;
  hashtree (dm-verity) descriptors for `system`, `product`, `vendor`
- Public key SHA1: `d600abe20d26af039654c5bc1f474997d52185e3`
- `target.blocklist` (JSON) maps hashtree caremap block ranges → banned
  signing keys; `target.system.map` = `8,0,294942,294943,296105,297004,
  301714,301785,301786` — the caremap blocks for /system
- Ramdisk carries 3 GSI AVB pubkeys (`avb/q-gsi.avbpubkey` etc.)

## 7. `updater-script` — exactly what an OTA touches

```
assert(update_dynamic_partitions(dynamic_partitions_op_list));
block_image_update(system|vendor|product)   # via transfer.list + .dat.br
boot.img      → /dev/block/platform/soc/bootdevice/by-name/boot
vbmeta.img    → /dev/block/by-name/vbmeta
logo.bin      → by-name/logo
mcupm.img     → by-name/mcupm
lk.bin        → by-name/lk
tz.img        → by-name/tee1  AND  by-name/tee2   (same image, both TEE slots)
preloader.img → /dev/block/platform/soc/bootdevice/mmcblk0boot0
dtbo.img      → by-name/dtbo
target.blocklist → /cache/recovery/last_blocklist
```

Pre-flight checks: `ro.product.device == "karat"`, build-date not-older.
Note `recovery`, `misc`, `boot_para`, `expdb`, `metadata`, `cache`,
`userdata`, `mmcblk0boot1` are **never written by OTAs** — anything you
persist there survives updates (and is where lock/config state hides).

## 8. Build props worth knowing

- Live paths: `/system/build.prop`, `/system/system_ext/build.prop`,
  `/vendor/build.prop`, `/product/build.prop`; the SAR root also carries
  `/default.prop` with the `ro.build.*` fingerprint props
- `ro.build.fingerprint = Amazon/karat/karat:11/RS8186.3977N/0033085688196:user/amz-p,release-keys`
- `ro.build.version.security_patch = 2025-12-01` (system) — **labels lag**;
  kernel built 2026-11-16, vendor SPL 2022-07-05
- `ro.product.device = karat`; abilist is **armeabi-v7a only** (32-bit
  userspace on a 64-bit kernel — huge constraint for any native code)
- `/proc/config.gz` is world-readable → full kernel config without root

## 9. Security posture cheat-sheet (for jailbreakers)

| Layer | State |
|---|---|
| BROM/preloader | MTK BROM exploit surface (mtkclient/amonet) — mask ROM, recoverable; **the only known permanent-root path** |
| lk | signed, enforces verified boot; behavior with modified boot.img unverified |
| tz/tee1+tee2 | ATF TrustZone, same image both slots |
| mcupm | RV33 coprocessor PM firmware |
| boot/dtbo/vbmeta | AVB full verification, rollback index 2 |
| super (system/vendor/product) | dm-verity hashtree + FEC |
| userdata | FBE + fsverity + metadata encryption |
| kernel | KASLR, PAN, HARDENED_USERCOPY, STATIC_USERMODEHELPER, SELinux enforcing, no devmem/userns/kexec/debug-info; `CONFIG_MODULES=y` (unsigned modules OK *if* you get root); `CONFIG_KALLSYMS=y` (no `_ALL` — data syms need structural recovery) |
| adbd | TCP :5555 always on (init.mt8696.rc); wireless-debugging pairing UI absent |
| recovery | sideload-only, accepts Amazon-signed OTAs only |

## 10. Quick pointers for common tasks

- **Pull a partition image**: `dd if=/dev/block/by-name/<part>` needs root;
  without root only world-readable sysfs/proc.
- **Kernel symbols**: decompress boot.img kernel (gzip @0x800) →
  `vmlinux-to-elf` → kallsyms gives *functions* unreliably on this build —
  verify by disassembly; find *data* symbols by structural pattern (see
  `tools/ksym_hunt*.py`, `ptrscan.py`, `OFFSETS-RS8186.md`).
- **Inspect super images**: `tools/sdat2img.py` → raw ext4 →
  `tools/ext4dump.py` or mount loopback.
- **Parse vbmeta**: `tools/avbparse.py` / `avbtool.py`.
- **dtbo**: `tools/dto_extract.py` → `.dtb` → `dtc -I dtb`.
- **Runtime tunables without rebuild**: `/data/local/tmp/ionstack.conf`
  (GhostLock), `/proc/config.gz`, `/proc/idme` (FOS flags).
- **Survives reboot**: `pm disable-user`, `pm suspend` (OTA), enabled
  accessibility services (unless the app is force-stopped).
