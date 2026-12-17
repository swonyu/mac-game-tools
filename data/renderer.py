"""Edit one renderer field in a stopped bottle after an explicit request."""
import os
from pathlib import Path
import re
import stat
import sys
from tempfile import NamedTemporaryFile


def update(text, backend):
    if backend not in {"d3dmetal", "dxmt", "dxvk", "wined3d"}:
        raise ValueError("Unknown renderer")
    field = f'"CX_GRAPHICS_BACKEND" = "{backend}"'
    pattern = re.compile(r'^\s*"CX_GRAPHICS_BACKEND"\s*=\s*"[^"]*"\s*$')
    lines = text.splitlines()
    positions = [i for i, line in enumerate(lines) if pattern.fullmatch(line)]
    headings = [i for i, line in enumerate(lines) if line.strip() == "[EnvironmentVariables]"]
    if len(positions) > 1 or len(headings) > 1:
        raise ValueError("Ambiguous renderer configuration")
    if any('CX_GRAPHICS_BACKEND' in s and not pattern.fullmatch(s) for s in lines):
        raise ValueError("Check the renderer line manually")
    if positions:
        sections = [i for i, line in enumerate(lines[:positions[0]]) if line.lstrip().startswith("[")]
        if not sections or headings != [sections[-1]]:
            raise ValueError("The renderer field belongs to an unexpected section")
        previous = lines[positions[0]]
        lines[positions[0]] = previous[:len(previous) - len(previous.lstrip())] + field
    elif any(line.strip().startswith("[EnvironmentVariables") and line.strip() != "[EnvironmentVariables]" for line in lines):
        raise ValueError("Check the environment section manually")
    elif headings:
        lines.insert(headings[0] + 1, field)
    else:
        lines.extend(["", "[EnvironmentVariables]", field])
    sep = "\r\n" if "\r\n" in text else "\n"
    return sep.join(lines) + sep


def apply(conf, backend):
    if conf.is_symlink() or conf.parent.is_symlink() or not conf.is_file():
        raise ValueError("Expected a regular bottle configuration")
    old = conf.read_bytes()
    new = update(old.decode("utf-8"), backend).encode("utf-8")
    if old == new:
        print("Renderer already selected.")
        return
    backup = conf.with_name("cxbottle.conf.before-renderer")
    fd = os.open(backup, os.O_WRONLY | os.O_EXCL | os.O_CREAT, 0o600)
    with os.fdopen(fd, "wb") as stream:
        stream.write(old)
        stream.flush()
        os.fsync(stream.fileno())
    with NamedTemporaryFile(dir=conf.parent, delete=False) as stream:
        temp = Path(stream.name)
        try:
            stream.write(new)
            stream.flush()
            os.fsync(stream.fileno())
            if conf.is_symlink() or conf.read_bytes() != old:
                raise ValueError("The configuration changed. The backup was retained.")
            temp.chmod(stat.S_IMODE(conf.stat().st_mode) & 0o600)
            temp.replace(conf)
        finally:
            temp.unlink(missing_ok=True)
    print("Renderer updated. The original is in cxbottle.conf.before-renderer.")


if __name__ == "__main__":
    try:
        apply(Path(sys.argv[1]), sys.argv[2])
    except FileExistsError:
        sys.exit("A prior backup exists. Keep a separate copy before moving it aside.")
    except OSError:
        sys.exit("Check the bottle, its permissions and any existing backup.")
    except ValueError as error:
        sys.exit(str(error))
