"""Controlled local paths. Windows handles prevent reparse/rename races."""

import os
import stat
from contextlib import contextmanager, ExitStack
from pathlib import Path


def ordinary(path, directory=False):
    s = path.lstat()
    if (
        stat.S_ISLNK(s.st_mode)
        or getattr(s, "st_file_attributes", 0) & 0x400
        or (not stat.S_ISDIR(s.st_mode) if directory else not stat.S_ISREG(s.st_mode))
    ):
        raise ValueError("PATH_UNSAFE")
    return s


@contextmanager
def pin(path, *, directory=False, immutable=False):
    ordinary(path, directory)
    if os.name == "nt":
        import ctypes
        from ctypes import wintypes

        api = ctypes.WinDLL("kernel32", use_last_error=True)
        api.CreateFileW.argtypes = [
            wintypes.LPCWSTR,
            wintypes.DWORD,
            wintypes.DWORD,
            ctypes.c_void_p,
            wintypes.DWORD,
            wintypes.DWORD,
            wintypes.HANDLE,
        ]
        api.CreateFileW.restype = wintypes.HANDLE
        api.CloseHandle.argtypes = [wintypes.HANDLE]
        api.GetFileInformationByHandleEx.argtypes = [
            wintypes.HANDLE,
            ctypes.c_int,
            ctypes.c_void_p,
            wintypes.DWORD,
        ]
        handle = api.CreateFileW(
            str(path),
            0x80,
            1 if immutable else 3,
            None,
            3,
            0x200000 | (0x2000000 if directory else 0),
            None,
        )
        if handle == ctypes.c_void_p(-1).value:
            raise OSError(ctypes.get_last_error(), "Local backup path is unavailable.")
        try:
            attrs = (wintypes.DWORD * 2)()
            if not api.GetFileInformationByHandleEx(
                handle, 9, attrs, ctypes.sizeof(attrs)
            ):
                raise OSError("Local path attributes unavailable.")
            if attrs[0] & 0x400:
                raise ValueError("PATH_UNSAFE")
            ordinary(path, directory)
            yield
        finally:
            api.CloseHandle(handle)
    else:
        flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
        if directory:
            flags |= getattr(os, "O_DIRECTORY", 0)
        fd = os.open(path, flags)
        try:
            yield
        finally:
            os.close(fd)


@contextmanager
def controlled_root(root, *, create_catalog=False):
    root = Path(root).absolute()
    if ".." in root.parts or str(root).startswith(("\\\\", "//")):
        raise ValueError("PATH_UNSAFE")
    with ExitStack() as stack:
        for p in reversed([root, *root.parents]):
            stack.enter_context(pin(p, directory=True))
        stack.enter_context(pin(root / "data", directory=True))
        stack.enter_context(pin(root / "data" / "rigarus.db"))
        catalog = root / "backups"
        if create_catalog:
            catalog.mkdir(exist_ok=True)
        if catalog.exists() or catalog.is_symlink():
            stack.enter_context(pin(catalog, directory=True))
        yield catalog
