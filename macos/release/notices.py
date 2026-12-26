"""Write build and runtime notices from the isolated release environment."""
import importlib.metadata as md
from pathlib import Path
import sys

out = Path(sys.argv[1])
with out.open("w") as f:
    def notice(name, path):
        print("\n" + "=" * 70, name, "=" * 70, sep="\n", file=f)
        print(path.read_text(errors="replace"), file=f)

    notice("CPython " + sys.version.split()[0], Path(sys.base_prefix) / "lib/python3.12/LICENSE.txt")
    notice("HIDAPI 0.15.0", Path(sys.argv[2]) / "LICENSE-orig.txt")
    for requirement in Path("macos/release/requirements.txt").read_text().splitlines():
        name, version = requirement.split("==")
        package = md.distribution(name)
        if package.version != version:
            raise RuntimeError(f"Expected {requirement}, found {package.version}")
        files = [p for p in package.files if ".dist-info/" in str(p) and
                 p.name.lower().startswith(("license", "copying", "notice"))]
        if not files:
            raise RuntimeError("Missing license for " + name)
        for file in files:
            notice(requirement, Path(package.locate_file(file)))
