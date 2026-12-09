# karat lk (Little Kernel) — fastboot surface & unlock mechanism
## Reverse-engineering notes from `images/lk.bin` (RS8186.3977N)

`lk.bin` (647,056 bytes) is the Android bootloader, flashed to `by-name/lk`
(`/dev/block/mmcblk0p8`). It is **verified by the preloader** before it runs
(see §5), and it implements a full fastboot interface with Amazon OEM
extensions — including an official-looking device-unlock mechanism.

All findings below were extracted with printable-string analysis
(`re.findall(rb'[ -~]{5,}')`) plus live-device verification. String offsets
are not given because lk.bin is a packed/relocated image; symbols are
internal (no kallsyms), so functions are identified by their log strings.

---

## 1. Reaching fastboot mode — verified live

**Trigger (repeatable, no root, works over WiFi ADB):**

```sh
adb connect <firestick-ip>:5555
adb -s <firestick-ip>:5555 reboot bootloader
```

**Observed behavior (verified 2026-12-09 on RS8186.3977N):**

1. ADB drops within ~5 s.
2. The stick enters lk fastboot and **stays there indefinitely** — it does
   not fall back to Android on its own (still offline after >75 s).
3. `fastboot devices` over the network shows **nothing** — fastboot is a
   USB-only protocol; the stick's USB-C port must be connected to a host
   (USB OTG cable to a PC) for `fastboot` to see it.
4. **Recovery: physical power cycle** (unplug/replug). The device boots
   normally afterwards; nothing is modified by merely entering fastboot.

lk.bin strings corroborate the entry paths:

```
=> FASTBOOT mode...
[FASTBOOT] reboot to boot loader via RTC bit
[FASTBOOT] reboot to boot loader via WDT bit
BOOT_TIME: %d
[LK] boot mode is DOWNLOAD_BOOT
set_clr_fastboot_mode
```

So besides `adb reboot bootloader`, lk also supports RTC-bit and
watchdog-bit bootloader entry (typical MTK "reboot meta" / key-combo path —
the exact key combo is in the button-scanning code, not yet identified).

## 2. Fastboot command surface (from lk.bin strings)

Standard-ish fastboot plus Amazon OEM commands:

| Command | Purpose (inferred) |
|---|---|
| `flash:` | flash a partition (standard fastboot `flash <part>`) |
| `getvar:` | read variables (`unlock_status`, `product`, …) |
| `flash:unlock` | **unlock the device** (see §3) |
| `flash:otucert` | stage a **one-time-unlock certificate** (base64) |
| `flash:otucode` | stage a **one-time-unlock code** (base64) |
| `oem relock` | relock the device |
| `oem flags [<type> <modifier>] <value>` | set OEM flags — log: *"oem flags command is restricted on locked hw"* (i.e. writable only when unlocked) |
| `oem idme` | read/write **IDME** variables (see §4) |
| `oem reboot-recovery` | reboot to recovery |
| `oem_avb_key =` | AVB key-related variable |

Supporting strings:

```
unlock_status
unlock_code
Lunlock_code
unlock failed
unlock code error
[AVB20] out_is_unlocked = 0x%x
ops->read_is_device_unlocked != ((void *)0)
androidboot.unlocked_kernel=false
androidboot.unlocked_kernel=true
Your device has been unlocked and can't be trusted
```

`androidboot.unlocked_kernel` is appended to the kernel cmdline when
unlocked — the kernel/userspace can detect unlock state from cmdline.

## 3. The unlock mechanism

lk contains a complete unlock implementation:

```
amzn_verify_unlock
amzn_verify_code_internal
amzn_verify_onetime_unlock_code
amzn_set_onetime_unlock_cert     [%s:%d] certification b64 decode failed
amzn_set_onetime_unlock_code     [%s:%d] unlock code b64 decode failed
amzn_onetime_unlock_b64_decode
%s: Cannot malloc key
%s: Cannot parse key
%s: Failed to get unlock key
%s: Failed to get unlock code
%s: Failed to get one time unlock cert
%s: Verify one time unlock cert fail, ret = %d
%s: Verify signed one time unlock code failed
%s: Device is one time unlocked
```

