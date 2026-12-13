# Muyu iPadOS 27 阶段状态

更新时间：2026-11-29 12:54（Asia/Shanghai）

本文件按移植计划书的 M0-M8 里程碑记录实际状态。只有具备可复核证据的条目才标记为 PASS。

## 状态总览

| 阶段 | 目标 | 当前状态 | 证据或阻塞 |
| --- | --- | --- | --- |
| M0 | Git / Platform Tools / GitHub Actions 可用 | PARTIAL | Git、Python、浏览器、Fork、workflow 可用；Platform Tools、Xiaomi 工具、bootloader 解锁状态和完整原厂恢复包仍缺失 |
| M1 | macOS Runner 成功完成 kernel | PASS | Run `46138496641` success；Build kernel 与 Verify the prelinked kernel 均 success；证据见 `M1-EVIDENCE.md` |
| M2 | payload 构建通过 | PASS | Run `46145728284` success；`Build payload` 实际执行且 success；证据见 `M2-EVIDENCE.md` |
| M3 | userdata 构建通过 | PASS | Run `46157886626` 整体 success；`Build userdata` 与 `Build payload` 均实际执行并 success；证据见 `M3-EVIDENCE.md` |
| M4 | 设备进入 UEFI | BLOCKED | 缺少设备、已生成并验证的 UEFI FD、匹配的 stock `vendor_boot`、完整恢复链和设备匹配原厂包 |
| M5 | XNU kernel 启动 | BLOCKED | 依赖 M4 和真机串口/屏幕/panic 证据 |
| M6 | APFS/SystemCryptex 阶段通过 | BLOCKED | 依赖 M5；需要 24A446 root image、完整 block tables 和 owner policy 运行验证 |
| M7 | 用户态继续执行 | BLOCKED | 依赖 M6；需要有效 Data seed 和 userdata/root 输入 |
| M8 | 显示、触摸、GPU/UI 验证 | BLOCKED | 依赖 M7；当前公开线路仍有显示、触摸和 GPU/UI 限制 |

## 固定输入

| 项目 | 固定值 |
| --- | --- |
| UniXNU 上游 | `e7bddb9a7eecdcf81f36da9fa38bd9d4d3f155c2` |
| UniXNU M1-M3 分支 | `5fb27f3eece0512210eecfea18c551600db8e5b3` |
| UniXNU-muyu 上游 | `5e99d2b16421b469a9961ec872d74ab4466f97b8` |
| UniXNU-muyu M1-M3 设备提交 | `54f13e4ad6f8febf6d503ac3f6f21ecd773a80fb` |
| UniXNU-muyu 根策略分支 | `e4bbd597939e6179feb99b094fb2cd971b219b28` |
| UniXNU-sm7675-common | `7f857a825a3c1f0882a50eaa824249c714d9679d` |
| OS profile | `ipados-27.0.1-24A446` |
| Defconfig | `muyu-userland_defconfig` |
| Xcode | `26.6` |
| IPSW | Apple `24A446`，SHA-256 `fa93b653cc03c80ee5009302545479cb3b0f7bbaaa43f43a25e70cc328575b7a` |
| Trust cache | `24A446-original-trust.bundle`，SHA-256 `dc655bcb2ddfaea214f9ec83659b3fc8d8b658bafac2b5a004fb4179a25c89bf` |
| Data seed 首装候选 | 设备仓 Run `46151641920`，`muyu-data-200g.generated.dbr`，SHA-256 `99dca1bf0c0a96251156f9b11532bf1263845e7903ebf168416c03133c66b66b` |

## M0 记录

- Git 可用。
- Python 3.11 本地准备环境可用。
- GitHub Fork：`Echo76945/UniXNU` 已建立；源仓当前不能调度新 run，设备仓
  `Echo76945/UniXNU-muyu` 的 Actions 正常。
- Workflow：`.github/workflows/macos.yml`，ID `432711731`。
- 当前 Fork 已配置 `UNIXNU_UNIQUE_CHIP_ID` 和 `MUYU_DATA_SEED_PASSPHRASE`（只核验名称，未读取值）。
- 2026-11-28：源仓 `Echo76945/UniXNU` 的 Actions 已禁用，重跑不会分配 runner；
  设备仓 smoke dispatch `46104001217` 成功，后续 Data seed 与构建均迁入设备仓。
- 迁移入口：`Echo76945/UniXNU-muyu@7e35223` 的
  `.github/workflows/muyu-macos.yml`，workflow ID `433385017`，固定源提交和设备构建提交。
- 设备仓已配置 M2/M3 所需的 `UNIXNU_UNIQUE_CHIP_ID` 和
  `MUYU_DATA_SEED_PASSPHRASE`（只核验名称，未读取值）；当前 Data seed artifact
  与 M3 同仓，读取只使用 workflow 自身的 `GITHUB_TOKEN`。
