"""Reject off-bundle library references, broken links and incompatible binaries."""
import pathlib
import subprocess
import sys
import re

app = pathlib.Path(sys.argv[1]).resolve()
count = 0
targets = set()
for p in app.rglob("*"):
    if p.is_symlink():
        assert p.resolve(strict=True).is_relative_to(app), p
        assert not p.readlink().is_absolute(), p
    if not p.is_file() or p.is_symlink():
        continue
    with p.open("rb") as f:
        if f.read(4) not in [bytes.fromhex(m) for m in ("cffaedfe", "cafebabe", "cafebabf")]:
            continue
    count += 1
    subprocess.run(["lipo", "-verify_arch", "arm64", p], check=True)
    subprocess.run(["codesign", "--verify", "--strict", p], check=True)
    libs = subprocess.check_output(["otool", "-arch", "arm64", "-L", p], text=True)
    for line in libs.splitlines()[1:]:
        dep = line.strip().split(" (compatibility")[0]
        if dep.startswith(("/usr/lib/", "/System/Library/")):
            continue
        assert dep.startswith(("@rpath/", "@loader_path/", "@executable_path/")), (p, dep)
    info = subprocess.check_output(["otool", "-arch", "arm64", "-l", p], text=True)
    for path in re.findall(r"cmd LC_RPATH\s+cmdsize \d+\s+path (.+?) \(offset", info):
        assert path.startswith(("@loader_path", "@executable_path", "/usr/lib/", "/System/Library/")), (p,path)
    for version in re.findall(r"\bminos ([0-9.]+)", info):
        targets.add(version)
        assert tuple(map(int,version.split(".")[:2])) <= (14,0), (p,version)
assert count > 10
print("Mach-O files verified:", count, "deployment targets:", sorted(targets))