Interpretation:

- Two unlock paths appear to exist: a **signed unlock code**
  (`unlock_code`, verified via `amzn_verify_code_internal`) and a
  **one-time unlock** using a certificate + code pair staged via
  `flash:otucert`/`flash:otucode` and verified by
  `amzn_verify_onetime_unlock_code` (libtomcrypt RSA path — see §6).
- "one time unlocked" implies the OTU path can only be consumed once —
  consistent with Amazon issuing per-device unlock certs (if at all).
- Whether Amazon actually *issues* unlock codes/certs for karat is
  unknown; the code path exists regardless.
- On success, lk presumably clears the lock state (stored in IDME/seccfg
  region — see §4) and sets `androidboot.unlocked_kernel=true` +
  `out_is_unlocked` for AVB.

## 4. IDME — Amazon's device-identity store

lk has a full IDME (ID MEthod?) implementation — a key/value store kept
"in the boot area" and exposed in the device tree:

```
/idme                      (FDT node)
/idme/%s                   (per-variable nodes)
Error Idme data not present: magic number error
Error, failed to read idme from boot area.
WARNING: Failed to find IDME in boot area. Generating default idme ...
Error IDME: idme_update_var_ex: name not found / value is NULL / failed idme_write
Error IDME: idme_get_var / idme_update_var is not implemented
IDME: unexpected input failing!
not update idme in prod device          ← writes restricted on prod devices
The idme size is out of limit(0x%x).
The atag idme size is out of limit(0x%x).
idme_init_dev_tree_v2p1                  (IDME schema v2.1)
bootcount / bootmode / life_cycle_set_boot_reason / life_cycle_platform_init
```

- `oem idme` is the fastboot interface to it (exact syntax unconfirmed —
  likely `oem idme <get|set> <name> [value]`; only reachable in fastboot,
  which needs USB).
- IDME variables seen in strings: `unlock_code`, `bootcount`, `bootmode`,
  `life_cycle` fields. This is almost certainly where **lock state,
  unlock codes, and lifecycle flags live** — i.e. the modern equivalent of
  MTK `seccfg`.
- "not update idme in prod device" suggests IDME writes are gated on
  non-production (engineering) devices — or gated by unlock state.
- No dedicated `seccfg`/`proinfo`/`nvram`/`sec_ro` partition exists on
  karat (verified: `/dev/block/by-name` and
  `/dev/block/platform/soc/bootdevice/by-name` both list only the 19
  partitions in FIRMWARE-MAP.md §2). The legacy MTK names survive in
  `vendor/etc/partition_permission.sh` (`/mtd@seccfg` etc.) and
  `ueventd.karat.rc` (`by-name/seccfg`) as dead rules — IDME data most
  likely lives inside `boot_para` (`para`) or `expdb`.

## 5. Boot-chain verification (preloader → lk)

`preloader.img` strings document the secure-boot checks that run before
lk:

```
[ANTI-ROLLBACK] MCUPM version mismatch!
[ANTI-ROLLBACK] TEE version mismatch!
[ANTI-ROLLBACK] LK version mismatch!
[ANTI-ROLLBACK] Updating PL version / MCUPM version / LK version / TEE version
[ANTI-ROLLBACK] Efuse version: {PL: %x MCUPM: %x TEE: %x LK: %x}
RSA2048 signature of LK: (lk_size %d, lk_img_size %d)
Succeed to pass the LK verification, version of LK is 0x%x.
fail to do rsa2048 public key decryption / hw sha256 for lk data / pss decode
No version magic, bytes in img_ver pos is:
EMMC_BOOT magic (header at offset 0)
```

- lk is RSA-2048/PSS + hardware-SHA256 verified by preloader; efuse-stored
  anti-rollback versions cover PL, MCUPM, TEE **and LK** — you cannot
  roll lk back to an older vulnerable build even if you could flash it.
