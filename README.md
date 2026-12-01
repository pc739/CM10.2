# CM10.2 — Android 4.3.1 · LG Optimus L5 E610 · QEMU 移植版

CyanogenMod 10.2（Android 4.3.1）官方 e610 构建，移植进 QEMU 安卓模拟器，可正常开机进入系统界面。

## 验收结果

| 验收项 | 结果 |
| --- | --- |
| 开机完成标志（sys.boot_completed） | 通过，值为 1 |
| 画面合成（SurfaceFlinger 可见层 + 正常交换） | 通过 |
| 截图出真图（锁屏 / CM 欢迎向导） | 通过 |
| 进程崩溃（无效指针 SIGSEGV） | 0 次 |

## 基础信息

- 源包：`cm-10.2-20131128-UNOFFICIAL-e610.zip`（156MB，AndroidFileHost）
- 系统版本：Android 4.3.1（Jelly Bean），版本代号 JLS 系列
- 设备：LG Optimus L5（e610 / m4），ARMv7 Cortex-A5，480×320
- 运行内核：QEMU 金鱼 3.4.67（复用了 CM10 4.1.2 的 api16 内核与 ramdisk 骨架）

## 本移植最关键的一处

4.3 起，Dalvik 在 fork 应用进程后会调用 `mountEmulatedStorage()`（源码 `dalvik/vm/native/dalvik_system_Zygote.cpp`），为每个进程单独建立挂载命名空间，并做两次绑定挂载：

1. `/mnt/shell/emulated/<userId>` → `/storage/emulated/<userId>`
2. `/storage/emulated/<userId>` → `/storage/sdcard0`（MS_BIND | MS_REC）

它硬性依赖三个环境变量：`EMULATED_STORAGE_SOURCE`、`EMULATED_STORAGE_TARGET`、`EXTERNAL_STORAGE`。缺任何一个就打出 `Storage environment undefined` 并让虚拟机直接中止，结果是所有申请外部存储的应用（媒体、日历、电话等）一 fork 就崩，画面永远停在“正在升级…启动应用”，开机完成标志始终为空。

4.1.2 的 ramdisk 只导出 `EXTERNAL_STORAGE=/mnt/sdcard`，因此直接复用必然踩坑。补齐成 4.3 的正式布局后一次通过：

```
on init
    export EXTERNAL_STORAGE /storage/sdcard0
    export EMULATED_STORAGE_SOURCE /mnt/shell/emulated
    export EMULATED_STORAGE_TARGET /storage/emulated

on fs
    mkdir /storage/sdcard0 0777 media_rw media_rw
    mkdir /storage/emulated 0777 media_rw media_rw
    mkdir /mnt/shell 0777 root root
    mkdir /mnt/shell/emulated 0777 media_rw media_rw
    mkdir /mnt/shell/emulated/0 0777 media_rw media_rw
    mkdir /storage/sdcard1 0777 media_rw media_rw
    mount vfat /dev/block/mmcblk0 /storage/sdcard1

on post-fs-data
    exec /system/bin/sdcard /data/media /storage/sdcard0 1023 1023
```

模拟器还需挂一张 SD 卡镜像（`-sdcard`），64MB FAT16 由脚本手工生成（SDK 自带 mksdcard 是 32 位程序，在 64 位环境无法执行）。

## 图形栈改法

- 用 CM10（4.1.2）的 `lib/egl` 整目录替换（`egl.cfg` + 四个 emulation 库）
- 补 `gralloc.goldfish.so`、`libOpenglSystemCommon.so`、`libGLESv1_enc.so`、`libGLESv2_enc.so`、`lib_renderControl_enc.so`
- 删除 `lib/hw/*msm7x27a*`、`copybit*`、`hwcomposer*`、`vendor-camera*`、`sensors.m4.so`
- 按安装脚本重建 294 条符号链接与 20 条权限

## 精简组件

模拟器无基带、无日历事件源，故移出 `CalendarProvider.apk`、`Phone.apk`、`TelephonyProvider.apk`、`Mms.apk`，避免首启广播重试死循环与错误弹窗。

## 运行

```
emulator64-arm -avd <avd名> \
 -sysdir <api16目录> -kernel kernel-qemu -ramdisk rd43b.img \
 -system system.img -initdata userdata.img -sdcard sdcard.img \
 -partition-size 1024 -memory 1024 -port 5558 \
 -no-window -no-audio -gpu off -qemu -cpu cortex-a8
```

## 说明

本项目只做兼容性移植与存档，用于怀旧系统在模拟器上的研究与体验；不含任何官方授权文件的分发承诺，相关固件版权归原厂与 CyanogenMod 项目所有。
