#!/usr/bin/env bash
# 换掉 e610 的高通图形栈，改用 QEMU 金鱼（goldfish）软件渲染栈
# 用法：sudo ./10_fix_graphics.sh [系统树] [CM10基准树]
set -e
TREE=${1:-/tmp/sys43}
BASE=${2:?需要给出 CM10(4.1.2) 的 system 树，例如 cm10/build2/system}
HW="$TREE/lib/hw"

# 1. 删掉高通专用硬件模块
sudo rm -f "$HW"/*msm7x27a* "$HW"/copybit* "$HW"/vendor-camera* "$HW"/sensors.m4.so "$HW"/hwcomposer*

# 2. egl 整目录换成金鱼 emulation 栈
sudo rm -rf "$TREE/lib/egl"
sudo cp -a "$BASE/lib/egl" "$TREE/lib/egl"

# 3. 补金鱼显存与传输库
for f in gralloc.goldfish.so libOpenglSystemCommon.so libGLESv1_enc.so libGLESv2_enc.so lib_renderControl_enc.so; do
  [ -e "$BASE/lib/$f" ] && sudo cp -a "$BASE/lib/$f" "$TREE/lib/$f"
done

echo "图形栈已换为金鱼软件渲染；剩余硬件模块："
ls "$HW"