- lk itself checks AVB efuse versions for vbmeta/boot/recovery:
  `[AVB] read vbmeta efuse failed / boot efuse failed / recovery efuse failed`.
- TEE (`tz.img`) is verified the same way; `tee-supplicant` runs with
  `SYS_RAWIO` cap (vendor/etc/init/tee-supplicant.rc).

## 6. Build provenance leaked in lk.bin

Assert/file paths embedded via libtomcrypt:

```
/mnt/build/ws/199207/bootable/bootloader/ufbl-features/project/../features/libtomcrypt/src/pk/...
```

- Bootloader tree: `bootable/bootloader/ufbl-features` (Amazon "ufbl" —
  unified bootloader framework), built on MTK's lk base.
- Crypto: libtomcrypt (RSA/ASN.1 DER/UTCTime) for cert & signature parsing.
- `ro.boot.lk_buildtime=20260206065725`, `ro.boot.pl_buildtime=20260206`
  (from live device) — lk/pl built 2026-02-06, ~10 months before the
  kernel (2026-11-12/16).

## 7. What this means for unlocking/modding

1. **Fastboot is reachable** via `adb reboot bootloader` — but only
   useful with a USB OTG cable to a host PC (fastboot is USB-only).
2. **The command set exists**: `getvar`, `flash:unlock`, `flash:otucert`,
   `flash:otucode`, `oem idme`, `oem flags`, `oem relock`.
3. **The likely blockers**: (a) `flash:unlock`/OTU probably requires an
   Amazon-issued code/cert — the verification is RSA-signed, so codes
   can't be forged without Amazon's key; (b) IDME writes say "not update
   idme in prod device"; (c) even unlocked, flashing still goes through
   preloader RSA-2048 verification of lk/boot — unlock state may relax
   AVB in lk but NOT the preloader→lk signature check.
4. **The BROM route remains the realistic path**: preloader exploits
   (mtkclient/amonet) run before ALL of this — they can read/write raw
   eMMC including IDME regions, dump seccfg-equivalent data, and reflash
   preloader/lk themselves. lk's anti-rollback efuse versions mean a
   *modified* lk still needs valid signatures unless the exploit also
   handles efuse state.
5. **IDME is the thing to dump first** on any hardware access — it likely
   contains lock state, unlock_code slot, bootcount, lifecycle flags.
   Candidate storage: `boot_para`/`para` or `expdb` partition (or a
   reserved region — `/proc/idme` is the runtime view; check
   `cat /proc/idme/*` as shell if permitted).

## 8. Reproduction recipe

```sh
# 1. Get lk.bin from the public OTA (or dump by-name/lk with root)
# 2. Extract printable strings:
python - <<'EOF'
import re
data = open('lk.bin','rb').read()
for s in re.findall(rb'[ -~]{5,}', data):
    t = s.decode()
    if any(k in t.lower() for k in
           ['unlock','otuc','idme','fastboot','oem ','flash:','avb','efuse']):
        print(t)
EOF

# 3. Live-verify fastboot entry (stick on WiFi ADB):
adb connect <ip>:5555
adb -s <ip>:5555 reboot bootloader
# stick drops off network and waits in fastboot (USB only)
# attach USB OTG cable to PC, then:
fastboot devices
fastboot getvar all          # or: getvar unlocked / product / serialno
fastboot oem idme            # explore IDME (syntax TBD)
# to recover without USB: power-cycle the stick
```

## 9. Open questions

- Exact `oem idme` syntax and which IDME vars exist (needs fastboot+USB).
- Whether `flash:unlock` accepts a wildcard/test code on user builds —
  almost certainly not, but unverified.
- Which partition/region physically stores IDME (`para`? `expdb`? a
  reserved eMMC region? `/proc/idme` may reveal size/offset).
- Whether OTU certs have ever been issued for karat (check Amazon
  developer docs / Fire TV "developer options" unlock flow).
- The RTC/WDT-bit fastboot entry combo (probably a remote button hold at
  boot — lk button-scan code not yet reversed).
