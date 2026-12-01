#!/usr/bin/env bash
# 启动 CM10.2 模拟器实例
# 需要：api16 内核目录、rd43b.img、system.img、userdata.img、sdcard.img
set -e
SDK=${SDK:-../..}
AVD=${AVD:-cm10}
PORT=${PORT:-5558}
DISPLAY=:99 "$SDK/emu/t24/tools/emulator64-arm" -avd "$AVD" \
  -sysdir "$SDK/cm10/api16/armeabi-v7a" \
  -kernel "$SDK/cm10/api16/armeabi-v7a/kernel-qemu" \
  -ramdisk ../boot/rd43b.img -system ../system.img -initdata ../userdata.img \
  -sdcard ../sdcard.img -partition-size 1024 -memory 1024 -port "$PORT" \
  -no-window -no-audio -gpu off -qemu -cpu cortex-a8
