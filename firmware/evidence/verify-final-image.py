import hashlib
import hmac
import json
from pathlib import Path
import runpy
import struct
import subprocess
import tomllib

from pyfatfs.PyFatFS import PyFatFS


ROOT = Path('D:/muyu/.worktrees/smp-s0-observe')
RUN = Path(__file__).resolve().parent
BASE = Path('D:/muyu/artifacts/smp-s0-base-m6e-48787710953')
BOOT = RUN / 'candidate/m6f-touch-frame-24A446.img'
SOURCE = '5068a49899d901b00728ced688a55a67b8c9f49b'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(value, message):
    if not value:
        raise ValueError(message)


boot = BOOT.read_bytes()
baseline = (BASE / 'smp-s0-base-m6e-48787710953.img').read_bytes()
require(sha(baseline) == '1e3fcbd02b5fad5fa88208a2b18817e3b0319edd9553cbe8755591d8970836c9', 'Baseline hash')
require(boot[:8] == b'ANDROID!', 'Android image magic')
ksize, kaddr, rsize, raddr, ssize, saddr, tags, page, version = struct.unpack_from('<9I', boot, 8)
require((kaddr, raddr, ssize, saddr, tags, page, version) == (0x8000, 0x1000000, 0, 0, 0x1e00000, 4096, 0), 'Boot geometry')
offset = page + (ksize + page - 1) // page * page
payload = boot[offset:]
require(len(payload) == rsize and payload == (RUN / 'candidate/payload.img').read_bytes(), 'Ramdisk readback')
require(boot[:16] == baseline[:16] and boot[20:576] == baseline[20:576] and boot[596:offset] == baseline[596:offset], 'Boot prefix')
identity = hashlib.sha1()
for data in (boot[page:page + ksize], payload, b''):
    identity.update(data)
    identity.update(struct.pack('<I', len(data)))
require(boot[576:596] == identity.digest(), 'Android v0 image ID')
uefi_hash = sha(boot[page:page + ksize])
require(uefi_hash == '1e8b2df8ead7ddf28b410e36728b04070bc372aa46e9a01f7036f8869dfa79ef', 'UEFI identity')

names = {'kernel.macho', 'kernel.macho.adt', 'kernel.macho.trustcache', 'kernel.macho.vroot',
         'kernel.macho.crypto-hmac.json', 'scratch-data.img'}
with PyFatFS(str(BOOT), offset=offset, read_only=True) as fs:
    require(set(fs.listdir('/')) == {'EFI'}, 'FAT root inventory')
    require(set(fs.listdir('/EFI')) == {'UniXNU'}, 'EFI inventory')
    require(set(fs.listdir('/EFI/UniXNU')) == {'Payloads', 'unixnu.toml'}, 'UniXNU inventory')
    require(set(fs.listdir('/EFI/UniXNU/Payloads')) == names, 'Payload inventory')
    files = {name: fs.readbytes('/EFI/UniXNU/Payloads/' + name) for name in names}
    menu_bytes = fs.readbytes('/EFI/UniXNU/unixnu.toml')

with PyFatFS(str(BASE / 'payload.img'), read_only=True) as fs:
    old_menu_bytes = fs.readbytes('/EFI/UniXNU/unixnu.toml')
    for name in names - {'kernel.macho', 'kernel.macho.crypto-hmac.json'}:
        require(files[name] == fs.readbytes('/EFI/UniXNU/Payloads/' + name), 'Sidecar changed ' + name)
menu = tomllib.loads(menu_bytes.decode())
old_menu = tomllib.loads(old_menu_bytes.decode())
default = next(row for row in old_menu['entry'] if row['id'] == old_menu['boot']['default'])
default['args'] += ' muyu-s0-diag=1'
require(menu == old_menu, 'Menu change scope')
require(len(default['args'].encode()) == 906, 'Boot argument length')

kernel = files['kernel.macho']
seal = json.loads(files['kernel.macho.crypto-hmac.json'])
start = int(seal['code_file_offset'], 16)
end = start + seal['code_bytes']
integrity = int(seal['hmac_file_offset'], 16)
mac = hmac.digest(b'\0', kernel[start:end], 'sha256')
require(kernel[integrity:integrity + 32] == mac and seal['hmac_sha256'] == mac.hex(), 'POST HMAC')
require(seal['kernel_sha256'] == sha(kernel), 'Sealed kernel hash')
linked = (RUN / 'verified-ci-inputs/kernel/kernel.macho').read_bytes()
comparison = json.loads((RUN / 'candidate/comparison.json').read_bytes())
firmware_offset = int(comparison['firmware_file_offset'], 16)
firmware_size = 245760
require(sha(kernel[firmware_offset:firmware_offset + firmware_size]) == '24aea6aef2970b641ec716522cebdc81500594cb53574b6c3587b2f061913084', 'Tianma firmware')
expected_kernel = bytearray(linked)
expected_kernel[firmware_offset:firmware_offset + firmware_size] = kernel[firmware_offset:firmware_offset + firmware_size]
expected_kernel[integrity:integrity + 32] = kernel[integrity:integrity + 32]
require(bytes(expected_kernel) == kernel, 'Kernel changes outside firmware and POST field')
for marker in (b'MuyuTouch27Latency\0', b'END M6-F\n', b'relation=unconfirmed', b'event_consumed=not_observed'):
    require(marker in kernel, 'M6-F marker ' + repr(marker))
require(b'Lift to next validate' not in kernel, 'Legacy metric present')
verifier = runpy.run_path(str(ROOT / 'scripts/verify-muyu-logo-kernel.py'))
probe = verifier['verify_s0_cpu_probe'](kernel)
require(probe == comparison['muyu_s0_cpu_probe'], 'Packaged CPU probe')

build = json.loads((RUN / 'verified-ci-inputs/kernel/gop-build-report.json').read_bytes())
for name in ('Buttons27.cpp', 'LegacyDisplayProbe27.cpp', 'Touch27Latency.h', 'Touch27Report.h'):
    original = subprocess.check_output(['git', '-C', str(ROOT), 'show', SOURCE + ':package/' + name])
    require(sha(original) == build['source_sha256']['kits/muyu/' + name], 'Source provenance ' + name)
for name in ('build-arm-driver.py', 'build-muyu-gop-legacy-27.py', 'muyu_gop_touch_trace.py'):
    original = subprocess.check_output(['git', '-C', str(ROOT), 'show', SOURCE + ':scripts/' + name])
    require(sha(original) == build['source_sha256']['scripts/' + name], 'Build script provenance ' + name)
require(comparison['boot_sha256'] == sha(boot) and comparison['kernel_sha256'] == sha(kernel), 'Packaging report hashes')
report = dict(status='PASS', source='independent PyFatFS readback of final Android v0 image',
              run_id=49068986562, device_source=SOURCE, boot_bytes=len(boot), boot_sha256=sha(boot),
              linked_kernel_sha256=sha(linked), sealed_kernel_sha256=sha(kernel), payload_sha256=sha(payload),
              uefi_sha256=uefi_hash, android_v0_id_verified=True, post_hmac_recomputed=True,
              firmware_sha256=sha(kernel[firmware_offset:firmware_offset + firmware_size]),
              unchanged_sidecars={name: sha(files[name]) for name in sorted(names - {'kernel.macho', 'kernel.macho.crypto-hmac.json'})},
              default_boot_argument_bytes=906, fat_layout=comparison['fat_layout'],
              touch_request_trace=comparison['touch_request_trace'], source_hashes_verified=True, device_tested=False)
(RUN / 'independent-verification.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report, indent=2))