- `platform-tools/adb.exe` 和 `platform-tools/fastboot.exe` 尚未由用户放入。
- `tools/xiaomi/` 仍只有占位说明。
- 尚未连接设备，因此 bootloader 解锁状态未知。
- 现有 Global stock dump 只是候选，不能作为设备恢复包。

M0 完成条件：用户补齐 Platform Tools 和 Xiaomi 工具，设备以只读方式确认型号、地区、版本与解锁状态，并准备与设备地区/版本一致的完整原厂恢复包。

## M1 记录

### 首次运行

- Run：`45998552482`
- 结果：FAILED
- 失败步骤：`Check the inputs`
- 原因：macOS Runner 的 Python 3.13 下，`test_boot_template.py` 的 LZMA-alone 往返测试失败。

### 修复

- 分支：`muyu-ipados27`
- 提交：`88d205c7307b4792690c5463f2d2ff3b59ab409f`
- 改动：保留 LZMA-alone 的未知长度头和 end marker，不再写入会与 end marker 冲突的已知长度。
- 本地 Python 3.11 测试通过；最终以 macOS Runner 的实际结果为准。

### 后续失败与修复

- Run `46003979989`：`Build kernel` 失败。设备仓库的 IOStorageFamily pin 为 `e45fbe30...`，但它不是目标内核构建要求的 `7edb88fb...`。
- 设备修复：`Echo76945/UniXNU-muyu@7b3438803d7dd7251afca8afbeacb8d8aaad4cc3`，保留其余 27 线路 pin。
- Run `46008356809`：`Build kernel` 再次失败。真实首个错误是 `scripts/policies/.../OS/manifest.bin` 不存在；设备仓库只应提供 544 字节 `manifest.header.bin`，完整 block tables 属于 userdata 阶段。
- workflow 修复：`muyu-ipados27@202eb3b61b129f6b9eb7d7f994b547707bf3a553`，kernel 步骤明确设置 `XNU_SOURCE_STORAGE_TABLES=userdata`。
- Run `46010062902`：`Build kernel` 失败。真实首个阻塞是 `build-sheng-source-storage.py` 找不到 `BootLog.c`；组装树按 `board.toml` 将设备包挂为 `kits/muyu`，脚本却仍硬编码查询 `kits/sheng`。
- 修复：`muyu-ipados27@6fe1b670bcb7c69937e7e2fe2707c49b23a2de3c` 优先按 `[board] kit` 解析 `kits/<kit>`，保留 `kits/sheng` 兼容回退，并新增两条回归测试。
- Run `46017623308`：`Build kernel` 失败。`BootUiTraceProbe.c` 缺少 VM 用户读取函数声明。
- 设备修复：`Echo76945/UniXNU-muyu@c7a0d58` 补齐 VM 用户读取声明。
- Run `46020120507`：编译阶段已通过，arm64e 内核链接首错为 `_arm64_platform_sleep_hook`、`_ml_static_mfree_prepare`、`_native_ufs_store_write_cached`、`_source_corecrypto14_original`、`_source_corecrypto14_start_once` 未解析。
- source 修复：`Echo76945/UniXNU@8eff746` 在 source-storage 构建中生成三个必需地址的弱定义，并新增回归测试；FUA 写回退保持持久性语义。
- 配置修复：`Echo76945/UniXNU-muyu@c5ac31c` 将 `CONFIG_XNU_CRYPTO_BOOTSTRAP` 从 `prelinked` 改为 `source`，使两个 source corecrypto 符号参与链接。
- 本地验证：source-storage 单测 `7/7 PASS`、`py_compile` PASS、`git diff --check` PASS；独立只读复核无阻断项。
- Run `46025287263`：原生 arm64e kernel 已构建出 `mach.development.bcm2837`，
  最终在 prelink 阶段失败，缺少
  `build/xnu/fileset-reference/mach.release.bcm2837.unstripped.noctf`。
- 设备修复：`Echo76945/UniXNU-muyu@79f8b39` 在
  `build-sheng-source-storage.py` 之后执行
  `build-fileset-release-reference.py --tree . --lto`。

### 中间失败与门禁修复

- Run `46104307401`：`Build kernel` 失败，未形成 M1 PASS。
- Run `46138286000`：`Check the inputs` 失败。`test-runtime-inputs.py` 在
  kernel-only 输入门禁中提前导入尚未初始化的
  `drivers/DarwinBoot/Test/packed_ramdisk.py`；kernel 构建尚未开始。
- 修复提交 `Echo76945/UniXNU-muyu@d5f07a9` 只从 kernel 早期输入门禁移除该
  runtime 测试；`test_boot_template.py`、`test_kernel.py` 和 OS/board prelink
  策略仍保留。

