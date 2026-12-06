"""Compare regular files in two directory trees by relative path and content."""

import argparse
import json
import os
from pathlib import Path
import stat


def inventory(root: Path) -> dict[str, Path]:
    if not root.is_dir():
        raise ValueError(f"Not a directory: {root}")

    def walk_error(error: OSError) -> None:
        raise error

    files = {}
    for directory, folders, names in os.walk(root, onerror=walk_error):
        base = Path(directory)
        folders[:] = [
            name for name in folders if stat.S_ISDIR((base / name).lstat().st_mode)
            and not getattr((base / name).lstat(), "st_file_attributes", 0)
            & stat.FILE_ATTRIBUTE_REPARSE_POINT
        ]
        for name in names:
            path = base / name
            info = path.lstat()
            if stat.S_ISREG(info.st_mode) and not (
                getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
            ):
                files[path.relative_to(root).as_posix()] = path
    return files


def same_content(left: Path, right: Path) -> bool:
    if left.stat().st_size != right.stat().st_size:
        return False
    with left.open("rb") as first, right.open("rb") as second:
        while chunk := first.read(1024 * 1024):
            if chunk != second.read(len(chunk)):
                return False
        return not second.read(1)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("left", type=Path)
    parser.add_argument("right", type=Path)
    args = parser.parse_args()

    try:
        left, right = inventory(args.left), inventory(args.right)
        changes = []
        for path in sorted(left.keys() | right.keys()):
            if path not in right:
                changes.append(("left-only", path))
            elif path not in left:
                changes.append(("right-only", path))
            elif not same_content(left[path], right[path]):
                changes.append(("changed", path))
    except (OSError, ValueError) as error:
        parser.error(str(error))

    for status, path in changes:
        print(json.dumps({"status": status, "path": path}))
    return int(bool(changes))


if __name__ == "__main__":
    raise SystemExit(main())
