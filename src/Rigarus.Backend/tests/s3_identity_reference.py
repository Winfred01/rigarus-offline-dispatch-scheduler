"""Frozen identity snippets only; Mock-only reference, never a product adapter.

Extracted from tested Git source. No SQL, SQLite imports or native entry point.
Do not update this fixture when proposing a runtime fix: preserve the failing
comparison as the before-contract. Tests supply every effectful dependency.
"""

SOURCE_COMMIT = "91937de2fd325bfdcb7a644baa35334802655044"

# src/Rigarus.Backend/rigarus_backend/offline_lab_migration.py:161-191
PINS_SOURCE_SHA256 = "0b4a8d436d11b5c1ca129133ab6fd0c84e27839ef721442f8892240777b9f358"
PINS_SHA256 = "83a2a5008235442cc95c9c3238540345df6039bc8c667904a966244204a4bc76"
PINS = '@contextmanager\ndef pins(path):\n    """S3-private real-read/no-delete identity pins; no S2 environment spoofing."""\n    require(os.name == "nt", "S3_WINDOWS_REQUIRED")\n    k = api()\n    held = []\n    with ExitStack() as stack:\n        for part in reversed([path, *path.parents]):\n            directory = part != path or part.is_dir()\n            before = ordinary(part, directory)\n            h = k.CreateFileW(\n                str(part),\n                0x80000000,\n                3,\n                None,\n                3,\n                0x200000 | (0x2000000 if directory else 0),\n                None,\n            )\n            require(h and h != ctypes.c_void_p(-1).value, "S3_PIN_UNAVAILABLE")\n            stack.callback(k.CloseHandle, h)\n            identity = Image.file_id(SimpleNamespace(k=k, handle=h))\n            require(\n                physical(part, directory=directory) == [before.st_dev, before.st_ino],\n                "S3_PIN_CHANGED",\n            )\n            held.append((h, identity))\n        yield lambda: all(\n            Image.file_id(SimpleNamespace(k=k, handle=h)) == identity\n            for h, identity in held\n        )\n'

# Aggregate predicate at src/Rigarus.Backend/rigarus_backend/offline_lab_migration.py:336
AGGREGATE = "container_held() and source_held() and physical(db) == db_id"

# src/Rigarus.Backend/rigarus_backend/db_recovery_io.py:107-132
FILE_ID_SOURCE_SHA256 = (
    "878446e72dd3786d88290fd8dd839857701b882d97637f672db33575cee97562"
)
FILE_ID_SHA256 = "5693d9ae4ec1ea9935597889a68bcdd5cafe771b24605dc156ef68aff3f18cd8"
FILE_ID = '    def file_id(self):\n        class Info(ctypes.Structure):\n            _fields_ = [\n                ("attrs", w.DWORD),\n                ("created", w.FILETIME),\n                ("accessed", w.FILETIME),\n                ("written", w.FILETIME),\n                ("volume", w.DWORD),\n                ("size_high", w.DWORD),\n                ("size_low", w.DWORD),\n                ("links", w.DWORD),\n                ("index_high", w.DWORD),\n                ("index_low", w.DWORD),\n            ]\n\n        info = Info()\n        require(\n            bool(self.k.GetFileInformationByHandle(self.handle, ctypes.byref(info))),\n            "FILE_ID_UNAVAILABLE",\n        )\n        require(not info.attrs & 0x400 and info.links == 1, "PATH_UNSAFE")\n        return dict(\n            volume=info.volume,\n            file_id=(info.index_high << 32) | info.index_low,\n            size=(info.size_high << 32) | info.size_low,\n        )\n'

# src/Rigarus.Backend/rigarus_backend/offline_lab.py:182-185
PHYSICAL_SOURCE_SHA256 = (
    "968de91ac77a180e34acff79bad047024f43a6fd42b44ff387beecd4ad9731b6"
)
PHYSICAL_SHA256 = "ed5c15856b71049e2cfc12722443803409bc7768fbf0451092b67db47899f936"
PHYSICAL = 'def physical(path, *, directory=False):\n    value = ordinary(path, directory)\n    require(directory or value.st_nlink == 1, "S2_FILE_LINKS")\n    return [value.st_dev, value.st_ino]\n'

# src/Rigarus.Backend/rigarus_backend/backup_paths.py:9-17
ORDINARY_SOURCE_SHA256 = (
    "92bb309bc95217cd66da12a2a63d709c60d00e1c8773b8eece9b814ec94113f7"
)
ORDINARY_SHA256 = "ac109550d49639c887308fb7e69b8a0647b1561e6428b2eb8f86a9750e538ed0"
ORDINARY = 'def ordinary(path, directory=False):\n    s = path.lstat()\n    if (\n        stat.S_ISLNK(s.st_mode)\n        or getattr(s, "st_file_attributes", 0) & 0x400\n        or (not stat.S_ISDIR(s.st_mode) if directory else not stat.S_ISREG(s.st_mode))\n    ):\n        raise ValueError("PATH_UNSAFE")\n    return s\n'
