"""Read only the supplied Steam package cache and emit unique app IDs."""
import argparse
from pathlib import Path
import struct
import sys


def parse_binary_kv(buf, pos, string_table=None):
    """Old-style binary KeyValues: returns (dict, newpos)."""
    out = {}
    while True:
        t = buf[pos]; pos += 1
        if t == 0x08 or t == 0x0B:  # end
            return out, pos
        # key
        if string_table is not None and t != 0x08:
            idx = struct.unpack_from('<I', buf, pos)[0]; pos += 4; key = string_table[idx]
        else:
            end = buf.index(b'\x00', pos); key = buf[pos:end].decode('utf-8', 'replace'); pos = end + 1
        if t == 0x00:
            val, pos = parse_binary_kv(buf, pos, string_table)
        elif t == 0x01:
            end = buf.index(b'\x00', pos); val = buf[pos:end].decode('utf-8', 'replace'); pos = end + 1
        elif t == 0x02:
            val = struct.unpack_from('<i', buf, pos)[0]; pos += 4
        elif t == 0x03:
            val = struct.unpack_from('<f', buf, pos)[0]; pos += 4
        elif t == 0x04 or t == 0x06:
            val = struct.unpack_from('<I', buf, pos)[0]; pos += 4
        elif t == 0x05:
            end = buf.index(b'\x00\x00', pos)
            while (end - pos) % 2: end = buf.index(b'\x00\x00', end + 1)
            val = buf[pos:end].decode('utf-16le', 'replace'); pos = end + 2
        elif t == 0x07 or t == 0x0A:
            val = struct.unpack_from('<Q', buf, pos)[0]; pos += 8
        else:
            raise ValueError(f'unknown kv type {t:#x} at {pos}')
        out[key] = val

def parse_packageinfo(path):
    buf = Path(path).read_bytes()
    magic = struct.unpack_from('<I', buf, 0)[0]
    pos = 8  # magic + universe
    ver = magic & 0xFF
    pkgs = {}
    while pos < len(buf):
        pid = struct.unpack_from('<I', buf, pos)[0]; pos += 4
        if pid == 0xFFFFFFFF:
            return ver, pkgs
        pos += 20  # sha1
        pos += 4   # change number
        if ver >= 0x28:
            pos += 8  # pics token
        kv, pos = parse_binary_kv(buf, pos)
        pkgs[pid] = kv
    raise ValueError("Incomplete package cache")


def app_ids(packages):
    ids = set()
    for pid, document in packages.items():
        body = document.get(str(pid), document)
        apps = body.get("appids", {}) if isinstance(body, dict) else {}
        if isinstance(apps, dict):
            ids.update(int(item) for item in apps.values()
                       if str(item).isascii() and str(item).isdigit() and 0 < int(item) < 2**32)
    return sorted(ids)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package_cache", type=Path)
    parser.add_argument("--list", action="store_true", help="Print app IDs instead of a count")
    args = parser.parse_args()
    try:
        version, packages = parse_packageinfo(args.package_cache)
        ids = app_ids(packages)
    except (ValueError, IndexError, OSError, RecursionError, struct.error):
        sys.exit("Could not read this package cache or format.")
    if args.list:
        for app in ids:
            print(app)
    else:
        print(f"{len(ids)} distinct app IDs in the package cache")
