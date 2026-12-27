"""Audit the two direct-boot images against the CPU reports and original files."""
import json
import hashlib
from pathlib import Path
import struct
import sys

build = Path(sys.argv[1])
reference = Path(sys.argv[2])
def check(value, msg):
    if not value:
        raise SystemExit(msg)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def inspect(name, file):
    report = json.loads((build/f'{name}-cpu.json').read_text())
    data = (build/f'{file}.bin').read_bytes()
    check(data[:2]==bytes([233,2]), f'{name} header')
    check(int(report['entry'], 16)==struct.unpack_from('<I',data,4)[0], f'{name} entry')
    pos = 24
    segments = {}
    for label,addr in [('dram',0x3fc98000),('iram',0x40380000)]:
        start,n = struct.unpack_from('<II',data,pos)
        pos += 8
        block = data[pos:pos+n]
        check(start==addr and n==report[label+'_bytes'] and len(block)==n, f'{name} {label}')
        key=label+'_sha256'
        check(key in report, f'{name} report missing {key}')
        check(report[key]==digest(block), f'{name} {label} differs from the linked ELF')
        pos += n
        segments[label] = n
    check(digest(data[32:856])==report['packed_sha256'],f'{name} face')
    check(digest(data[:-32])==data[-32:].hex(),f'{name} trailer')
    return report, dict(sha256=digest(data),image=len(data),framing=len(data)-sum(segments.values()),
                        packed_font=824,**segments)

original = (reference/'bin/stopwatch-app.bin').read_bytes()
a, blood = inspect('blood','release')
b, rust = inspect('rust','rust')
for key in ['states','controls_sha256','selectors','selectors_sha256','mask_bytes',
            'expanded_sha256','packed_sha256','frames','windows','frames_sha256',
            'host_replay_rectangles']:
    check(a[key]==b[key], 'Different outputs for '+key)
print(json.dumps(dict(original_rust=dict(image=len(original),sha256=digest(original),embedded_fonts=47259),
                      blood=blood,matched_rust=rust,
                      matched_saving_bytes=blood['image']-rust['image'],
                      matched_reduction_percent=round(100*(1-rust['image']/blood['image']),2),
                      scope='CPU outputs and image bytes only. No physical timing or power results.'),indent=2))
