$ErrorActionPreference = 'Stop'
# Static source/lock checks only; this script never starts a WebView or opens DBs.
@'
import pathlib, tomllib
root = pathlib.Path('.')
product = tomllib.loads((root / 'src/Rigarus.Tauri/src-tauri/Cargo.lock').read_text())
probe = tomllib.loads((root / 'tests/Rigarus.NativeCapability/Cargo.lock').read_text())
def registry(lock):
    return {(p['name'], p['version']): (p['source'], p['checksum']) for p in lock['package'] if 'source' in p}
assert registry(product) == registry(probe), 'Registry packages differ from frozen product lock'
config = __import__('json').loads((root / 'tests/Rigarus.NativeCapability/tauri.conf.json').read_text())
assert config['app']['windows'] == [] and config['bundle']['active'] is False
source = (root / 'tests/Rigarus.NativeCapability/src/main.rs').read_text()
assert 'mod sidecar' not in source and 'invoke_handler' not in source
assert '"migration_allowed":false' in source.replace(' ', '')
assert '"preparation_allowed":false' in source.replace(' ', '')
assert (root / 'tests/Rigarus.NativeCapability/web/index.html').read_text().count('<script') == 0
print('PASS: frozen registry parity, no default window/bundle, no business IPC, closed gates, inert local HTML')
'@ | python -
if ($LASTEXITCODE -ne 0) { throw 'C2-A static contracts failed.' }
