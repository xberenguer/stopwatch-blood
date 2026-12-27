"""Deterministic timestamps and an independent digit-geometry model."""
import random

LIMIT = 359_999_990_000
MAX = 2**64 - 1
SEED = 46612


def datasets():
    # One startup sample per process. Bits 0 and 1 denote the two raw keys.
    yield "Button bounce and timestamp", [
        (0, 0), (1000, 1), (3000, 0), (5000, 1), (16999, 1), (17000, 1),
        (9000000, 1), (9001000, 0), (9013000, 0), (9020000, 1), (9032000, 1)]
    yield "Boot held and simultaneous edges", [
        (0, 3), (5000000, 3), (5010000, 0), (5022000, 0), (5023000, 3), (5035000, 3)]
    for first in (1, 2):
        yield f"Button {first} first", [(0, 0), (1000, first), (2000, 3), (14000, 3)]
    yield "Two laps, pause, resume and reset", [
        (0, 0), (1000000, 1), (1012000, 1), (1100000, 0), (1112000, 0),
        (2000000, 2), (2012000, 2), (2100000, 0), (2112000, 0),
        (3000000, 1), (3012000, 1), (3100000, 0), (3112000, 0),
        (9000000, 1), (9012000, 1), (9100000, 0), (9112000, 0),
        (10000000, 2), (10012000, 2), (10100000, 0), (10112000, 0),
        (11000000, 1), (11012000, 1), (11100000, 0), (11112000, 0),
        (12000000, 2), (12012000, 2), (14000000, 2)]
    for key in (1, 2):
        yield f"Blackout, battery, sleep and wake by button {key}", [
            (0, 0), (1000, 2), (13000, 2), (600999, 2), (601000, 2), (1200999, 2),
            (1201000, 2), (1300000, 0), (1312000, 0), (1500000, key), (1512000, key)]
    yield "Hour rollover and cap", [
        (0, 0), (1000, 1), (13000, 1), (20000, 0), (32000, 0), (3_600_000_999, 0),
        (3_600_001_000, 0), (LIMIT+999, 0), (LIMIT+1000, 0), (MAX, 0)]
    yield "Saturating battery deadline", [
        (0, 0), (MAX-900000, 2), (MAX-888000, 2), (MAX-300000, 2), (MAX-1, 2), (MAX, 2)]
    rng = random.Random(SEED)
    t = 0
    samples = [(0, 0)]
    for _ in range(4096):
        t += rng.choice((1, 3000, 11999, 12000, 20000, 600000, 1200000, 9999999))
        samples.append((t, rng.randrange(4)))
    yield "Deterministic mixed samples", samples


def mask(a,b):
    # Independent positions from the original large and compact glyph advances.
    def digits(us):
        cs=us//10000
        sec=cs//100
        return (f"{sec//3600:02d}" if sec>=3600 else "")+f"{sec//60%60:02d}{sec%60:02d}{cs%100:02d}"
    old,new=digits(a),digits(b)
    if len(old)!=len(new): return sum(1<<i for i in range(4,25))
    start,width=([74,119,188,233,302,347],45) if len(new)==6 else ([76,109,159,192,242,275,325,358],32)
    result=0
    for x,u,v in zip(start,old,new):
        if u!=v:
            for row in range(x,x+width): result |= 1<<(row//16)
    return result

def selector_cases():
    times=[0,9999,10000,65535,65536,99999,100000,999999,1000000,9999999,10000000,
           59999999,60000000,3599999999,3600000000,3600020000,35999999999,36000000000,
           359999989999,359999990000,359999990000,0]
    rng=random.Random(0x5518)
    for _ in range(2000):
        start=rng.choice([rng.randrange(3600000000),rng.randrange(359999990000)])
        times.extend([start,min(start+rng.choice([0,1,9999,10000,20000,50000,1000000,60000000]),359999990000)])
    return list(zip([0]+times,times))
