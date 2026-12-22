<div align="center">

# Tapas GKI kernel for Redmi Note 12 4G / 4G NFC (tapas / topaz)

[![License: GPL-3.0](https://img.shields.io/badge/license-GPL--3.0-blue.svg)](LICENSE)
[![Third-Party Notices](https://img.shields.io/badge/notices-THIRD__PARTY_NOTICES-lightgrey.svg)](THIRD_PARTY_NOTICES.md)

</div>

> [!CAUTION]
> Flashing a kernel carries risk: bricked devices or data loss are possible. Back up your data and know how to restore stock boot before flashing.

---

## About

A personal fork of [WildKernels/GKI_KernelSU_SUSFS](https://github.com/WildKernels/GKI_KernelSU_SUSFS) that builds **5.15.x-android13** GKI kernels with root and root hiding for the Xiaomi Redmi Note 12 4G (tapas) and Redmi Note 12 4G NFC (topaz), to go with the crDroid 17.0 builds in [qqqUmo/crdroid_android](https://github.com/qqqUmo/crdroid_android) (`topaz-17.0`).

The kernel replaces the stock kernel in the crDroid ROM — flash it after the ROM if you want root.

---

## Features

- **KernelSU-Next** (pershoot's SUSFS fork) — root and manager
- **SUSFS** — root hiding (incl. Ptrace Leak Fix, Unicode Fix)
- **NoMount** — mount metamodule (shipped with the release)
- **KProfiles** — [beakthoven/Kprofiles](https://github.com/beakthoven/Kprofiles) driver (`CONFIG_KPROFILES=y`); pairs with the KProfiles app built into the crDroid ROM (Settings > Battery > KProfiles)
- **Baseband Guard** — partition protection
- **Networking** — WireGuard, IPSet, CIFS, BBRv3 + PLB (`CONFIG_TCP_CONG_BBR3`, default `bbr3`)
- **SSG I/O scheduler** — Samsung Generic scheduler, default mq scheduler (`CONFIG_MQ_IOSCHED_SSG=y`, 5.15)
- **LZ4KD zram compressor** — Huawei LZ4KD, default zram compressor (`CONFIG_CRYPTO_LZ4KD=y`, `CONFIG_ZRAM_DEF_COMP="lz4kd"`)
- **VPNHide Next** — built-in VPN-hiding driver, applied from the newest `vpnhide_next_backend` release at build time (`CONFIG_VPNHIDE=y`)
- **Performance** and **Misc baseline** — TMPFS xattr/ACL, OVERLAY_FS, KALLSYMS_ALL, etc.
- **DroidSpaces**, **USB Arsenal**, **NTSync**

---

## Build and update the kernel

1. Open **Actions → Build Kernels → Run workflow**.
2. Branch: **main**.
3. Use these inputs:

| Input | Value |
| --- | --- |
| Release Type | **Release** (or Pre-Release; CI creates no release) |
| Kernel Version | **5.15.x-android13** |
| Patch date | **lts** |
| ARM64 page size | **4k** |
| Kernel Branding | fixed to **Tapas** (the workflow input was removed to stay under GitHub's 25-input limit for `workflow_dispatch`) |
| Keep stock KMI generation suffix | checked |
| commit_mode | **latest** |
| Root Flavor | **KernelSU-Next** |
| **BBRv3** (tick this next to Networking), **SSG**, **LZ4KD**, **VPNHide**, SUSFS, NoMount, Baseband Guard, Networking, DroidSpaces, USB Arsenal, NTSync, Ptrace Patch, Unicode Fix, **KProfiles**, Misc baseline | checked |
| Performance | checked |
| Render release notes preview only | unchecked |

4. **Run workflow.** When it finishes, the release job publishes `r<N>` (r1, r2, …) under **Releases** with:
   - `5.15.<sublevel>-android13-lts-KernelSU-Next-AnyKernel3.zip` — the kernel to flash
   - KernelSU-Next manager APKs
   - `NoMount-Metamodule-*.zip`
   - `vpnhide-bridge.zip` and `vpnhide.apk` — VPNHide Next userspace (module + manager app) from the same release tag as the built-in VPNHide backend

Built with **Release Type = CI** (artifacts only, no release)? Then run **Actions → Release From Run → Run workflow** with that run's `source_run_id` and `release_type = Release/Pre-Release` to publish its artifacts without rebuilding.

The crDroid ROM workflow (`qqqUmo/crdroid_android`) attaches the newest `5.15.*-android13-*-KernelSU-Next-AnyKernel3.zip` from the latest release here to every new ROM release automatically. When a new kernel release `r<N>` is published, `sync-rom-kernel` dispatches `qqqUmo/crdroid_android` (`repository_dispatch` event `kernel-released`), whose `Sync latest kernel into ROM releases` workflow replaces the kernel zip in the latest published `topaz-*` ROM release right away (a 6-hour schedule is the fallback).

---

## Installation

1. Flash the ROM first (dirty flash keeps /data).
2. Flash `...-AnyKernel3.zip` right after it in recovery (OrangeFox) — the ROM zip overwrites the boot image, so the kernel has to be flashed again after every ROM update.
3. Open the KernelSU-Next manager; KProfiles needs this kernel, then Settings > Battery > KProfiles. For the manager, the `-spoofed-` APK from the release is the one that hides better (spoofed package/signature); it pairs with SUSFS.

### VPNHide Next userspace

VPNHide Next is built into the kernel (kpatch), so it needs the matching userspace pieces from the same release — do **not** flash `vpnhide-kmod-*.zip`, that is the loadable-module backend for stock kernels:

1. Flash `vpnhide-bridge.zip` in the KernelSU-Next manager and reboot. It runs the daemon and applies your app rules to `/dev/vpnhide_ctrl`; its version matches the built-in backend.
2. Install `vpnhide.apk`, enable it as a module for **System Framework** in LSPosed, and reboot.
3. Open **VPNHide Next** → Diagnostics to confirm the built-in backend is detected and the bridge loaded, then pick the target apps.

### Hiding the kernel name (uname spoof via SUSFS)

The kernel reports `5.15.227-android13-...-Tapas` in `uname -r`. SUSFS has built-in uname spoofing (`CONFIG_KSU_SUSFS_SPOOF_UNAME` is enabled in this build). Run this as root (the `ksu_susfs` tool is installed by the SUSFS module, normally `/data/adb/ksu/bin/ksu_susfs`), or put it in a module's `service.sh`:

```sh
ksu_susfs set_uname '5.15.148-android13-8-00004-ge488687c12ef-ab11838684' '#1 SMP PREEMPT Tue May 14 09:27:18 UTC 2024'
```

`ksu_susfs set_uname default default` restores the real strings. Only the `uname()` syscall release/version are spoofed at runtime; `/proc/config.gz` already serves the stock GKI config (stock-config). BRENE's `config_spoof_uname` sets the same strings, so use one or the other.

---

## Credits

Built on the work of:

- **WildKernels** — [GKI_KernelSU_SUSFS](https://github.com/WildKernels/GKI_KernelSU_SUSFS), [kernel_patches](https://github.com/WildKernels/kernel_patches)
- **KernelSU** — [tiann](https://github.com/tiann/KernelSU)
- **KernelSU-Next** — [rifsxd](https://github.com/KernelSU-Next/KernelSU-Next), SUSFS fork by [pershoot](https://github.com/pershoot/KernelSU-Next)
- **SUSFS** — [simonpunk](https://gitlab.com/simonpunk/susfs4ksu)
- **NoMount** — [maxsteeel](https://github.com/maxsteeel/nomount)
- **KProfiles** — [beakthoven](https://github.com/beakthoven/Kprofiles)
- **Baseband-guard** — [vc-teahouse](https://github.com/vc-teahouse/Baseband-guard)
- **DroidSpaces-OSS** — [ravindu644](https://github.com/ravindu644/Droidspaces-OSS)
- **AnyKernel3** — [osm0sis](https://github.com/osm0sis/AnyKernel3)
- **SSG I/O scheduler / LZ4KD** — [topnotchfreaks](https://github.com/topnotchfreaks/kernel_msm-5.15) (LZ4KD originally by Huawei)
- **VPNHide Next** — [soranerai](https://github.com/soranerai/vpnhide_next) / [vpnhide_next_backend](https://github.com/soranerai/vpnhide_next_backend)

See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for the full notices. Upstream docs and build internals: [WildKernels Wiki](https://github.com/WildKernels/GKI_KernelSU_SUSFS/wiki) and [docs/build-from-fork.md](docs/build-from-fork.md).
