"""Serialized export and bounded snapshot freshness."""
import fcntl
import os
import stat
import time
from pathlib import Path

from tools.live_export import export_once, read_previous


def guarded_export(run_dir, state_dir):
    directory = Path(state_dir)

    if not directory.is_absolute():
        raise ValueError("Absolute state directory required")

    if directory.resolve() != directory:
        raise ValueError("Unsafe state directory")

    info = directory.stat()

    if not stat.S_ISDIR(info.st_mode):
        raise ValueError("Invalid state directory")

    if info.st_uid != os.geteuid() or info.st_mode & 0o022:
        raise ValueError("Unsafe directory permissions")

    fd = os.open(
        directory / ".export.lock",
        os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW | os.O_NONBLOCK,
        0o600,
    )

    try:
        info = os.fstat(fd)

        if (
            not stat.S_ISREG(info.st_mode)
            or info.st_uid != os.geteuid()
            or stat.S_IMODE(info.st_mode) != 0o600
            or info.st_nlink != 1
        ):
            raise ValueError("Unsafe export lock")

        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return export_once(run_dir, directory)

    finally:
        os.close(fd)


def read_fresh_snapshot(path, now=None):
    try:
        path = Path(path)
        info = path.lstat()

        if not stat.S_ISREG(info.st_mode):
            return None

        if info.st_uid != 0 or info.st_mode & 0o022:
            return None

        data = read_previous(path)

        if not isinstance(data, dict):
            return None

        if data.get("schema_version") != 1:
            return None

        if data.get("training_authority") is not False:
            return None

        generated = data["generated_unix"]

        if type(generated) is not int:
            return None

        age = (time.time() if now is None else now) - generated

        if not 0 <= age <= 30:
            return None

        if not isinstance(data.get("observation"), dict):
            return None

        if not isinstance(data.get("rates"), dict):
            return None

        return data

    except (OSError, ValueError, KeyError, TypeError):
        return None
