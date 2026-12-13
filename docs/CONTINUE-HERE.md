# 继续工作检查点

2026-12-06 更新：M4 已有 UEFI 实机证据，M5 已确认 XNU 入口和启用 MMU 前的探针。最新实机记录、镜像哈希和后续检查点见 [.worktrees/muyu-ipados27/docs/HANDOFF-2026-12-06.md](.worktrees/muyu-ipados27/docs/HANDOFF-2026-12-06.md)。以下为 11 月 29 日归档。

日期：2026-11-29

状态：M1、M2、M3 已 PASS，M4 BLOCKED。M3 Run `46157886626` 已整体
`completed / success`，workflow 提交为 `a97f5ea`；`Build kernel`、`Build userdata`
和 `Build payload` 均实际执行并成功。当前没有设备输入、已验证 UEFI FD、匹配的
stock `vendor_boot` 或完整恢复链，不能进入 M4 真机验证。没有执行刷机、擦除、恢复、
格式化或任何设备写入。

## 当前结论

- Apple IPSW、24A446 kernelcache、DeviceTree、trust bundle、固定源码和构建配置已准备。
- 24A446 的 Muyu 首装 Data seed 候选已在设备仓重新生成并核验；它不是设备历史
  Data 容器。
- M2 最初从源仓的短期加密 Actions artifact 读取 Data seed，并从 Apple IPSW
  当场提取 trust cache；源仓 Actions 被禁用后，Data seed 已迁移到设备仓重建。
- 源仓 `Echo76945/UniXNU` 的 Actions 已禁用，重跑会长期停在 queued；设备仓 Actions
  正常。Data seed workflow 已迁入设备仓，正式 M1-M3 均不再依赖源仓调度。
- 公开 Global stock 已作为可复现候选落盘，但地区/版本不匹配历史设备 pin，不能当作
  设备的原厂恢复包。
- Adreno GPU 的 SQE 和 GMU 已接受；ZAP、primary DTB 和 GPU DTB 仍缺精确匹配副本。
- 仍缺私有 UEFI、设备历史 Data 容器、userdata 备份、vendor_boot 基线和设备匹配原厂镜像。
- 当前只能继续准备和验证文件，不能进入设备写入阶段。

## 已接受并验证

- IPSW：11,654,176,243 字节，SHA-256
  `fa93b653cc03c80ee5009302545479cb3b0f7bbaaa43f43a25e70cc328575b7a`
- `kernelcache.decompressed`：80,035,840 字节，SHA-256
  `38e6d9fa5f789b8228f4617ef4c6d2a3fd8ab564abdc9b62920f1db53fc1780a`
- DeviceTree、trust bundle 和 NT36532E 触摸固件均已按大小/SHA-256 校验。
- `UniXNU`：`e7bddb9a7eecdcf81f36da9fa38bd9d4d3f155c2`
- `UniXNU-muyu`：`5e99d2b16421b469a9961ec872d74ab4466f97b8`
- `UniXNU-sm7675-common`：`7f857a825a3c1f0882a50eaa824249c714d9679d`
- `UniXNU` 的 20 个 submodule 和 9 个公开 feed 已检出；`UniXNU` 仅有用户原有的
  `? drivers/DarwinBoot` 状态且不得回退，`UniXNU-muyu` 与 `UniXNU-sm7675-common` clean。
- 用户原有 `UniXNU-muyu-main` 快照保持不动。
- `fw/gpu-firmware/gen71100_sqe.fw`：66,036 字节，SHA-256
  `b6df660d109504dbea5a266910b037a33d893a11c6de52f524a5fd112008c401`
- `fw/gpu-firmware/gen71100_gmu.bin`：80,680 字节，SHA-256
  `435c7bac9a328b8a100df930b84b65b4d579e42be44785d0e60e3729291bb864`
- `patches/muyu-board-darwinboot-path.patch` 已在固定设备提交上通过
  `git apply --check`，但尚未应用。
- `manifests/inputs.json` 中的 10 个 candidate 文件均已按登记大小和 SHA-256 复核。
- Muyu Data seed 首装候选：设备仓 Run `46151641920`，200 GiB logical，
  1,499,264 bytes packed，SHA-256
  `99dca1bf0c0a96251156f9b11532bf1263845e7903ebf168416c03133c66b66b`。
