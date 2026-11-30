"""Windows11 NTFS closed-image protection and atomic single-file activation."""

import ctypes
import hashlib
import os
import uuid
from ctypes import wintypes as w
from .backup_paths import ordinary
from .db_recovery_scope import canonical, require, RecoveryError, directories


def api():
    require(os.name == "nt", "NTFS_WINDOWS_REQUIRED")
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.CreateFileW.argtypes = [
        w.LPCWSTR,
        w.DWORD,
        w.DWORD,
        ctypes.c_void_p,
        w.DWORD,
        w.DWORD,
        w.HANDLE,
    ]
    k.CreateFileW.restype = w.HANDLE
    k.CloseHandle.argtypes = [w.HANDLE]
    k.SetFileInformationByHandle.argtypes = [
        w.HANDLE,
        ctypes.c_int,
        ctypes.c_void_p,
        w.DWORD,
    ]
    k.GetFileInformationByHandle.argtypes = [w.HANDLE, ctypes.c_void_p]
    k.SetFilePointerEx.argtypes = [
        w.HANDLE,
        ctypes.c_longlong,
        ctypes.c_void_p,
        w.DWORD,
    ]
    k.ReadFile.argtypes = [
        w.HANDLE,
        ctypes.c_void_p,
        w.DWORD,
        ctypes.POINTER(w.DWORD),
        ctypes.c_void_p,
    ]
    k.FlushFileBuffers.argtypes = [w.HANDLE]
    k.MoveFileExW.argtypes = [w.LPCWSTR, w.LPCWSTR, w.DWORD]
    return k


def flush(stream):
    stream.flush()
    os.fsync(stream.fileno())


def new_json(path, value):
    with directories(path.parent):
        _new_json(path, value)


def _new_json(path, value):
    """Only a new owned journal/marker. No overwrite of prior recovery evidence."""
    raw = canonical(value)
    require(len(raw) <= 65536, "RECOVERY_RECORD_LIMIT")
    partial = path.with_name("." + path.name + "-" + uuid.uuid4().hex + ".partial")
    with partial.open("xb") as f:
        f.write(raw)
        flush(f)
    # WRITE_THROUGH, no replacement. Retain an uncertain partial on failure.
    require(
        bool(api().MoveFileExW(str(partial), str(path), 8)),
        "JOURNAL_PUBLICATION_FAILED",
    )


def retire_pointer(current, completed):
    require(
        bool(api().MoveFileExW(str(current), str(completed), 8)),
        "POINTER_RETIREMENT_FAILED",
    )


class Image:
    """No SQLite connection may coexist with this data-exclusive handle."""

    def __init__(self, path):
        self.path = path
        self.handle = None

    def __enter__(self):
        ordinary(self.path)
        self.k = api()
        self.handle = self.k.CreateFileW(
            str(self.path), 0xC0010000, 4, None, 3, 0x200000, None
        )
        if self.handle == ctypes.c_void_p(-1).value:
            self.handle = None
            raise RecoveryError("DATABASE_HANDLE_IN_USE")
        try:
            self.identity = self.file_id()
        except BaseException:
            self.k.CloseHandle(self.handle)
            self.handle = None
            raise
        return self

    def file_id(self):
        class Info(ctypes.Structure):
            _fields_ = [
                ("attrs", w.DWORD),
                ("created", w.FILETIME),
                ("accessed", w.FILETIME),
                ("written", w.FILETIME),
                ("volume", w.DWORD),
                ("size_high", w.DWORD),
                ("size_low", w.DWORD),
                ("links", w.DWORD),
                ("index_high", w.DWORD),
                ("index_low", w.DWORD),
            ]

        info = Info()
        require(
            bool(self.k.GetFileInformationByHandle(self.handle, ctypes.byref(info))),
            "FILE_ID_UNAVAILABLE",
        )
        require(not info.attrs & 0x400 and info.links == 1, "PATH_UNSAFE")
        return dict(
            volume=info.volume,
            file_id=(info.index_high << 32) | info.index_low,
            size=(info.size_high << 32) | info.size_low,
        )

    def chunks(self, check):
        require(
            bool(self.k.SetFilePointerEx(self.handle, 0, None, 0)), "FILE_SEEK_FAILED"
        )
        buf = ctypes.create_string_buffer(65536)
        count = w.DWORD()
        while True:
            check()
            require(
                bool(
                    self.k.ReadFile(
                        self.handle, buf, len(buf), ctypes.byref(count), None
                    )
                ),
                "FILE_READ_FAILED",
            )
            if not count.value:
                break
            yield buf.raw[: count.value]

    def checksum(self, check):
        h = hashlib.sha256()
        size = 0
        for b in self.chunks(check):
            h.update(b)
            size += len(b)
        require(size == self.identity["size"] and size <= 268435456, "DATABASE_LIMIT")
        return h.hexdigest()

    def copy(self, path, check):
        h = hashlib.sha256()
        with path.open("xb") as f:
            for b in self.chunks(check):
                f.write(b)
                h.update(b)
            flush(f)
        return h.hexdigest()

    def activate(self, target):
        require(
            target.parent.drive.lower() == self.path.parent.drive.lower(),
            "CROSS_VOLUME_REFUSED",
        )

        class Rename(ctypes.Structure):
            _fields_ = [
                ("flags", w.DWORD),
                ("root", w.HANDLE),
                ("size", w.DWORD),
                ("name", w.WCHAR * (len(str(target)) + 1)),
            ]

        value = Rename()
        value.flags = 3
        value.root = None
        value.size = len(str(target).encode("utf-16le"))
        value.name = str(target)
        require(bool(self.k.FlushFileBuffers(self.handle)), "DATA_FLUSH_FAILED")
        require(
            bool(
                self.k.SetFileInformationByHandle(
                    self.handle, 22, ctypes.byref(value), ctypes.sizeof(value)
                )
            ),
            "ATOMIC_ACTIVATION_FAILED",
        )
        require(bool(self.k.FlushFileBuffers(self.handle)), "ACTIVATION_FLUSH_FAILED")
        self.path = target

    def __exit__(self, *_):
        if self.handle is not None:
            self.k.CloseHandle(self.handle)
            self.handle = None


def ntfs(root):
    k = api()
    k.GetVolumePathNameW.argtypes = [w.LPCWSTR, w.LPWSTR, w.DWORD]
    k.GetVolumeInformationW.argtypes = [
        w.LPCWSTR,
        w.LPWSTR,
        w.DWORD,
        ctypes.POINTER(w.DWORD),
        ctypes.POINTER(w.DWORD),
        ctypes.POINTER(w.DWORD),
        w.LPWSTR,
        w.DWORD,
    ]
    volume = ctypes.create_unicode_buffer(1024)
    name = ctypes.create_unicode_buffer(32)
    serial = w.DWORD()
    maximum = w.DWORD()
    flags = w.DWORD()
    require(
        bool(k.GetVolumePathNameW(str(root), volume, len(volume))), "VOLUME_UNAVAILABLE"
    )
    require(
        bool(
            k.GetVolumeInformationW(
                volume.value,
                None,
                0,
                ctypes.byref(serial),
                ctypes.byref(maximum),
                ctypes.byref(flags),
                name,
                len(name),
            )
        ),
        "VOLUME_UNAVAILABLE",
    )
    require(name.value == "NTFS", "NTFS_WINDOWS_REQUIRED")
    return serial.value
