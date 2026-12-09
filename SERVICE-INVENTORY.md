# Init service inventory — karat / RS8186.3977N

Every `service` block parsed from the init .rc files extracted out of the
system/vendor/product images (see FIRMWARE-MAP.md for the SAR layout).

Notes:
- The same service name can appear in several files: factory_init.rc,
  meta_init.rc etc. are MTK boot-mode variants — only one set runs per boot.
- `disabled` = declared but only started by a property/event trigger.
- seclabel shows the SELinux domain where declared (blank = inherits).
- Paths are device-absolute (SAR root = system image root).

| service | binary | class | user | seclabel | capabilities | disabled | rc file |
|---|---|---|---|---|---|---|---|

| adbd | /apex/com.android.adbd/bin/adbd | core |  | u:r:adbd:s0 |  | yes | /system/apex/com.android.adbd/etc/init.rc |
| adbd | /system/bin/adbd | core |  | u:r:adbd:s0 |  | yes | /system/etc/init/hw/init.usb.rc |
| adbd | /apex/com.android.adbd/bin/adbd | core |  | u:r:adbd:s0 |  | yes | /vendor/etc/init/hw/factory_init.rc |
| adbd | /apex/com.android.adbd/bin/adbd | core |  | u:r:adbd:s0 |  | yes | /vendor/etc/init/hw/meta_init.rc |
| akmd8963 | /system/bin/akmd8963 |  | system |  |  | yes | /vendor/etc/init/hw/factory_init.project.rc |
| amazonthermal-1.0 | /vendor/bin/hw/fireos.hardware.amazonthermal@1.0-service | hal | system |  |  |  | /vendor/etc/init/fireos.hardware.amazonthermal@1.0-service.rc |
| amzn_drmprov_check | /vendor/bin/amzn_drmprov_check | main | root |  |  | yes | /vendor/etc/init/hw/init.project.rc |
| amzn_mmc_utils | /system/system_ext/bin/amzn_mmc_utils |  |  |  |  | yes | /system/system_ext/etc/init/amzn_mmc_utils.rc |
| amzn_xo_tool | /vendor/bin/amzn_xo_tool |  | system |  |  | yes | /vendor/etc/init/amzn_xo_tool.rc |
| amznsensorsdynamicpersistenced | /system/system_ext/bin/amzn_sensors_dynamic_persistenced | main | system |  |  | yes | /system/system_ext/etc/init/amznsensorsdynamicpersistenced.init.rc |
| android-hardware-media-c2-hal-1-1 | /vendor/bin/hw/android.hardware.media.c2@1.1-mediatek | hal | mediacodec |  |  |  | /vendor/etc/init/android.hardware.media.c2@1.1-mediatek.rc |
| apexd | /system/bin/apexd | core | root |  |  |  | /system/etc/init/apexd.rc |
| apexd-bootstrap | /system/bin/apexd |  | root |  |  | yes | /system/etc/init/apexd.rc |
| apexd-snapshotde | /system/bin/apexd |  | root |  |  | yes | /system/etc/init/apexd.rc |
| appstoreapkdropboxd | /system_ext/bin/appstoreapkdropboxd | main | system |  | CHOWN FOWNER FSETID | yes | /system/system_ext/etc/init/appstoreapkdropboxd.rc |
| audio_avsync_tune | /vendor/bin/audio_avsync_tune.sh | main |  | u:r:audio_avsync_tune:s0 |  | yes | /vendor/etc/init/hw/init.mt8696.rc |
| audio_sys_init | /vendor/bin/audio_sys_init.sh | main |  | u:r:audio_sys_init:s0 |  | yes | /vendor/etc/init/hw/init.mt8696.rc |
| audioserver | /system/bin/audioserver | core | audioserver |  | BLOCK_SUSPEND SYS_NICE # Metatag(perf_media_rt.aosp) oneline |  | /system/etc/init/audioserver.rc |
| backup_allowlist | /system_ext/bin/backup_allowlist | main | system |  | CHOWN | yes | /system/system_ext/etc/init/backup_allowlist.rc |
| blank_screen | /system/bin/blank_screen |  | system |  |  |  | /system/etc/init/blank_screen.rc |
| bluetooth-1-0 | /vendor/bin/hw/android.hardware.bluetooth@1.0-service-mediatek | hal | bluetooth |  | SYS_NICE NET_ADMIN NET_RAW |  | /vendor/etc/init/android.hardware.bluetooth@1.0-service-mediatek.rc |
| boot_complete | /vendor/bin/boot_complete.sh | main |  | u:r:boot_complete:s0 |  | yes | /vendor/etc/init/hw/init.mt8696.rc |
| bootanim | /system/system_ext/bin/fireos_bootanimation | core | graphics |  |  | yes | /system/system_ext/etc/init/fireos_bootanim.rc |
| boottrace | /system/bin/atrace |  |  |  |  | yes | /system/etc/init/atrace.rc |
| boringssl_self_test32 | /system/bin/boringssl_self_test32 |  |  |  |  |  | /system/etc/init/hw/init.rc |
| boringssl_self_test32_vendor | /vendor/bin/boringssl_self_test32 |  |  |  |  |  | /vendor/etc/init/boringssl_self_test.rc |
| boringssl_self_test64 | /system/bin/boringssl_self_test64 |  |  |  |  |  | /system/etc/init/hw/init.rc |
| boringssl_self_test64_vendor | /vendor/bin/boringssl_self_test64 |  |  |  |  |  | /vendor/etc/init/boringssl_self_test.rc |
| boringssl_self_test_apex32 | /apex/com.android.conscrypt/bin/boringssl_self_test32 |  |  |  |  |  | /system/etc/init/hw/init.rc |
| boringssl_self_test_apex64 | /apex/com.android.conscrypt/bin/boringssl_self_test64 |  |  |  |  |  | /system/etc/init/hw/init.rc |
| bpfloader | /system/bin/bpfloader |  |  |  | CHOWN SYS_ADMIN |  | /system/etc/init/bpfloader.rc |
| bridged | /vendor/bin/bridged | main | wifi |  | NET_ADMIN NET_RAW | yes | /vendor/etc/init/bridged.android.rc |
| btmac | /vendor/bin/btmac |  | system |  |  | yes | /vendor/etc/init/btmac.rc |
| bugreport | /system/bin/dumpstate | late_start |  |  |  | yes | /vendor/etc/init/hw/init.mt8696.rc |
| bugreportd | /system/bin/dumpstate | main |  |  |  | yes | /system/etc/init/dumpstate.rc |
| bugreportminimal | /system/bin/dumpstate | main |  |  |  | yes | /system/etc/init/dumpstate.rc |
| ccci_mdinit | /vendor/bin/ccci_mdinit |  | system |  |  |  | /vendor/etc/init/hw/factory_init.rc |
| ccci_mdinit | /vendor/bin/ccci_mdinit |  | system |  |  |  | /vendor/etc/init/hw/meta_init.modem.rc |
| ccci_rpcd | /vendor/bin/ccci_rpcd |  | radio |  |  |  | /vendor/etc/init/hw/factory_init.rc |
| ccci_rpcd | /vendor/bin/ccci_rpcd |  | radio |  |  |  | /vendor/etc/init/hw/meta_init.modem.rc |
| chown_tiramisubootsupport | /system/bin/sh | main | system | u:r:chown_tiramisubootsupport:s0 | CHOWN | yes | /system/system_ext/etc/init/chown_tiramisubootsupport.rc |
| clear-bcb | /system/bin/uncrypt | main |  |  |  | yes | /system/etc/init/uncrypt.rc |
| cloudpairingd | /system/system_ext/bin/cloud_pairing_service | main | root |  |  | yes | /init.cloudpairingd.rc |
| cloudpairingd | /system/system_ext/bin/cloud_pairing_service | main | root |  |  | yes | /system/system_ext/etc/init/init.cloudpairingd.rc |
| connectivityhal-1.0 | /vendor/bin/hw/fireos.hardware.connectivity.connectivityhal@1.0-service | hal | system |  | NET_ADMIN |  | /vendor/etc/init/fireos.hardware.connectivity.connectivityhal@1.0-service.rc |
| connsyslogger | /system/bin/connsyslogger | main | shell |  |  |  | /vendor/etc/init/hw/meta_init.rc |
| console | /system/bin/sh | core | root | u:r:shell:s0 |  | yes | /init.recovery.mt8696.rc |
| console | /system/bin/sh | core | shell | u:r:shell:s0 |  | yes | /system/etc/init/hw/init.rc |
| console | /system/bin/sh | core | shell | u:r:shell:s0 |  | yes | /vendor/etc/init/hw/factory_init.rc |
| console | /system/bin/sh | core | shell | u:r:shell:s0 |  | yes | /vendor/etc/init/hw/meta_init.rc |
| credstore | /system/bin/credstore | core | credstore |  |  |  | /system/etc/init/credstore.rc |
| credstore | /system/bin/credstore | core | credstore |  |  | yes | /system/system_ext/etc/init/firetv_credstore_disabled.rc |
| derive_sdk | /apex/com.android.sdkext/bin/derive_sdk |  | nobody |  |  | yes | /system/apex/com.android.sdkext/etc/derive_sdk.rc |
| devcfg | /vendor/bin/devcfg.sh | main |  | u:r:devcfg:s0 |  | yes | /vendor/etc/init/hw/init.mt8696.rc |
| devicetype | /vendor/bin/devicetype_service |  |  |  |  | yes | /vendor/etc/init/devicetype.rc |
| dha_self_test | /vendor/bin/amzn_dha_self_test.sh |  | keystore |  |  | yes | /vendor/etc/init/hw/init.project.rc |
| drm | /system/bin/drmserver | main | drm |  |  |  | /system/etc/init/drmserver.rc |
| drmkey_backup | /vendor/bin/amzn_drmprov_tool | hal | root |  |  | yes | /vendor/etc/init/fireos.hardware.drmprov@2.0-service.rc |
| drmprov-2.0 | /vendor/bin/hw/fireos.hardware.drmprov@2.0-service | hal | system |  |  |  | /vendor/etc/init/fireos.hardware.drmprov@2.0-service.rc |
| dualmdlogger | /system/bin/dualmdlogger | main | shell |  |  | yes | /vendor/etc/init/hw/factory_init.rc |
| dumpstate | /system/bin/dumpstate | main |  |  |  | yes | /system/etc/init/dumpstate.rc |
| dumpstatez | /system/bin/dumpstate | main |  |  |  | yes | /system/etc/init/dumpstate.rc |
| emdlogger1 | /system/bin/emdlogger1 | main | shell |  |  | yes | /vendor/etc/init/hw/factory_init.rc |
| emdlogger1 | /system/bin/emdlogger1 | main |  |  |  |  | /vendor/etc/init/hw/meta_init.rc |
| emdlogger2 | /system/bin/emdlogger2 | main | shell |  |  | yes | /vendor/etc/init/hw/factory_init.rc |
| emdlogger3 | /system/bin/emdlogger3 | main | shell |  |  | yes | /vendor/etc/init/hw/factory_init.rc |
| emdlogger5 | /system/bin/emdlogger5 | main | shell |  |  | yes | /vendor/etc/init/hw/factory_init.rc |
| emdlogger6 | /system/bin/emdlogger6 | main | shell |  |  | yes | /vendor/etc/init/hw/factory_init.rc |
| factory_no_image | /vendor/bin/factory |  | root |  | BLOCK_SUSPEND NET_RAW NET_ADMIN SYS_ADMIN SYS_BOOT |  | /vendor/etc/init/hw/factory_init.rc |
| fireosdha-2.0 | /vendor/bin/hw/fireos.hardware.fireosdha@2.0-service | hal | keystore |  |  |  | /vendor/etc/init/fireos.hardware.fireosdha@2.0-service.rc |
| fosflags | /init.fosflags.sh | core |  | u:r:fosflags:s0 |  |  | /system/system_ext/etc/init/fosflags.rc |
| fuelgauged | /vendor/bin/fuelgauged | main | system |  |  |  | /vendor/etc/init/hw/factory_init.rc |
| fuelgauged | /vendor/bin/fuelgauged | main | system |  |  |  | /vendor/etc/init/hw/meta_init.rc |
| fuse_usbotg | /system/bin/sdcard | late_start |  |  |  | yes | /vendor/etc/init/hw/init.project.rc |
| gatekeeperd | /system/bin/gatekeeperd | late_start | system |  |  |  | /system/etc/init/gatekeeperd.rc |
| gbe | /vendor/bin/gbe | main | system |  |  |  | /vendor/etc/init/gbe.rc |
| gpu | /system/bin/gpuservice | core | gpu_service |  |  |  | /system/etc/init/gpuservice.rc |
| gsid | /system/bin/gsid |  | root |  |  | yes | /system/etc/init/gsid.rc |
| hdmi-1-1 | /vendor/bin/hw/vendor.mediatek.hardware.hdmi@1.1-service | main | system |  |  |  | /vendor/etc/init/vendor.mediatek.hardware.hdmi@1.1-service.rc |
| hdmitxinfosvc | /vendor/bin/hw/fireos.hardware.hdmitxinfo@1.0-service | hal | system |  |  |  | /vendor/etc/init/fireos.hardware.hdmitxinfo@1.0-service.rc |
| health-hal-2-1 | /vendor/bin/hw/android.hardware.health@2.1-service | hal | system |  | WAKE_ALARM |  | /vendor/etc/init/android.hardware.health@2.1-service.rc |
| heapprofd | /system/bin/heapprofd | late_start | nobody |  | KILL DAC_READ_SEARCH | yes | /system/etc/init/heapprofd.rc |
| hidl_memory | /system/bin/hw/android.hidl.allocator@1.0-service | hal | system |  |  |  | /system/etc/init/android.hidl.allocator@1.0-service.rc |
| hostapd | /vendor/bin/hw/hostapd | main | wifi |  | NET_ADMIN NET_RAW | yes | /vendor/etc/init/hostapd.fos.rc |
| hwservicemanager | /system/bin/hwservicemanager | animation | system |  |  | yes | /system/etc/init/hwservicemanager.rc |
| idmap2d | /system/bin/idmap2d | main | system |  |  |  | /system/etc/init/idmap2d.rc |
| idme-1.0 | /vendor/bin/hw/fireos.hardware.idme@1.0-service | hal | system |  |  |  | /vendor/etc/init/fireos.hardware.idme@1.0-service.rc |
| incidentd | /system/bin/incidentd | main | incidentd |  | KILL SYS_PTRACE |  | /system/etc/init/incidentd.rc |
| inlocservice | /system_ext/bin/inlocservice | main | vendor_inloc | u:r:inlocservice:s0 |  | yes | /system/system_ext/etc/init/init.inlocservice.rc |
| installd | /system/bin/installd | main |  |  |  |  | /system/etc/init/installd.rc |
| integrity_logger | /vendor/bin/integrity_logger | late_start | system |  |  |  | /vendor/etc/init/integrity_logger.rc |
| iorapd | /system/bin/iorapd | main | iorapd |  | DAC_READ_SEARCH |  | /system/etc/init/iorapd.rc |
| keymanage-1-0 | /vendor/bin/hw/vendor.mediatek.hardware.keymanage@1.0-service | hal | system |  |  |  | /vendor/etc/init/vendor.mediatek.hardware.keymanage@1.0-service.rc |
| keystore | /system/bin/keystore | main | keystore |  |  |  | /system/etc/init/keystore.rc |
| llkd-0 | /system/bin/llkd | late_start | llkd |  | KILL IPC_LOCK | yes | /system/etc/init/llkd.rc |
| lmkd | /system/bin/lmkd | core | lmkd |  | DAC_OVERRIDE KILL IPC_LOCK SYS_NICE SYS_RESOURCE |  | /system/etc/init/lmkd.rc |
| logd | /system/bin/logd |  | logd |  | SYSLOG AUDIT_CONTROL |  | /system/etc/init/logd.rc |
| logd-auditctl | /system/bin/auditctl |  | logd |  | AUDIT_CONTROL | yes | /system/etc/init/logd.rc |
| logd-reinit | /system/bin/logd |  | logd |  |  | yes | /system/etc/init/logd.rc |
| logd-reinitLUI | /system/bin/logd |  |  |  |  | yes | /system/etc/init/logd.rc |
| logd-shutdownLUI | /system/bin/logd |  | logd |  |  | yes | /system/system_ext/etc/init/amazon_logd_new.rc |
| loghidlsysservice | /system/bin/loghidlsysservice | main | root |  |  | yes | /vendor/etc/init/hw/init.mt8696.rc |
| loghidlsysservice | /system/bin/loghidlsysservice | main | shell |  |  |  | /vendor/etc/init/hw/meta_init.rc |
| loghidlvendorservice | /vendor/bin/loghidlvendorservice | main | shell |  |  |  | /vendor/etc/init/hw/meta_init.rc |
| lpdumpd | /system/bin/lpdumpd |  | system |  |  | yes | /system/etc/init/lpdumpd.rc |
| mdlogger | /system/bin/mdlogger | main | shell |  |  | yes | /vendor/etc/init/hw/factory_init.rc |
| mdnsd | /system/bin/mdnsd | main | mdnsr |  |  | yes | /system/etc/init/mdnsd.rc |
| media | /system/bin/mediaserver | main | media |  |  |  | /system/etc/init/mediaserver.rc |
| media.swcodec | /apex/com.android.media.swcodec/bin/mediaswcodec | main | mediacodec |  |  |  | /system/apex/com.android.media.swcodec/etc/init.rc |
| mediaextractor | /system/bin/mediaextractor | main | mediaex |  |  |  | /system/etc/init/mediaextractor.rc |
| mediametrics | /system/bin/mediametrics | main | media |  |  |  | /system/etc/init/mediametrics.rc |
| mediametrics-1.0 | /vendor/bin/hw/fireos.hardware.mediametrics@1.0-service | hal | system |  |  |  | /vendor/etc/init/fireos.hardware.mediametrics@1.0-service.rc |
| meta_tst | /vendor/bin/meta_tst |  |  |  |  |  | /vendor/etc/init/hw/meta_init.rc |
| migrate_voices | /system/bin/sh | main | system | u:r:migrate_voices:s0 | CHOWN | yes | /system/system_ext/etc/init/voice.rc |
| msensord | /system/bin/msensord |  | system |  |  |  | /vendor/etc/init/hw/factory_init.project.rc |
| mtpd | /system/bin/mtpd | main | vpn |  | NET_ADMIN NET_RAW | yes | /system/etc/init/mtpd.rc |
| neo-coordinator | /system/bin/neo-service-coordinator |  | root |  |  |  | /system/etc/init/init.neo-service-coordinator.rc |
| neo-init | /system/bin/neo-init |  | root |  |  |  | /system/etc/init/init.neo-init.rc |
| netd | /system/bin/netd | main |  |  | CHOWN DAC_OVERRIDE DAC_READ_SEARCH FOWNER IPC_LOCK KILL NET_ADMIN NET_BIND_SERVICE NET_RAW SETUID SETGID |  | /system/etc/init/netd.rc |
| networkpower-1.0 | /vendor/bin/hw/fireos.hardware.connectivity.networkpower@1.0-service | hal | root |  |  |  | /vendor/etc/init/fireos.hardware.connectivity.networkpower@1.0-service.rc |
| nvram_daemon | /vendor/bin/nvram_daemon | main | root |  |  |  | /vendor/etc/init/hw/factory_init.rc |
| nvram_daemon | /vendor/bin/nvram_daemon | main | root |  |  |  | /vendor/etc/init/hw/meta_init.rc |
| perfmonitord | /system/system_ext/bin/perfmonitord | main | root |  |  |  | /init.perfmonitord_fos8.rc |
| perfstatsd | /system/system_ext/bin/perfstatsd | main | root |  |  | yes | /system/system_ext/etc/init/init.perfstatsd.rc |
| permission_check | /vendor/bin/permission_check |  | root |  |  |  | /vendor/etc/init/hw/factory_init.rc |
| permission_check | /vendor/bin/permission_check |  | root |  |  |  | /vendor/etc/init/hw/meta_init.modem.rc |
| power-hal-1-0 | /vendor/bin/hw/vendor.mediatek.hardware.mtkpower@1.0-service | hal | system |  | NET_ADMIN |  | /vendor/etc/init/vendor.mediatek.hardware.mtkpower@1.0-service.rc |
| racoon | /system/bin/racoon | main | vpn |  | NET_ADMIN NET_BIND_SERVICE NET_RAW | yes | /system/etc/init/racoon.rc |
| read_diskstat | /system/system_ext/bin/read_diskstat.sh |  |  |  |  | yes | /system/system_ext/etc/init/read_diskstat.rc |
| read_lifetime | /system/system_ext/bin/read_lifetime.sh |  |  |  |  | yes | /system/system_ext/etc/init/read_lifetime.rc |
| remotedevicemanager | /system_ext/bin/remotedevicemanager |  | system |  |  | yes | /system/system_ext/etc/init/remotedevicemanager.rc |
| rss_hwm_reset | /system/bin/rss_hwm_reset | late_start | nobody |  | DAC_OVERRIDE | yes | /system/etc/init/rss_hwm_reset.rc |
| salenativeservice_daemon | /system_ext/bin/salenativeservice_daemon | main | system |  |  | yes | /system/system_ext/etc/init/sale_init.rc |
| servicemanager | /system/bin/servicemanager | core | system |  |  |  | /system/etc/init/servicemanager.rc |
| setup-bcb | /system/bin/uncrypt | main |  |  |  | yes | /system/etc/init/uncrypt.rc |
| smarthomed | /system/bin/SmartHomed | main | vendor_smarthome | u:r:smarthomed:s0 |  | yes | /system/etc/init/smarthomed.rc |
| spm_script | /vendor/bin/spm_loader |  | system |  |  |  | /vendor/etc/init/hw/factory_init.project.rc |
| spm_script | /vendor/bin/spm_loader |  | system |  |  |  | /vendor/etc/init/hw/meta_init.project.rc |
| starboard-1.0 | /vendor/bin/hw/fireos.hardware.starboard@1.0-service | hal | system |  |  |  | /vendor/etc/init/fireos.hardware.starboard@1.0-service.rc |
| start_forward | /vendor/bin/wifi_forward.sh |  |  |  |  | yes | /vendor/etc/init/init.hostap.rc |
| start_forward_eth | /vendor/bin/wifi_forward.sh |  |  |  |  | yes | /vendor/etc/init/init.hostap.rc |
| statsd | /apex/com.android.os.statsd/bin/statsd | main | statsd |  |  |  | /system/apex/com.android.os.statsd/etc/init.rc |
| stop_forward | /vendor/bin/wifi_forward.sh |  |  |  |  | yes | /vendor/etc/init/init.hostap.rc |
| storaged | /system/bin/storaged | main | root |  | DAC_READ_SEARCH |  | /system/etc/init/storaged.rc |
| surfaceflinger | /system/bin/surfaceflinger | core | system |  | SYS_NICE |  | /system/etc/init/surfaceflinger.rc |
| system_suspend | /system/bin/hw/android.system.suspend@1.0-service | early_hal | system |  | BLOCK_SUSPEND |  | /system/etc/init/android.system.suspend@1.0-service.rc |
| tee-supplicant | /vendor/bin/tee-supplicant | late_start |  |  | SYS_RAWIO |  | /vendor/etc/init/tee-supplicant.rc |
| thermal | /vendor/bin/thermal | main | system |  |  |  | /vendor/etc/init/init.thermal.rc |
| thermal_manager | /vendor/bin/thermal_manager |  | root |  |  |  | /vendor/etc/init/hw/factory_init.rc |
| time_update | /system/bin/time_update.sh |  | root |  |  | yes | /system/system_ext/etc/init/timeupdate.rc |
| tombstoned | /system/bin/tombstoned |  | tombstoned |  |  |  | /system/etc/init/tombstoned.rc |
| traced | /system/bin/traced | late_start | nobody |  |  | yes | /system/etc/init/perfetto.rc |
| traced_perf | /system/bin/traced_perf | late_start | nobody |  | KILL DAC_READ_SEARCH | yes | /system/etc/init/traced_perf.rc |
| traced_probes | /system/bin/traced_probes | late_start | nobody |  | DAC_READ_SEARCH | yes | /system/etc/init/perfetto.rc |
| ueventd | /system/bin/ueventd | core |  | u:r:ueventd:s0 |  |  | /system/etc/init/hw/init.rc |
| ueventd | /system/bin/ueventd | core |  | u:r:ueventd:s0 |  |  | /vendor/etc/init/hw/factory_init.rc |
| ueventd | /system/bin/ueventd | core |  | u:r:ueventd:s0 |  |  | /vendor/etc/init/hw/meta_init.rc |
| uncrypt | /system/bin/uncrypt | main |  |  |  | yes | /system/etc/init/uncrypt.rc |
| update_verifier | /system/bin/update_verifier |  | root |  |  |  | /system/etc/init/update_verifier.rc |
| update_verifier_nonencrypted | /system/bin/update_verifier |  | root |  |  |  | /system/etc/init/update_verifier.rc |
| usb_cp_type | /system/bin/amzn_usb_cp_type.sh |  | root |  |  | yes | /vendor/etc/init/hw/init.project.rc |
| usbd | /system/bin/usbd | late_start | root |  |  |  | /system/etc/init/usbd.rc |
| vendor.audio-hal | /vendor/bin/hw/fireos.hardware.audio.service | hal | audioserver |  | BLOCK_SUSPEND SYS_NICE # Metatag(media_extensions.aosp) oneline |  | /vendor/etc/init/fireos.hardware.audio.service.rc |
| vendor.avsyncservice | /vendor/bin/avsyncservice | main | system |  |  |  | /vendor/etc/init/avsyncservice.rc |
| vendor.cas-hal-1-2 | /vendor/bin/hw/android.hardware.cas@1.2-service | hal | media |  |  |  | /vendor/etc/init/android.hardware.cas@1.2-service.rc |
| vendor.ccci_fsd | /vendor/bin/ccci_fsd |  | radio |  |  |  | /vendor/etc/init/hw/factory_init.rc |
| vendor.ccci_fsd | /vendor/bin/ccci_fsd |  | radio |  |  |  | /vendor/etc/init/hw/meta_init.modem.rc |
| vendor.cec-hal-1-0 | /vendor/bin/hw/android.hardware.tv.cec@1.0-service-mediatek | hal | system |  |  |  | /vendor/etc/init/android.hardware.tv.cec@1.0-service-mediatek.rc |
| vendor.drm-clearkey-hal-1-3 | /vendor/bin/hw/android.hardware.drm@1.3-service.clearkey | hal | media |  |  |  | /vendor/etc/init/android.hardware.drm@1.3-service.clearkey.rc |
| vendor.drm-playready-hal-1-3 | /vendor/bin/hw/android.hardware.drm@1.3-service.playready | hal | media |  |  |  | /vendor/etc/init/android.hardware.drm@1.3-service.playready.rc |
| vendor.drm-widevine-hal-1-3 | /vendor/bin/hw/android.hardware.drm@1.3-service.widevine | hal | media |  | SYS_NICE |  | /vendor/etc/init/android.hardware.drm@1.3-service.widevine.rc |
| vendor.gatekeeper-1-0 | /vendor/bin/hw/android.hardware.gatekeeper@1.0-service | hal | system |  |  |  | /vendor/etc/init/android.hardware.gatekeeper@1.0-service.rc |
| vendor.gralloc-4-0 | /vendor/bin/hw/android.hardware.graphics.allocator@4.0-service | hal | system |  | SYS_NICE |  | /vendor/etc/init/android.hardware.graphics.allocator@4.0-service-mediatek.rc |
| vendor.hdcp-hal-1-0 | /vendor/bin/hw/fireos.hardware.hdcp@1.0-service | hal | media |  |  |  | /vendor/etc/init/fireos.hardware.hdcp@1.0-service.rc |
| vendor.hwcomposer-2-1 | /vendor/bin/hw/android.hardware.graphics.composer@2.1-service | hal | system |  | SYS_NICE |  | /vendor/etc/init/android.hardware.graphics.composer@2.1-service.rc |
| vendor.keymaster-4-0-optee | /vendor/bin/hw/android.hardware.keymaster@4.0-service.optee | early_hal | system |  |  |  | /vendor/etc/init/android.hardware.keymaster@4.0-service.optee.rc |
| vendor.media.omx | /vendor/bin/hw/android.hardware.media.omx@1.0-service | main | mediacodec |  |  |  | /vendor/etc/init/android.hardware.media.omx@1.0-mtk-service.rc |
| vendor.media.omx | /vendor/bin/hw/android.hardware.media.omx@1.0-service | main | mediacodec |  |  |  | /vendor/etc/init/android.hardware.media.omx@1.0-service.rc |
| vendor.memtrack-hal-1-0 | /vendor/bin/hw/android.hardware.memtrack@1.0-service | hal | system |  |  |  | /vendor/etc/init/android.hardware.memtrack@1.0-service.rc |
| vendor.move_data_sh | /system/bin/move_widevine_data.sh | late_start | media |  |  | yes | /vendor/etc/init/android.hardware.drm@1.3-service.widevine.rc |
| vendor.thermal-hal-2-0.mtk | /vendor/bin/hw/android.hardware.thermal@2.0-service.mtk | hal | system |  |  |  | /vendor/etc/init/android.hardware.thermal@2.0-service.mtk.rc |
| vendor.tv-input-1-0 | /vendor/bin/hw/android.hardware.tv.input@1.0-service | hal | system |  |  |  | /vendor/etc/init/android.hardware.tv.input@1.0-service.rc |
| vendor.usb-hal-1-1 | /vendor/bin/hw/android.hardware.usb@1.1-service-mediatek | hal | root |  |                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |  | /vendor/etc/init/android.hardware.usb@1.1-service-mediatek.rc |
| vendor.wifi_hal_legacy | /vendor/bin/hw/android.hardware.wifi@1.0-service | hal | wifi |  | NET_ADMIN NET_RAW SYS_MODULE |  | /vendor/etc/init/android.hardware.wifi@1.0-service.rc |
| vendor_flash_recovery | /vendor/bin/install-recovery.sh | main |  |  |  |  | /vendor/etc/init/vendor_flash_recovery.rc |
| vndservicemanager | /vendor/bin/vndservicemanager | core | system |  |  |  | /vendor/etc/init/vndservicemanager.rc |
| vold | /system/bin/vold | core |  |  |  |  | /system/etc/init/vold.rc |
| vpm_mount | /system/system_ext/bin/vpartition_new.sh |  |  |  |  | yes | /system/system_ext/etc/init/vpartition_new.rc |
| vpm_remove | /system/system_ext/bin/vpartition_new.sh |  |  |  |  | yes | /system/system_ext/etc/init/vpartition_new.rc |
| vpm_unmount | /system/system_ext/bin/vpartition_new.sh |  |  |  |  | yes | /system/system_ext/etc/init/vpartition_new.rc |
| vpm_verify | /system/system_ext/bin/vpartition_new.sh |  |  |  |  | yes | /system/system_ext/etc/init/vpartition_new.rc |
| vpud | /vendor/bin/vpud | main | media |  | SYS_NICE |  | /vendor/etc/init/vpud.rc |
| wait_for_keymaster | /system/bin/wait_for_keymaster |  | root |  |  |  | /system/etc/init/wait_for_keymaster.rc |
| watchdogd | /system/bin/watchdogd | core | root | u:r:watchdogd:s0 |  |  | /vendor/etc/init/hw/init.mt8696.rc |
| whad_cc | /system/system_ext/bin/whad_cc | main | system |  |  |  | /init.whad_cc.rc |
| wificond | /system/bin/wificond | main | wifi |  | NET_RAW NET_ADMIN |  | /system/etc/init/wificond.rc |
| wipe_fos_flags | /vendor/bin/wipe_fos_flags | core |  |  |  | yes | /vendor/etc/init/init.wipe_fos_flags.rc |
| wlan_stats | /vendor/bin/wlan_stats |  | wifi | u:r:wlan_stats:s0 |  |  | /init.wlan_stats.rc |
| wlan_stats | /vendor/bin/wlan_stats |  | wifi | u:r:wlan_stats:s0 |  |  | /vendor/etc/init/init.wlan_stats.rc |
| wpa_supplicant | /vendor/bin/hw/wpa_supplicant | main |  |  |  | yes | /vendor/etc/init/hw/init.connectivity.rc |
| zygote | /system/bin/app_process | main | root |  |  |  | /system/etc/init/hw/init.zygote32.rc |
