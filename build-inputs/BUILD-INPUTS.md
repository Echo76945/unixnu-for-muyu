# 构建输入（`build-inputs/`）

重编内核 / 重组镜像必需、且无法从公开渠道稳定复现的输入。哈希为 SHA-256。

## 0. 2026-12-22 当前基线

- 当前唯一冻结基线是 Release `snapshot-2026-12-22` 中的
  `cycle-gm171-coherent-noautoreset.img`，SHA-256
  `748bb0510c4b742db9cde54a05f3e455a09718e00e4728da0b8b6a01423b9a3f`。
- 成功镜像内嵌的 `Payloads/scratch-data.img` 为 1,478,848 字节、逻辑容量 8 GiB，
  SHA-256 `88176027403c5c4f8a5f7bca8ddc81f38550e4908d656d756b2d739855375264`。
- `data-8g/muyu-data-8g.generated.dbr` 是 12 月 21 日生成的独立候选，SHA-256
  `0e3705bc08c4bb2e7816c4686ac405cacfbacbf264f677b769cf75a7fc0c464e`；
  它不是当前设备 seed，不能用来替换成功镜像内的 seed。
- `gm171-20261219/` 保存 GPU 基线的内核报告、AIR addon、owner trust、日志、元数据和源码归档。
  Release 只包含不武装 watchdog 的 `cycle-gm171-coherent-noautoreset.img`。
- 不要再使用 `data-reset=1`、seed-reset 镜像或本文件后面 12 月 13 日流程中的旧 seed
  去改写当前设备 Data。旧流程仅作为历史构建资料保留。

## 1. 文件清单

| 文件 | 大小 | SHA-256 | 用途 |
| --- | --- | --- | --- |
| `kernelcache.decompressed` | 80,035,840 | `38e6d9fa5f789b8228f4617ef4c6d2a3fd8ab564abdc9b62920f1db53fc1780a` | 从 24A446 IPSW 解出的内核缓存；`unixnu build kernel --kernelcache` 的输入 |
| `kernelcache.release.ipad17` | 24,014,290 | `802b495b3c5c587ec7c547c559652a31ebbff05532653441b5df70ee945110e7` | 压缩态原件，留档 |
| `DeviceTree.j820ap.im4p` | 65,439 | — | 24A446 设备树（j820ap），payload/ADT 校验参照 |
| `24A446-original-trust.bundle` | 88,308 | `dc655bcb2ddfaea214f9ec83659b3fc8d8b658bafac2b5a004fb4179a25c89bf` | 原厂 trust cache 输入 |
| `muyu-data-200g.generated.dbr` | 1,499,264 | `4e73030d2d47263f80d0aabc0af2bf619b60096afc87b13e30409359fa3aba2f` | 旧 M2 Data seed 候选，**不是**当前 M3/M6 用的那个 |
| `gen71100_sqe.fw` | 66,036 | — | Adreno 735 SQE 固件（GPU 阶段用） |
| `gen71100_gmu.bin` | 80,680 | — | Adreno 735 GMU 固件 |
| `scripts/seal-source-crypto-kernel.py` | 7,519 | — | 组包时重算 POST HMAC（来自 UniXNU 核心仓库） |

## 2. Data seed 的关键区别

- 当前设备镜像里的 Data seed 是
  `7c5ba7883e75a8165d88d673ecaf351df1ad55a6a772689ad3d0de2045128a6a`
  （`EFI/UniXNU/Payloads/scratch-data.img`），由 CI run `46151641920` 生成，
  packed 哈希 `99dca1bf…`，解包需要 `MUYU_DATA_SEED_PASSPHRASE`。
- `muyu-data-200g.generated.dbr`（`4e73030d…`）是 11 月 M2 阶段的旧候选，只能用于历史复现，
  **不要**拿它替换当前 seed 后上机。
- 日常组包（`prepare-muyu-s0-observe.py`）用的是**基线镜像内已有的 seed**，不需要重新生成。

## 3. 未包含

| 未包含项 | 原因 | 怎么补 |
| --- | --- | --- |
| `UNIXNU_UNIQUE_CHIP_ID` | 平台密钥，不公开 | 向机主索取；CI secret 同名 |
| `MUYU_DATA_SEED_PASSPHRASE` | 解密口令 | 向机主索取 |
| 完整 IPSW（11,654,176,243 B） | 太大；内核构建只需 kernelcache | 从 Apple 下载 iPad17,x 27.0.1 24A446 |
| CI 加密 artifact | 已提供解包后的内核与报告（`firmware/evidence/`） | 需要时用口令解 `artifact-*.zip` |
| 设备锁屏密码 | 机主私有 | 向机主索取 |

## 4. 组包流程

```bash
# 1) 校验 CI 内核（含 touch/request trace、S0 CPU probe）
python scripts/verify-muyu-logo-kernel.py <已验证的CI目录> \
  --copy-report --touch-request-trace --s0-cpu-probe

# 2) 以 M6E 基线为底，组出可上机镜像
python scripts/prepare-muyu-s0-observe.py \
  <基线目录，含 smp-s0-base-m6e-48787710953.img> \
  <已验证的CI目录> \
  <新输出目录> \
  --seal-script scripts/seal-source-crypto-kernel.py \
  --touch-request-trace
```

`prepare-muyu-s0-observe.py` 会强制核对基线镜像 `1e3fcbd0…`、payload `df58dd12…`、
内核、UEFI `1e8b2df8…`、Data seed `7c5ba788…`，并拒绝覆盖已存在的输出目录。
脚本在设备仓库 `scripts/` 下（见 `source/RESTORE.md`）。

## 5. 安全提示

chip id 与口令都按密钥对待，不要上传到公开仓库或发给无关的人。