- Data seed 的加密 artifact、provenance、logs 与 API 快照已归档到
  `artifacts/data-seed-run-46151641920/`；`SHA256SUMS.txt` 覆盖 33 个文件，
  其自身 SHA-256 为
  `f17a04c62c5ccafd7181b7c9a0fdde813a3b3ff2b4bee2af1569fad84f1ce6c5`。
  该 GitHub 加密 artifact 于 `2026-11-29T14:20:00Z` 到期，即上海时间
  2026-11-29 22:20；若届时还需重跑 M3，必须先重建 Data seed artifact。
- 该 seed 的 Data UUID 为 `58B481F8-4243-4430-BF60-DDD1638D4C6E`，有 6 个 extent、
  9 个 APFS 超块；新容器 UUID 为 `2C9A77BB-445F-4262-A616-EA9D38F00E43`。
- M1-M3 source：`Echo76945/UniXNU@5fb27f3eece0512210eecfea18c551600db8e5b3`。
- M1-M3 device：`Echo76945/UniXNU-muyu@54f13e4ad6f8febf6d503ac3f6f21ecd773a80fb`。
- Data seed 迁移提交：`Echo76945/UniXNU-muyu@f6bd400`，新增
  `.github/workflows/muyu-data-seed.yml`；源仓旧 run 仅保留为历史证据。
- M3 当前调度入口：`Echo76945/UniXNU-muyu@a97f5ea` 的
  `.github/workflows/muyu-macos.yml`，workflow ID `433385017`。
- M2 工作流加固：Data seed run 绑定源提交 `cef5de7b8e1135bbbde3d0070f08a0c425f6d640`，只解包 `muyu-data-200g.generated.dbr`，并清理临时 trust cache 输入。
- Run `46010062902` 已确认失败：脚本把组装后的设备包固定查成 `kits/sheng`，实际 `board.toml` 指定的是 `kits/muyu`，因此找不到 `BootLog.c`。
- 修复提交 `6fe1b67` 优先解析 `kits/<board.kit>`，并把 `kits/sheng` 保留为兼容回退。
- Run `46017623308` 因 `BootUiTraceProbe.c` 缺少 VM 用户读取声明失败；设备提交 `c7a0d58` 已补齐声明。
- Run `46020120507` 已通过编译，但 arm64e 链接缺少三个 source-storage 符号和两个 source-corecrypto 符号。`UniXNU@8eff746` 补齐三个 source-storage 弱定义；`UniXNU-muyu@c5ac31c` 将 `CONFIG_XNU_CRYPTO_BOOTSTRAP` 改为 `source`。
- source-storage 单测 `7/7 PASS`、`py_compile` PASS、`git diff --check` PASS；静态复核无阻断项。
- Run `46025287263` 已构建出原生 arm64e `mach.development.bcm2837`，但 prelink
  缺少 `build/xnu/fileset-reference/mach.release.bcm2837.unstripped.noctf`；
  设备修复 `79f8b39` 已在链接前生成 RELEASE/LTO fileset reference。
- M1 PASS：Run `46138496641`，source `5fb27f3`，device `54f13e4`，
  workflow `d5f07a9`。`Build kernel` 与 `Verify the prelinked kernel` 均 success；
  `kernel.macho` 为 95,780,864 bytes 的 arm64e fileset prelink，包含
  `com.apple.kernel`，split-info v2 有效。证据见 `M1-EVIDENCE.md` 和
  `artifacts/m1-run-46138496641/`。
- M2 PASS：Run `46145728284`，source `5fb27f3`，device `54f13e4`，
  workflow `22bce0f`。`Build kernel`、`Verify the prelinked kernel`、
  `Configure payload toolchain` 与 `Build payload` 均 success；`Build userdata` skipped。
  kernel 为 95,780,864 bytes，SHA-256 `0495108f...`；payload 为 94 MiB FAT 镜像。
  证据见 `M2-EVIDENCE.md` 和 `artifacts/m2-run-46145728284/`。
- M3 PASS：Run `46157886626`，source `5fb27f3`，device `54f13e4`，workflow
  `a97f5ea`。整次 run 为 `completed / success`，Data seed packed SHA-256 校验为
  `OK`；kernel、userdata 和 payload 构建均 success。Kernel SHA-256 为
  `e15c338a...`；userdata 镜像为 15,631,122,432 bytes，分区为 241,617,055,744 bytes；
  payload 为 94 MiB。证据见 `M3-EVIDENCE.md` 和
  `artifacts/m3-run-46157886626/`。
- M3 证据目录的 `SHA256SUMS.txt` 覆盖 30 个文件，其自身 SHA-256 为
  `fa37282f423084c6e34cd9f7c2b078e5af72a0d76ca3bc340f35c802acb5dadf`。最终状态快照
  SHA-256 为 `a34a4b02cbb2cc6387de7e848765dff868fc9df29e189902ac1cd5c6266d230c`；
  进行中历史快照仍保留，SHA-256 为
  `05e940f6f3912e95eb20826e3dbe0de43ebbba3fd690d2fa767565b487b704fe`。
