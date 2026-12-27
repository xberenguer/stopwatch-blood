"""Pin the two executable images and reconstruct the comparison ELF."""
import csv
import json
from pathlib import Path

import validate as v
from verify import read_inputs, roundtrip, audit_image

assert __debug__
tests = Path(__file__).resolve().parent
fixtures = tests / 'fixtures'
report = json.loads((tests / 'expected.json').read_text())
with (tests / 'sizes.csv').open() as stream:
    sizes = list(csv.DictReader(stream))
assert len(sizes) == 38
assert [r['revision'] for r in sizes[2:]] == [f'range-{i}' for i in range(1, 37)]
maps = {
    'watch.bin.map': '4ba095cba2b54e2103df88a89118722d6a12d096ba7784a843c064f7cb017499',
    'image/load.map': '6be2d416eb50ae2a6fd59b971912516a03c660c3b566b22bd5030b1595c94a6a',
    'packed/tests/fixtures/fallback.bin.map': 'f16b25f370376ad70f9a5f274f7901abe410ca52be3907f1c18fa49571976a1d',
}
for path, expected in maps.items():
    assert v.sha(Path(path).read_bytes()) == expected, path
assert all(int(a['bytes']) > int(b['bytes']) for a, b in zip(sizes, sizes[1:]))
c = read_inputs(Path('watch.bin').resolve(), Path('image'))
assert report['payload_sha256'] == v.sha(c.orig)
assert report['behavior']['cpu']['elf_sha256'] == v.sha(Path('watch.bin.elf').read_bytes())
assert report['image']['sha256'] == sizes[-1]['sha256'] == v.sha(c.image)
assert len(c.image) == int(sizes[-1]['bytes'])
assert report['image'] == audit_image(c)
assert report['stream'] == roundtrip(c)
fallback = (fixtures / 'fallback.bin').read_bytes()
assert len(fallback) == int(sizes[0]['bytes']) == 8192
assert v.sha(fallback) == sizes[0]['sha256']
entry, data, code = v.image_parts(fallback)
assert data[:824] == c.ram[:824]
Path('fallback.bin.elf').write_bytes(v.canonical_elf(entry, data, code))
Path('fallback.bin.map').write_bytes((fixtures / 'fallback.bin.map').read_bytes())
