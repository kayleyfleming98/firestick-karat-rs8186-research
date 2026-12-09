# Fire OS 8.1.8.6 (karat / RS8186) — device quirks & reverse-engineering notes

Field notes from live-device analysis of a Fire TV Stick 4K Max 2nd Gen
(AFTKRT, `karat`) running `Amazon/karat/karat:11/RS8186.3977N/0033085688196:user/amz-p,release-keys`.
Everything here was verified over wireless ADB (`adb connect <ip>:5555`).

## ADB / developer flags

Fire OS ships with ADB enabled but leaves several developer flags unset,
which breaks apps that check for "developer mode" (e.g. Key Mapper):

| Setting | Value needed | Command |
|---|---|---|
| `development_settings_enabled` | `1` | `settings put global development_settings_enabled 1` |
| `adb_wifi_enabled` | `1` | `settings put global adb_wifi_enabled 1` |

After setting `adb_wifi_enabled`, adbd additionally exposes a TLS endpoint
(mDNS-advertised, observed on port 38453) alongside plain TCP :5555.

**There is no "Wireless debugging" pairing UI on Fire OS.** The Android 11+
"Pair device with pairing code" dialog does not exist — Amazon uses custom
settings apps. The pairing port only starts inside that dialog, so
apps requiring local ADB pairing (Key Mapper's "System Bridge", LADB)
cannot pair. `adb_wifi_enabled=1` + a running adbd is the ceiling.

## Remote buttons

Preset app-shortcut buttons on the remote are **not programmable** by
third-party apps — their key events are consumed inside `system_server`
before reaching the app layer, so accessibility-based remappers cannot
intercept them. Standard buttons (D-pad, Back, Home, Menu, Play/Pause)
behave normally and *are* visible to accessibility services.

## Accessibility services

- `settings put secure enabled_accessibility_services <pkg>/<service>`
  works, but a `force-stop` of the app causes Android to drop it from the
  enabled list — re-add it after force-stopping.
- Bound services confirmed working: `io.github.sds100.keymapper/.system.accessibility.MyAccessibilityService`,
  `projengmenu` (Projectivy) service.

## Media / performance

- **No hardware video encoder is exposed to apps.** The MT8696 media blocks
  are playback-only in this firmware; scrcpy falls back to software encode.
  Practical ceiling: ~480p/24fps/3Mbps H.264 stays usable; 720p/60 or H.265
  attempts tank to ~10fps (H.265 isn't even attempted — software only).
- Audio capture via scrcpy works with `--audio-source=playback`.
- **Root-gated telemetry** (denied even to `shell` uid):
  `/sys/class/thermal/thermal_zone*/temp`, `/sys/class/devfreq/13000000.gpu/*`.
  An unrooted overlay can only read `/proc/stat`, `/proc/meminfo`, FPS
  (self-render or display estimate), and BatteryManager (battery temp only).
- `/proc/config.gz` is readable and confirms kernel config (see research doc).

## Package management

- `pm disable-user` / `pm suspend` survive reboot; `suspended=true` on the
  OTA package (`com.amazon.software.ota` / updater) is the reliable way to
  stop Fire OS self-updating.
- 52-package debloat list is trivially scriptable via `pm list packages` +
  disable; restore with `pm enable`.

## Boot / verified boot (for the curious)

- Boot chain: BROM → preloader → `lk` (Little Kernel) → `boot`/`dtbo`/`vbmeta`.
  `lk` enforces Amazon-signed images; `vbmeta` hashtree/verification state
  analyzed in TEARDOWN-REPORT.md.
- Only known bypass: MediaTek BROM exploit (mtkclient/amonet over USB test
  points) → preloader-level code exec → seccfg unlock → flash. Requires
  opening the case; BROM is mask ROM so it's recoverable.
- Stock recovery has ADB **sideload-only** (accepts Amazon-signed OTAs),
  no shell — not usable for research.

## Firmware acquisition

Public OTA packages are cataloged at Pro-me3us/firestick_firmware and FTVDB.
RS8186.3977N `update-kindle-karat-RS8186_user_3977_*.bin` was still live on
Amazon CloudFront at time of writing. `avbtool` + `sdat2img`-style scripts
in `tools/` handle the payload (`.dat.br` → raw ext4 via brotli +
simg→raw conversion).
