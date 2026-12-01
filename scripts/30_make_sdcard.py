#!/usr/bin/env python3
"""生成一张 64MB 的 FAT16 虚拟 SD 卡镜像（SDK 自带 mksdcard 是 32 位程序，64 位机器跑不了）"""
import struct, sys

def build(path, size_mb=64):
    bps, spc, res, nfats, rootent, fatsz = 512, 4, 4, 2, 512, 128
    totsect = size_mb * 2048
    img = bytearray(totsect * bps)
    bs = bytearray(512)
    bs[0:3] = b'\xeb\x3c\x90'
    bs[3:11] = b'MSWIN4.1'
    struct.pack_into('<HBHBHHBHHHII', bs, 11,
                     bps, spc, res, nfats, rootent, 0, 0xF8, fatsz, 63, 255, 0, totsect)
    bs[36] = 0x80
    bs[38] = 0x29
    struct.pack_into('<I', bs, 39, 0x12345678)
    bs[43:54] = b'SDCARD     '
    bs[54:62] = b'FAT16   '
    bs[510:512] = b'\x55\xaa'
    img[0:512] = bs
    for i in range(nfats):
        off = (res + i * fatsz) * bps
        img[off:off + 4] = struct.pack('<HH', 0xFFF8, 0xFFFF)
    open(path, 'wb').write(img)
    print('已生成', path, len(img), '字节')

if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else 'sdcard.img')
