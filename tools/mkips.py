#!/usr/bin/env python3
"""mkips.py ORIGINAL NEW OUT.ips  -- plain IPS (handles the file growing from 24 KB to 64 KB)."""
import sys
a = open(sys.argv[1], 'rb').read(); b = open(sys.argv[2], 'rb').read()
out = bytearray(b'PATCH')
i = 0
while i < len(b):
    if i < len(a) and a[i] == b[i]:
        i += 1; continue
    j = i
    while j < len(b) and j - i < 0xFFFF and not (j < len(a) and a[j] == b[j] and j + 1 < len(a) and a[j + 1] == b[j + 1]):
        j += 1
    if i == 0x454F46:  # 'EOF' offset can't be written; start one byte earlier
        i -= 1
    out += bytes([i >> 16, (i >> 8) & 0xFF, i & 0xFF, (j - i) >> 8, (j - i) & 0xFF]) + b[i:j]
    i = j
out += b'EOF'
open(sys.argv[3], 'wb').write(out)
print('ips', len(out), 'bytes')
