#!/usr/bin/env bash
# 重建符号链接与权限，然后生成 ext4 系统镜像
# 用法：sudo ./20_rebuild_fs.sh [系统树] [updater-script] [输出镜像] [大小]
set -e
TREE=${1:-/tmp/sys43}
SCRIPT=${2:?需要 updater-script 路径}
OUT=${3:-system.img}
SIZE=${4:-768M}
HERE=$(cd "$(dirname "$0")" && pwd)
sudo python3 "$HERE/mkfs_tree.py" "$TREE" "$SCRIPT"
sudo mke2fs -t ext4 -b 4096 -O ^64bit,^metadata_csum,^has_journal \
  -d "$TREE" -F "$OUT" "$SIZE"
echo "镜像已生成：$OUT"