- M3 前一 Run `46154225910` 的全部 kernel、userdata 和 payload 构建步骤也已 success，
  仅 `Summary` 的 `xcodebuild -version | head -n 1` broken pipe 失败。修复提交
  `a97f5ea` 移除该管道，最终 Run `46157886626` 通过。
- M2 首次失败 Run `46143355578` 的真实首错为 Intel runner 上硬编码的
  `/opt/homebrew/opt/llvm/bin/llvm-nm` 不存在；workflow 提交 `22bce0f` 动态解析
  Homebrew LLVM/LLD 路径并核验工具，随后同一构建路径通过。
- Run `46138286000` 的输入门禁失败已由 workflow `d5f07a9` 修复：
  `test-runtime-inputs.py` 不再在 DarwinBoot submodule 尚未初始化时提前运行。
- 设备仓已配置 `UNIXNU_UNIQUE_CHIP_ID` 和 `MUYU_DATA_SEED_PASSPHRASE`
  （只核验名称，未读取值）；Data seed 与 M3 已同仓，读取 artifact 只使用当前
  workflow 的 `GITHUB_TOKEN`，不再使用 `SOURCE_ACTIONS_TOKEN`。

## 仅限候选

公开 `ChkDumps/xiaomi_muyu_dump` @
`281a017dc7164d9215f228d9a9ed1d8cdcc3a71d` 是 Global
`OS3.0.4.0.WOYMIXM`、Android 16、`BP2A.250605.031.A3`、型号 `24091RPADG`。

| 候选 | 大小 | SHA-256 |
| --- | ---: | --- |
| `boot.img` | 100,663,296 | `b5a8f3759682b7c4e46896d02515b006a1d96f7eb55399502cd6dc0867635eb9` |
| `vendor_boot.img` | 100,663,296 | `f6ce090e98c5b9605e6206542de2cc1b266e57c0150711134a69ec38160eebf2` |
| `init_boot.img` | 8,388,608 | `a4295849ee303cfbb38be19989d360be32d4d790140fc7d72150ec3e3b89f5e1` |
| `recovery.img` | 104,857,600 | `50c0ab675263f8b8cea67c4a3d2e0cd2ea8698022bd55debbab2dab1ee82de8e` |
| `dtbo.img` | 20,971,520 | `3d71743e4569b4c4df2f8226b699d204205428c63448cce2ad98857dda921764` |

`boot.img`、`vendor_boot.img`、`recovery.img` 的历史期望前缀分别是 `bf68c1be`、
`69f1e38c`、`c40dcb96`，均不匹配。之前误把 `boot.img.aa` 当作完整 boot 的
约 49 MB 结果已废弃；现在使用 `aa`+`ab`+`ac`，完整文件大小为 100,663,296 字节。

修正后的 `scripts/extract-vendor-boot-dtbs.py` 已从候选 vendor_boot 提取四份 DTB，
报告中的 `dtb_offset` 已包含 header 和按页对齐的 vendor ramdisk。四份 DTB 均不匹配
required primary/GPU DTB：

- `9e51300445dda522c4424a290441fe3966949a4f78426e10ffaefd96a1baa2fa`
- `f6801d13bd27507acd27646690d5eb6a3d90f3d5a78fe27d5a135cf2acad0d38`
- `f02f2e43961aacda53c9dc5cc4e8af4b9c58474c5afc936cb3add06c19560f88`
- `863801a57a1b562515bf9738d98046a1bb14a653453ac19cb244ba04d14b048c`

候选 ZAP 的 SHA-256 为
`35dfd0b5c89b66f327c06a8b4a41e80244ddaee32e61ba53841a56c7aac08549`，
不匹配 required `463ba9b7d2e3f03ac0e6fa6358bf9c886c689b43af14face6a734bf289439fb4`。

## 源码漂移

- `UniXNU/components.toml` 声明 DarwinBoot `3c757340...`，实际公共 checkout 为
  `5243c68...`；设备文档引用的 `1598841` 不在公共历史中。
- 公共 DarwinBoot 可解析 MH_FILESET，但没有 `kernel.macho.0`/`kernel.macho.1`
  拼装实现。
- `native_cpu_owner` 当前没有消费点，`scripts/patch-prelinked-personality.py` 不存在。
- `split_kernel` 只有注释，没有当前实现。

