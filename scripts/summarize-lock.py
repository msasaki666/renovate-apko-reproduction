import json
import pathlib
import sys

config = pathlib.Path(sys.argv[1])
lock = config.with_name(config.stem + ".lock.json")
data = json.loads(lock.read_text())
print("config.name", data.get("config", {}).get("name"))
by_name = {}
for package in data["contents"]["packages"]:
    by_name.setdefault(package["name"], {}).setdefault(package["version"], set()).add(
        package["architecture"]
    )
interesting = (
    "bash",
    "curl",
    "git",
    "busybox",
    "wolfi-baselayout",
    "ca-certificates-bundle",
    "alpine-baselayout",
    "alpine-keys",
)
for name in interesting:
    versions = by_name.get(name)
    if versions:
        rendered = {version: sorted(archs) for version, archs in versions.items()}
        print(name, rendered)
