#!/usr/bin/env bash
# 解包官方 e610 的 CM10.2 安装包，把 system 树铺到工作目录
# 用法：sudo ./00_unpack.sh <包路径> [工作目录]
set -e
SRC=${1:?需要安装包路径}
WORK=${2:-/tmp/sys43}
sudo rm -rf /tmp/ci43 "$WORK"
sudo mkdir -p /tmp/ci43
sudo unzip -o -q "$SRC" -d /tmp/ci43
sudo cp -a /tmp/ci43/system "$WORK"
# 记录安装脚本里声明的符号链接与权限
sudo cp /tmp/ci43/META-INF/com/google/android/updater-script "$WORK/../updater-script"
echo "system 树已铺到 $WORK"
