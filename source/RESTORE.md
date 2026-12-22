# 源码还原说明（`source/`）

`UniXNU-muyu-all-branches.bundle` 是设备仓库 `UniXNU-muyu` 在 2026-12-22 更新的完整
快照，大小为 3,354,359 字节，`git bundle verify` 已通过。它包含 9 个分支、1 个历史 tag
和 bundle HEAD，共 11 个 refs；不包含 UniXNU 官方核心仓库、外部组件仓库、CI 产物和
`out/` 构建目录。

## 1. 还原

```bash
git clone source/UniXNU-muyu-all-branches.bundle UniXNU-muyu
cd UniXNU-muyu

git bundle list-heads ../source/UniXNU-muyu-all-branches.bundle
git branch -a
git log --oneline -3

# 当前主线（GPU GM171 / 8 GiB Data / macOS 重建）
git checkout gpu-gm171-m6e-port
```

当前 bundle HEAD 与 `gpu-gm171-m6e-port` 均为：

```text
55ac972bef56c9e6ce7fcf6e3ecc6d1408408b08
```

## 2. 分支与标签

| ref | 提交 | 内容 |
| --- | --- | --- |
| `gpu-gm171-m6e-port` | `55ac972` | 当前主线：GPU GM171 对齐、8 GiB Data 和 macOS 重建修复 |
| `muyu-8g-gm171-macos` | `a3e0ce9` | 8 GiB / GM171 macOS 构建分支 |
| `m6f-touch-frame` | `a8b396a` | 12 月 13 日 M6-F 触摸请求追踪 |
| `muyu-ipados27` | `23d1e28` | iPadOS 27 线历史快照 |
| `main` | `7c206ed` | 旧主工作树 |
| `m6e-lift-timeline` | `655a878` | 触摸延迟时间线 |
| `m6d-swap-timing` | `fe939d8` | swap 时序 |
| `m5-fv-config-check` | `2df8d43` | M5 配置检查 |
| `smp-s0-observe` | `47d7953` | 单核观察 |
| tag `line-ipados-17` | `70dbafe` | iPadOS 17 历史线 |

完整 refs 以 `git bundle list-heads` 的输出为准。

## 3. 与当前发布产物的对应关系

| 项 | 值 |
| --- | --- |
| 当前成功启动镜像 | `cycle-gm171-coherent-noautoreset.img` |
| 镜像 SHA-256 | `748bb0510c4b742db9cde54a05f3e455a09718e00e4728da0b8b6a01423b9a3f` |
| GPU 设备源码 pin | `4741be21bfe8a017335a471d489b83e3c3cb572a` |
| 当前 bundle HEAD | `55ac972bef56c9e6ce7fcf6e3ecc6d1408408b08` |
| 当前成功镜像内 Data seed | `88176027403c5c4f8a5f7bca8ddc81f38550e4908d656d756b2d739855375264` |
| 当前冻结规则 | `docs/HANDOFF-2026-12-22.md` |
| Wi-Fi 修复方案 | `docs/WIFI-PORT.md` |

GPU 基线所用的外部组件 pin 见
`build-inputs/gm171-20261219/metadata/PINS.txt`；构建报告、日志和源码归档也在
`build-inputs/gm171-20261219/`。

## 4. 还需要什么

1. 对应的 UniXNU 核心仓库与外部组件仓库。bundle 只包含 `UniXNU-muyu` 设备仓库本身。
2. 构建报告列出的 macOS/Xcode 工具链与依赖 pin。
3. 如果重跑需要写 seed 的旧 CI 流程，才需要 `UNIXNU_UNIQUE_CHIP_ID` 和
   `MUYU_DATA_SEED_PASSPHRASE`；当前冻结基线不再生成或替换 seed。
4. 完整 IPSW 不随仓库发布；所需静态输入在 `build-inputs/`。

## 5. 注意

- 不要修复、重写或强推当前设备工作区；本 bundle 只是可用于还原的快照。
- 当前上机只允许临时 `fastboot boot` Release 中的成功镜像，不刷分区，不重建 Data。
- 不要把旧分支中的镜像、`data-reset=1` 安装镜像或 `seed-reset` 镜像当作当前基线。
- `fw/`、`artifacts/`、`out/` 和外部组件仓库通常不在 Git 历史中，因此需要结合
  `build-inputs/` 与外部 pin 复现。
