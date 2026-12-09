# Fire TV Stick 4K Max (karat / AFTKRT) — Firmware Teardown
## Fire OS 8.1.8.6 (RS8186.3977N / 0033085688196) — dumped 2026-12-08

## Device identity
- Model: AFTKRT, codename `karat`, MTK MT8696 platform
- Userspace: **32-bit only** — `abilist=armeabi-v7a,armeabi`, `abilist64` empty (arm64 kernel, arm32 userspace)
- Android 11 / SDK 30, security patch 2025-12-01
- Kernel: `5.10.43-android12-9-gbc545f36ef3a` (arm64), phys load `0x40080000`
- Build type `user`, tags `amz-p,release-keys`; lab126 project `karat_fireos_ship_8186`

## Boot chain (verified)
1. **preloader.img** — `EMMC_BOOT` magic, MTK preloader (BROM companion; amonet attack surface)
2. **lk.bin** — Little Kernel bootloader, MTK secure-boot header `88 16 88 58`, name "lk"
3. **tz.img** — ARM Trusted Firmware / TrustZone, header name "atf"
4. **mcupm.img** — `tinysys-mcupm-RV33_A` microcontroller PM firmware
5. **boot.img** — header v0, page 0x800; kernel gzip @0x800 (11.3MB→30.9MB Image), ramdisk gzip @0xACA000 (745KB→1.3MB cpio)
6. **dtbo.img** — DTBO table magic `0xd7b7ab1e`, 1 overlay: thermal trip-points + CPU/GPU/WiFi cooling maps
7. **vbmeta.img** — AVB0, avbtool 1.1.0, SHA256_RSA2048, rollback_index=2, **flags=0 (full verification, nothing disabled)**
8. **super** (dynamic partitions) — system/product/vendor, dm-verity hashtree v1, FEC roots=2

## vbmeta descriptor summary
- Chain partition: `boot` (verified by key in boot footer, rollback loc 2)
- Hash descriptor: `dtbo`
- Hashtree (dm-verity): `system` (1.216 GB), `product` (16.7 MB), `vendor` (134 MB)
- Public key sha1: `d600abe20d26af039654c5bc1f474997d52185e3`
- Prop quirk: `product` partition fingerprint is `user/dev-keys` while vendor/system/dtbo are `amz-p,release-keys`

## Partition table (from device)
boot, boot_para, cache, dtbo, expdb, lk, logo, mcupm, metadata, misc, mmcblk0boot0/1, preloader, recovery, super, tee1, tee2, userdata, vbmeta

## fstab (ramdisk/fstab.mt8696)
- system/vendor/product: ext4 ro, `avb=vbmeta,logical,first_stage_mount`
- userdata: ext4 + **FBE aes-256-xts:v2 + inlinecrypt + fsverity + metadata encryption**
- Raw partitions: mcupm, cache, lk, para, misc, recovery, boot, logo, expdb, tee1, tee2, dtbo, vbmeta

## Ramdisk contents
- `avb/q-gsi.avbpubkey`, `r-gsi.avbpubkey`, `s-gsi.avbpubkey` — 3 allowed AVB verify keys (RSA pubkeys, 1032B each)
- `init` (1.3MB), `fstab.emmc`, `fstab.mt8696`, `debug_ramdisk/`

## init scripts of note
- `/init.fosflags.sh` — **FOS flags via /proc/idme**: `FOS_FLAGS_ADB_ON=0x1`, `CONSOLE_ON=0x4`, **`RAMDUMP_ON=0x8`**, `VERBOSITY_ON=0x10`, `ADB_AUTH_DISABLE=0x20`, `BOOT_DEXOPT=0x100`; `wipe_fos_flags` binary exists
- `/init.mt8696.rc` — model triggers AFTKM/AFTKRT/AFTMA08C15/AFTKA; sets `service.adb.tcp.port 5555` on boot (why wireless ADB works)

## Kernel config highlights (kernel-config.gz)
- `CONFIG_RANDOMIZE_BASE=y` (KASLR), `STRICT_KERNEL_RWX`, `HARDENED_USERCOPY`, `ARM64_SW_TTBR0_PAN`
- `CONFIG_KALLSYMS=y` — **full symbol table embedded in kernel image** (offset extraction feasible)
- `CONFIG_STATIC_USERMODEHELPER=y`, `SECURITY_SELINUX=y`, `DM_VERITY=y`
- Disabled: `DEBUG_INFO`, `DEVMEM`/`STRICT_DEVMEM`, `USER_NS`, `KEXEC`, `HIBERNATION`, `MODULE_SIG`
- `CONFIG_MODULES=y` (unsigned modules loadable if you get root)

## Files in this backup
- `firmware/update-kindle-karat-RS8186_user_3977_0033085688196.bin` — original OTA zip (MD5 verified)
- `firmware/RS8186-extracted/` — boot.img, images/*, vbmeta.img, .dat.br + transfer lists, build.prop, otacert
- `images/system.img` (1.22GB), `vendor.img` (136MB), `product.img` (17MB) — rebuilt ext4 images
- `system-manifest.txt` (4282 entries), `vendor-manifest.txt` (833), `product-manifest.txt` (344)
- `kernel-rs8186` (30.9MB decompressed ARM64 Image), `kernel-rs8186.gz`, `kernel-config.gz`
- `ramdisk/` — extracted cpio (fstab, init, avb keys)
- `dtbo/dtbo_0_id0_rev0.dtb` — device tree overlay
- `sdcard/` — user data pull
- `tools/` — avbtool.py, avbparse.py, dtbo_extract.py, sdat2img.py, ext4dump.py

## Security posture summary
- Verified boot: full AVB + dm-verity, no disabled flags, rollback index 2
- /data: FBE + fsverity + metadata encryption
- Kernel: KASLR, no debug info, no devmem, no userns, static usermodehelper, SELinux enforcing
- Attack surface noted: preloader (BROM), lk, tz, mcupm — all signed but present in cleartext-ish MTK formats
