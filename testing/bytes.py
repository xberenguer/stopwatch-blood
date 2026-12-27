"""Compare the annotated and raw firmware listings and standalone viewer with the build."""
from pathlib import Path
import base64
import json
import re
import sys

def require(test, reason):
    if not test:
        raise SystemExit(reason)

def stream(rows):
    out = bytearray()
    for address, data in rows:
        pos = int(address, 16)
        require(pos == len(out), f'Nonsequential address {pos:04X} after {len(out)} bytes')
        out.extend(bytes.fromhex(data))
    return bytes(out)

image = Path(sys.argv[1]).read_bytes()
upstream = Path(sys.argv[2])
root = Path(__file__).resolve().parents[1]
docs = root/'docs'
firmware = docs/'firmware'
sections = sorted(firmware.glob('0[1-5]-*.md'))
require([p.name[:2] for p in sections] == ['01', '02', '03', '04', '05'], 'Expected five listing sections')
raw = (docs/'firmware.hex.txt').read_text().splitlines()
require(len(raw) == 714, 'Expected 714 hex rows')
require(stream((line[:8], line[10:58]) for line in raw) == image, 'Hex dump mismatch')
hexdump = (firmware/'06-hex.md').read_text()
in_page = re.findall(r'(?m)^[A-F0-9]{8}  .*$', hexdump)
require(raw[:4] + raw == in_page, 'Hex preview or full dump differs from docs')
listed = '\n'.join(section.read_text() for section in sections)
rows = re.findall(r'(?m)^([0-9A-F]{4})  ([0-9A-F]{2}(?: [0-9A-F]{2})*)  ', listed)
require(stream(rows) == image, 'Annotated instruction bytes differ from the release')
masks = (root/'source/standard/masks.bin').read_bytes()
require(len(masks) == 824 and masks == image[32:856], 'Packed font mismatch')
html = (docs/'firmware-explorer.html').read_text()
data = json.loads(html.split('id="payload">',1)[1].split('</script>',1)[0])
require(base64.b64decode(data['raw'], validate=True) == image, 'Offline viewer image mismatch')
for filename, source in data['files'].items():
    require((root/filename).read_text().splitlines() == source, f'Stale source file {filename}')
off = 0
for rec in data['records']:
    require(rec['off'] == off and rec['n'] > 0, f'Viewer gap or overlap at {off}')
    require(0 < rec['line'] <= len(data['files'][rec['src']]), 'Invalid source location')
    off += rec['n']
require(len(data['records']) == 4623 and off == len(image), 'Incomplete viewer')
code = [r for r in data['records'] if r['kind'] == 'code']
sources = {r['src'] for r in code}
require(len(code) == 3840 and sum(r['n'] for r in code) == 9893, 'Watch instruction totals changed')
require(len(sources) == 9 and all(s.startswith('source/') and s.endswith('.blood') for s in sources),
        'Expected nine Blood source files for watch instructions')
functions = {r['fn'] for r in code}
require(len(functions) == 68 and functions == set(data['functions']), 'Watch function set changed')
# The original QEMU record predates the comparative reports. Its recorded
# outputs must still agree with the pinned values used by the CPU harness.
historical = json.loads((docs/'checks.json').read_text())
expected = json.loads((root/'testing/expected.json').read_text())
for field, value in expected.items():
    require(historical.get(field) == value, f'Historical QEMU report differs for {field}')
original = (upstream/'bin/stopwatch-app.bin').read_bytes()
ranges = []
for name in ['large', 'label', 'small', 'compact', 'battery']:
    asset = (upstream/f'assets/{name}.bin').read_bytes()
    require(original.count(asset) == 1, f'Expected one embedded {name} asset')
    pos = original.index(asset)
    ranges.append((pos, pos+len(asset)))
ranges.sort()
require(all(a[1] <= b[0] for a,b in zip(ranges,ranges[1:])), 'Overlapping Rust assets')
total = sum(b-a for a,b in ranges)
require((len(original),total)==(182256,47259),'Rust reference size mismatch')
print(f'Rebuilt {len(image):,} bytes match both firmware listings, the raw dump and all {off:,} inspector bytes.')
print(f'Original Rust {len(original):,} bytes with {total:,} font bytes. Blood stores {len(masks)} font bytes.')