### 最终通过

- Run：`46138496641`
- URL：<https://github.com/Echo76945/UniXNU-muyu/actions/runs/46138496641>
- 结果：`completed / success`，attempt `1`
- Workflow 提交：`d5f07a9a5514f2c20ef50769e41b8827b732d76f`
- 源提交：`5fb27f3eece0512210eecfea18c551600db8e5b3`
- 设备构建提交：`54f13e4ad6f8febf6d503ac3f6f21ecd773a80fb`
- 参数：`defconfig=muyu-userland_defconfig`，`steps=kernel`，Xcode `26.6`，
  `macos-26-intel`
- `Build kernel`、`Verify the prelinked kernel`、日志收集和上传均为 success；
  userdata/payload 正确 skipped。
- `kernel.macho`：95,780,864 bytes，arm64e，filetype `12`，包含
  `com.apple.kernel` 且 split-info v2 有效。
- 脱敏 artifact `unixnu-muyu-logs-1` 与 raw job log 已归档到
  `artifacts/m1-run-46138496641/`；完整证据见 `M1-EVIDENCE.md`。

M1 完成条件已满足：同一 run 的 kernel 构建与结构校验成功，脱敏日志已归档。

## M2/M3 记录

### M2 Payload

- 结果：PASS。
- Run：`46145728284`
- URL：<https://github.com/Echo76945/UniXNU-muyu/actions/runs/46145728284>
- 固定 workflow：`22bce0f03ef8581dd5cc57140d8b77058b8a9375`
- 固定 source/device：`5fb27f3...` / `54f13e4...`
- M2 历史 Data seed：Run `46009161786`，源提交 `cef5de7b...`，packed SHA-256
  `4e73030d...`。该 seed 仅对应当时 M2 的构建路径，当前 M3 候选已改为设备仓
  Run `46151641920` / `99dca1bf...`。
- `Build kernel`、`Verify the prelinked kernel`、`Configure payload toolchain` 和
  `Build payload` 均 success；`Build userdata` 按预期 skipped。
- 输出为 `94 MiB` FAT payload；kernel 为 95,780,864 bytes，SHA-256
  `0495108fcd0c4af889ee9eefd53ac2bf3fa81d7cede24bcecf49f928c7810235`。
- 首次失败 Run `46143355578` 的真实首错是 Intel runner 上硬编码的
  `/opt/homebrew/opt/llvm/bin/llvm-nm` 不存在；workflow 提交 `22bce0f` 改为动态解析
  Homebrew LLVM/LLD 前缀并核验工具后通过。
- 完整证据与日志哈希见 `M2-EVIDENCE.md` 和 `artifacts/m2-run-46145728284/`。

### M3 Userdata

- 结果：PASS。
- Run：`46157886626`
- URL：<https://github.com/Echo76945/UniXNU-muyu/actions/runs/46157886626>
- Workflow 提交：`a97f5eae4b1bf015fef155214e88204781b287ee`
- 步骤：`kernel userdata payload`，保持已通过的 kernel、payload 参数不变。
- 固定 source/device：`5fb27f3...` / `54f13e4...`。
- Data seed：设备仓 Run `46151641920`，head `f6bd4007...`，packed SHA-256
  `99dca1bf0c0a96251156f9b11532bf1263845e7903ebf168416c03133c66b66b`。
- Run 整体为 `completed / success`，attempt `1`，耗时约 44 分 34 秒。
- `Build kernel`、`Verify the prelinked kernel`、`Build userdata`、
  `Configure payload toolchain`、`Build payload`、`Summary` 和
  `Remove proprietary inputs` 均 success。
- Data seed 解密后的 packed SHA-256 校验直接输出 `OK`。
- Kernel 为 95,780,864 bytes，SHA-256
  `e15c338adc965853efb0233c748e7b65fad9d695e984be1a543f47feccd9eba4`；
  arm64e fileset、`com.apple.kernel` 和 split-info v2 结构校验通过。
- Userdata 镜像为 15,631,122,432 bytes（14.56 GiB），目标分区为
  241,617,055,744 bytes；OS 为 9,613,344,768 bytes，SHA-256
  `8a12cdad43f8f0d33dadcf01a800a560222baf40c05f71374c460ba57ba3a739`；
  SystemOS 为 6,016,729,088 bytes，SHA-256
  `d5b4873d35c85f96eaafaa31c59602b485afe33b5067eff1af67ba31204cdb4a`。
- `userdata-root.img` 路径已由日志直接记录。固定源码在记录该路径前写入
  `userdata-root.json`，因此可按成功控制流推断 JSON 已生成；但 JSON 内容和镜像本身
  均未上传，未做独立归档或哈希复核。