以上细节和证据边界记录在 `SOURCE-AUDIT.md`。配置可以解析，不代表这些历史行为已实现或
在设备上验证。

## 仍明确缺失

- `Mu-Silicium/Resources/Configs/muyu.toml`
- `Mu-Silicium/Resources/Scripts/mkbootimg.py`
- `Mu-Silicium/BootShim/BootShim.S`
- `Mu-Silicium/Platforms/Xiaomi/muyuPkg/muyu.dsc`
- `Mu-Silicium/Build/muyuPkg/DEBUG_CLANGPDB/FV/SILICIUM_UEFI.fd`
- `fw/vendor_boot_lite.img`、`fw/vendor_boot_btn2.img`
- 设备历史原始 `fw/data-seed/muyu-data-200g.dbr`；当前首装候选来自设备仓 Run
  `46151641920`，证据归档在 `artifacts/data-seed-run-46151641920/`
- `fw/userdata-backup/userdata-root.sparse`
- `fw/userdata-root-preboot.sparse`
- 与设备地区和版本匹配的 `fw/stock/{boot,vendor_boot,init_boot,recovery}.img`
- 精确匹配的 `fw/stock/dtb_3.dtb`、`fw/dtb_04.dtb`
- 精确匹配的 `fw/gpu-firmware/gen71100_zap.mbn`
- `tools/muyu-flash-mode.sh`
- 用户提供的 `platform-tools/adb.exe`、`platform-tools/fastboot.exe` 和
  `tools/xiaomi/` 实际工具

## 下一步

1. M4 当前保持 BLOCKED；M3 构建成功不等于设备可以进入 UEFI。
2. 设备连上后，只用 ADB 读取型号、地区、当前系统版本和 bootloader 解锁状态，
   不写设备。
3. 按读取结果取得同一地区/版本的完整原厂包，优先补齐 boot、vendor_boot、init_boot、
   recovery、ZAP 和两份 DTB；候选 Global 包不能替代设备匹配包。
4. 从匹配的 Mu-Silicium 输入生成 UEFI FD，并验证它不是复用旧产物或别机型产物。
5. 验证 stock `vendor_boot` 基线、vendor_boot lite/btn2、Data seed、userdata 备份和
   完整恢复链。任何设备写入都必须等用户明确确认，且恢复链先可用。

## 校验方式

```powershell
powershell -ExecutionPolicy Bypass -File scripts\write-checksums.ps1
powershell -ExecutionPolicy Bypass -File scripts\verify-preparation.ps1 -Scope Build -Full
powershell -ExecutionPolicy Bypass -File scripts\verify-preparation.ps1 -Scope Payload `
  -Report manifests\preparation-status-payload.json
```

Payload 文件检查仍会因 UEFI、历史 Data 容器和 vendor_boot 基线等项目缺失而失败；这是
如实反映设备写入输入未齐，不应通过空文件或别地区文件绕过。

2026-11-29 本次校验结果：

- `write-checksums.ps1`：39 个现有文件已写入 `manifests/SHA256SUMS.txt`，包含
  `manifests/inputs.json` 自身。
- Build full：8 present / 16 missing / 0 mismatch / 0 required missing；候选
  11 present / 0 mismatch。
- Payload：8 present / 16 missing / 0 mismatch / 1 required missing；唯一 required
  missing 是 `fw/data-seed/muyu-data-200g.dbr`，报告在
  `manifests/preparation-status-payload.json`。
- 这次 Payload 失败是预期的设备输入门禁，不代表 M3 构建失败。M3 通过的是 GitHub
  Runner 上的远端构建；本地 Flash/All 仍缺设备专用 Data seed、UEFI、vendor_boot、
  stock 镜像和恢复链。
- `platform-tools/adb.exe`、`platform-tools/fastboot.exe` 仍缺失，`tools/xiaomi/`
  仍只有占位说明。
- Data seed 首装候选仍明确标记为 `production_storage_qualified=false`、
  `device_boot_verified=false`；本地旧 M2 candidate 已标记为历史文件，当前 M3 candidate
  由 Run `46151641920` 的 provenance 和证据目录记录。

## 安全边界

- 不运行 `fastboot flash`、擦除、恢复、格式化或任何设备写入。
- 不把 Global 候选、历史临时路径、空文件、别地区 ROM 或别机型 UEFI 当作 Muyu 资产。
- 官方 `macos.yml` 只上传脱敏日志，不上传构建镜像。
- 真实构建需要 macOS/Xcode 或受支持的 POSIX 环境；Windows 只用于准备和解析。
