"""Compile the shared Linux host once, then compare paired release builds."""
import hashlib
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess as sp
import tempfile
import time

HERE = Path(__file__).resolve().parent


def verify(reference):
    paths = []
    for line in (HERE / "reference.sha256").read_text().splitlines():
        digest, name = line.split("  ")
        p = reference / name
        if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest() != digest:
            raise SystemExit(f"Missing or changed reference file: {name}")
        paths.append(name)
    return paths


def tool(key, default):
    command = os.environ.get(key, default)
    found = shutil.which(command)
    if found is None:
        raise SystemExit(f"Cannot find {command}. Set {key} to the executable.")
    return Path(found).absolute()


def version(*cmd):
    return sp.check_output(cmd, text=True, stderr=sp.STDOUT).splitlines()[0]


def run(cmd, cwd=None):
    start = time.perf_counter()
    p = sp.Popen(cmd, cwd=cwd)
    _, status, r = os.wait4(p.pid, 0)
    p.returncode = os.waitstatus_to_exitcode(status)
    if p.returncode:
        raise sp.CalledProcessError(p.returncode, cmd)
    return dict(wall_s=time.perf_counter() - start, cpu_s=r.ru_utime + r.ru_stime,
                maxrss_KiB=r.ru_maxrss)


def total(steps):
    return {k: (max if k == "maxrss_KiB" else sum)(s[k] for s in steps) for k in steps[0]}


def package(d):
    pkg = d / "pkg"
    shutil.copytree(HERE / "blood", pkg)
    (pkg / "native").mkdir()
    shutil.copy("libwatchhost.a", pkg / "native")
    return pkg


def unit_tests(blood, rustc):
    run([rustc, "--edition=2024", "--test", "--crate-name", "stopwatch",
         "original/src/lib.rs", "-o", "rust-tests"])
    subprocesses = [
        ("rust", ["./rust-tests", "--test-threads=1"], None),
        ("blood", [blood, "test", "--release", "--db", Path.cwd() / "test-db"],
         package(Path.cwd())),
    ]
    for lang, cmd, cwd in subprocesses:
        p = sp.run(cmd, cwd=cwd, stdout=sp.PIPE, stderr=sp.STDOUT)
        (Path("results") / f"{lang}-tests.txt").write_bytes(p.stdout)
        if p.returncode:
            raise SystemExit(p.stdout.decode(errors="replace"))
    print("Rust and Blood unit tests passed", flush=True)


def release(d, lang, opt, dest, blood, rustc):
    if lang == "blood":
        return [run([blood, "build", "--release", "--opt", opt, "--lto", "full",
                     "--symbols", "--db", d / "db", "-o", dest], package(d))]
    options = [rustc, "--edition=2024", "-C", "opt-level=" + opt, "-C", "debuginfo=2",
               "-C", "overflow-checks=yes", "-C", "codegen-units=1", "-C", "panic=abort",
               "-C", "embed-bitcode=yes"]
    lib = d / "libstopwatch.rlib"
    return [
        run(options + ["--crate-type", "rlib", "--crate-name", "stopwatch",
                       "original/src/lib.rs", "-o", lib]),
        run(options + ["-C", "lto=fat", "-C", "link-arg=-fuse-ld=lld",
                       "-C", "link-arg=-Wl,-z,pack-relative-relocs", "rust/main.rs",
                       "--extern", f"stopwatch={lib}", "-L", f"native={Path.cwd()}",
                       "-l", "static=watchhost", "-l", "SDL3", "-l", "m", "-o", dest]),
    ]


def main(rounds, check):
    blood = tool("BLOOD", "blood")
    rustc = tool("RUSTC", "rustc")
    os.environ.update(BLOOD_JOBS="1", BLOOD_OBJ_CACHE="0")
    meta = dict(blood=version(blood, "-V"), rust=version(rustc, "-V"),
                gcc=version("gcc", "--version"), lld=version("ld.lld", "--version"),
                strip=version("strip", "--version"),
                sdl=version("pkg-config", "--modversion", "sdl3"),
                rounds=rounds, runs=[])
    # Both link this archive. Only Blood needs the separate mask object.
    cflags = shlex.split(sp.check_output(["pkg-config", "--cflags", "sdl3"], text=True))
    steps = [run(["gcc", "-c", "-O2", "-fPIC", "-Wall", "-Wextra", "-Werror",
                  *cflags, f"host/{name}.c", "-o", f"{name}.o"]) for name in ("desktop", "fonts")]
    steps.append(run(["ar", "rcs", "libwatchhost.a", "desktop.o", "fonts.o"]))
    meta["shared_host"] = total(steps)
    unit_tests(blood, rustc)
    profiles = [("fast", "3"), ("small", "z")]
    for i in range(rounds):
        for profile, opt in profiles[::-1 if i % 2 else 1]:
            for lang in (["rust", "blood"] if (i + (profile == "small")) % 2
                         else ["blood", "rust"]):
                check()
                name = f"{lang}-{profile}"
                with tempfile.TemporaryDirectory(dir=Path.cwd()) as tmp:
                    d = Path(tmp)
                    dest = d / (name + ".unstripped")
                    steps = release(d, lang, opt, dest, blood, rustc)
                    record = dict(name=name, round=i+1, **total(steps), steps=steps)
                    record["strip"] = run(["strip", "--strip-all", "-o", d / name, dest])
                    print(name, round(record["wall_s"], 3), "s", record["maxrss_KiB"],
                          "KiB", (d / name).stat().st_size, "B stripped", flush=True)
                    if i + 1 == rounds:
                        for p in (dest, d / name):
                            shutil.copy2(p, Path("bin") / p.name)
                    meta["runs"].append(record)
    Path("results/build.json").write_text(json.dumps(meta, indent=2) + "\n")