- Payload 输出为 94 MiB；固定源码使用 `mformat -F` 写 FAT 卷，因此 FAT 格式属于
  源码控制流推断。panic screen、no-reset 与 source corecrypto POST integrity
  补丁日志均存在。runtime selftests 尚未在真机执行。
- 2026-11-28 23:43 的进行中快照已保留为
  `artifacts/m3-run-46157886626/status-snapshot-in-progress-2026-11-28T234321+0800.json`，
  SHA-256 为
  `05e940f6f3912e95eb20826e3dbe0de43ebbba3fd690d2fa767565b487b704fe`。
  最终 `status-snapshot.json` SHA-256 为
  `a34a4b02cbb2cc6387de7e848765dff868fc9df29e189902ac1cd5c6266d230c`。
- Data seed 加密 artifact、provenance、logs 与 API 快照归档在
  `artifacts/data-seed-run-46151641920/`；`SHA256SUMS.txt` 覆盖 33 个文件，
  manifest SHA-256 为
  `f17a04c62c5ccafd7181b7c9a0fdde813a3b3ff2b4bee2af1569fad84f1ce6c5`。
  加密 artifact 到期时间：`2026-11-29T14:20:00Z`（上海时间 22:20）。
- Run `46154225910` 仅在 `Summary` 步骤失败：macOS 26 的
  `xcodebuild -version | head -n 1` 触发 broken pipe，`xcodebuild` 以 exit 134
  中止。修复提交 `a97f5ea` 移除该管道，最终 Run `46157886626` 使用此修复。
- 失败 Run 的日志与 API 快照已归档到 `artifacts/m3-run-46154225910/`；
  `SHA256SUMS.txt` 覆盖 48 个文件，manifest SHA-256 为
  `414d38174d5cef15652d8411e73d21640cf9b5a5c1867c3939ba55ac4c783689`。
- 第一次 M3 Run `46147814363` 的首错是 Intel runner 缺少 `ipsw`；workflow
  `06b0073` 安装并核验官方 `blacktop/ipsw v3.1.742` 后，该输入阶段已通过。
- M3 脱敏日志 artifact ID 为 `15269636887`，大小 99,032 bytes，ZIP SHA-256 为
  `7202c9002d3d49a70cb8e21a1478559ece4f904e5342df9bac1b043a74c29044`。
- `artifacts/m3-run-46157886626/SHA256SUMS.txt` 覆盖 30 个证据文件，manifest
  SHA-256 为
  `fa37282f423084c6e34cd9f7c2b078e5af72a0d76ca3bc340f35c802acb5dadf`。
- 完整证据和证据边界见 `M3-EVIDENCE.md`。

M3 完成条件已满足：同一 run 的 kernel、userdata 与 payload 构建步骤实际执行并成功，
Data seed 校验成功，公开文本证据已归档。该结论不包含真机运行或恢复链验证。

## M4 当前门禁

- 计划书的 M4 完成条件是设备实际进入 UEFI；只有真机画面、串口或其他可归因的运行
  证据才能标记 PASS，源码、FD 存在或 boot image 构建成功都不能替代。
- 当前没有连接设备，bootloader 解锁状态未知；`adb.exe`、`fastboot.exe` 和小米工具
  仍未放入。
- `Mu-Silicium/` 仍是占位目录，缺 `Resources/Configs/muyu.toml`、
  `Resources/Scripts/mkbootimg.py`、`BootShim/BootShim.S`、
  `Platforms/Xiaomi/muyuPkg/muyu.dsc` 和
  `Build/muyuPkg/DEBUG_CLANGPDB/FV/SILICIUM_UEFI.fd`。
- 权威 stock `vendor_boot`、`vendor_boot_lite`、`vendor_boot_btn2`、完整原厂
  boot/init_boot/recovery、精确 DTB/ZAP、Data seed 和 userdata 备份仍未齐。
- 当前没有经过验证的恢复链或安全写入入口。M4 只能先做设备只读识别、原厂包匹配、
  Mu-Silicium 构建和镜像结构验证；任何写入都必须等用户明确确认。

## 安全边界

- 不执行 `fastboot flash`、擦除、恢复、格式化或任何设备写入。
- 不把 Global 候选、旧 iPadOS 17 文件、空文件或别地区镜像当作 Muyu 输入。
- 官方 workflow 只上传脱敏文本日志，不上传 kernel、payload、userdata 或 boot image。
- Apple 派生 Data seed 只存在于 1 天期加密 Actions artifact 和本地工作区，不发布公开 Release；trust cache 从公开 IPSW 在 Runner 临时目录重建。
- M4 起所有真机操作都必须经过用户明确确认，并先完成恢复链核验。
