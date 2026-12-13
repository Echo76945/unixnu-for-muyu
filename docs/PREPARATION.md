# Xiaomi Pad 7 Pro（muyu）iPadOS 27 文件准备说明

更新日期：2026-11-29
目标：iPadOS `27.0.1` / Build `24A446` / 设备代号 `muyu` / DeviceClass `j820ap`

## 当前结论

- 公开可获取的 Apple 输入、源码仓库、构建配置、触摸固件、GPU SQE/GMU 和一份可复现的
  Global stock 候选已经准备好，并通过了当前能够执行的校验。
- 仍缺少 UEFI 源码/FD、Muyu Data seed、vendor_boot 基线、userdata 备份、与设备地区
  和版本匹配的原厂恢复镜像，以及精确匹配的 ZAP、primary DTB 和 GPU DTB。
- 本目录只做文件准备，**没有刷机、擦除分区、连接设备写入或执行 `fastboot flash`**。
- Windows 可用于下载、解包、Git 管理和 ADB/Fastboot 操作，但 `unixnu` 官方只支持 macOS/Linux 构建。
- GitHub Actions 官方 `macos.yml` 只上传脱敏文本日志，不上传 kernel、payload、userdata 或 boot 镜像。

## 已准备并验证

### Apple 输入

| 文件 | 大小 | SHA-256 |
| --- | ---: | --- |
| `fw\ipsw\iPad17,1,iPad17,2,iPad17,3,iPad17,4_27.0.1_24A446_Restore.ipsw` | 11,654,176,243 | `fa93b653cc03c80ee5009302545479cb3b0f7bbaaa43f43a25e70cc328575b7a` |
| `fw\ipsw\24A446\kernelcache.decompressed` | 80,035,840 | `38e6d9fa5f789b8228f4617ef4c6d2a3fd8ab564abdc9b62920f1db53fc1780a` |
| `fw\ipsw\24A446\kernelcache.release.ipad17` | 24,014,290 | `802b495b3c5c587ec7c547c559652a31ebbff05532653441b5df70ee945110e7` |
| `fw\ipsw\24A446\DeviceTree.j820ap.im4p` | 65,439 | `ffdbcd7481ed11069ee6cdb0f8322894c0ec7c49bdedae04b632752047015b90` |
| `fw\trust-24A446\24A446-original-trust.bundle` | 88,308 | `dc655bcb2ddfaea214f9ec83659b3fc8d8b658bafac2b5a004fb4179a25c89bf` |
| `.cache\firmware\novatek\novatek_nt36532_n81a_fw_csot.bin` | 245,760 | `358d7115e8be27926d57aaffbf2d0313edb810cc6b532869d17148fb00f918cd` |

IPSW 是 Apple 原始 URL 下载的完整文件；ZIP 成员 CRC、总大小和 SHA-256 均已校验。
提取记录在 `fw\ipsw\24A446\extraction.json`，trust bundle 记录在
`fw\trust-24A446\24A446-original-trust.bundle.json`。

### 公开 Global stock 候选

已从固定公开 dump `ChkDumps/xiaomi_muyu_dump` 提交
`281a017dc7164d9215f228d9a9ed1d8cdcc3a71d` 取得并核验：

- Region：Global
- Version：`OS3.0.4.0.WOYMIXM`
- Android：16
- Build：`BP2A.250605.031.A3`
- Model：`24091RPADG`

| 文件 | 大小 | SHA-256 |
| --- | ---: | --- |
| `fw\stock\public-global-os3.0.4.0-woymixm\boot.img` | 100,663,296 | `b5a8f3759682b7c4e46896d02515b006a1d96f7eb55399502cd6dc0867635eb9` |
| `fw\stock\public-global-os3.0.4.0-woymixm\vendor_boot.img` | 100,663,296 | `f6ce090e98c5b9605e6206542de2cc1b266e57c0150711134a69ec38160eebf2` |
| `fw\stock\public-global-os3.0.4.0-woymixm\init_boot.img` | 8,388,608 | `a4295849ee303cfbb38be19989d360be32d4d790140fc7d72150ec3e3b89f5e1` |
| `fw\stock\public-global-os3.0.4.0-woymixm\recovery.img` | 104,857,600 | `50c0ab675263f8b8cea67c4a3d2e0cd2ea8698022bd55debbab2dab1ee82de8e` |
| `fw\stock\public-global-os3.0.4.0-woymixm\dtbo.img` | 20,971,520 | `3d71743e4569b4c4df2f8226b699d204205428c63448cce2ad98857dda921764` |

三个分卷镜像均按 `aa`、`ab`、`ac` 顺序拼接，并先用固定 Git tree 中的对象哈希核对分卷。
此前误把 `boot.img.aa` 单独当作完整镜像，得到约 49 MB 的错误文件；该结果已废弃，
现在的 `boot.img` 已用完整大小 `100,663,296` 字节和上表 SHA-256 复核。

这些文件是 **candidate-only**，不是设备匹配的恢复集：`boot.img`、`vendor_boot.img`、
`recovery.img` 的 SHA-256 前缀均不匹配历史 pin（分别为 `bf68c1be`、`69f1e38c`、
`c40dcb96`）。不得改名后放进 `fw\stock` 的权威文件名。

`scripts\extract-vendor-boot-dtbs.py` 已修正 DTB 偏移计算：先跨过一页 header，再按
`page_size` 对齐 `vendor_ramdisk_size`，然后才读取 concatenated DTBs。使用修正后的脚本
从上述候选 `vendor_boot.img` 提取出四份 DTB：

| 候选 DTB | SHA-256 |
| --- | --- |
| `dtbs\dtb_0.dtb` | `9e51300445dda522c4424a290441fe3966949a4f78426e10ffaefd96a1baa2fa` |
| `dtbs\dtb_1.dtb` | `f6801d13bd27507acd27646690d5eb6a3d90f3d5a78fe27d5a135cf2acad0d38` |
| `dtbs\dtb_2.dtb` | `f02f2e43961aacda53c9dc5cc4e8af4b9c58474c5afc936cb3add06c19560f88` |
| `dtbs\dtb_3.dtb` | `863801a57a1b562515bf9738d98046a1bb14a653453ac19cb244ba04d14b048c` |

四份均不匹配项目 pin 的 primary DTB
`c0974ed235ad3abf883e87a5dcc5b84cd54d00890564e3bbd0df8c0a9ae5dfc4`
或 GPU DTB `cb78f76be34bbd712e10acb28920cd561bdf0a98c62d90643f69ea177551d01b`，
因此只保留在候选目录。

### GPU 固件

| 文件 | 大小 | SHA-256 | 状态 |
| --- | ---: | --- | --- |
| `fw\gpu-firmware\gen71100_sqe.fw` | 66,036 | `b6df660d109504dbea5a266910b037a33d893a11c6de52f524a5fd112008c401` | 已接受 |
| `fw\gpu-firmware\gen71100_gmu.bin` | 80,680 | `435c7bac9a328b8a100df930b84b65b4d579e42be44785d0e60e3729291bb864` | 已接受 |
| `fw\gpu-firmware\gen71100_zap.mbn` | 12,088 | `463ba9b7d2e3f03ac0e6fa6358bf9c886c689b43af14face6a734bf289439fb4` | 仍缺失 |

SQE 和 GMU 来自上述固定 Global dump 的 `vendor/firmware`，来源与哈希分别记录在
`fw\gpu-firmware\PROVENANCE.md`。同一 dump 的
`candidates\gen71100_zap.global-os3.0.4.0-woymixm.mbn` 哈希为
`35dfd0b5c89b66f327c06a8b4a41e80244ddaee32e61ba53841a56c7aac08549`，
不匹配要求的 `463ba9b7...`，已明确拒绝。

### 源码

| 目录 | 上游 | 上游基线 | 当前固定构建提交 |
| --- | --- | --- | --- |
| `UniXNU` | `https://github.com/UniXNU/UniXNU.git` | `e7bddb9a7eecdcf81f36da9fa38bd9d4d3f155c2` | `5fb27f3eece0512210eecfea18c551600db8e5b3`（`muyu-ipados27`） |
| `UniXNU-muyu` | `https://github.com/yehua123-oos/UniXNU-muyu.git` | `5e99d2b16421b469a9961ec872d74ab4466f97b8` | workflow `a97f5eae4b1bf015fef155214e88204781b287ee`；device 输入 `54f13e4ad6f8febf6d503ac3f6f21ecd773a80fb` |
| `UniXNU-sm7675-common` | `https://github.com/Allenwdk/UniXNU-sm7675-common.git` | `7f857a825a3c1f0882a50eaa824249c714d9679d` | `7f857a825a3c1f0882a50eaa824249c714d9679d` |

`manifests/inputs.json` 的仓库 `commit` 字段校验当前 checkout；上游基线单独记录在
`upstream_commit`，不再把两者混为同一提交。

`UniXNU` 的 20 个 Git submodule 已初始化。`UniXNU\out\feeds` 中 9 个固定源码 feed
全部检出，工作树干净：

| Feed | 提交 |
| --- | --- |
| `xnu-3199e8bc` | `ac9718fb1af618d5ce8678d0dc6e8a58f252216f` |
| `libplatform-e8393748` | `b7ed7cf5cf7dd12b98672435db2225a860f199d8` |
| `libdispatch-4941bbbe` | `701f4d1a24ae9c6863901bbbb22624b7d1b87321` |
| `libpthread-4ff01b57` | `1f4f5265b319111142f1bf3a27d4484ef5a98314` |
| `AvailabilityVersions-8280ff26` | `149b1777f3e8c2133042d8e188f72e3adf6a7110` |
| `corecrypto-2023-c0651bae` | `11fba65b12d8830630e248dfa8344caf8b065f26` |
| `IOStorageFamily-67f9003c` | `e45fbe30a7879e0b16e26dddb78538f1b00e0bff` |
| `IOHIDFamily-f53ac321` | `e31e90a24c27ad6cbe981650d12a1a4124065b03` |
| `mu_basecore-8f10084c` | `cfb93724a06ff86ff5ba971413368a7809ee42a5` |

`mu_basecore` 的 5 个 EDK2 子模块也已检出。`unixnu fetch` 第一次在镜像下载阶段返回
非零状态；重试并完成所有 feed 后返回 `0`，结果已由 Git HEAD 和 clean status 复核。

`UniXNU-muyu-main` 是用户原有的解压快照，保留不动。正式构建使用带 Git 元数据的
`UniXNU-muyu`。`sources` 中的旧源码压缩包缺少 submodule，只作参考，不作为构建树。

### 本地配置

- `UniXNU\unixnu.local.toml`
  - 指向本目录内的设备仓库、IPSW、kernelcache 和 trust bundle。
  - `uefi` 指向尚未补齐的 `Mu-Silicium`。
  - `data_ramdisk` 指向尚未补齐的 `muyu-data-200g.dbr`。
  - `jobs = 8`，`target = "DEBUG"`。
- `UniXNU-muyu\local.toml`
  - 将 `sm7675` SoC 源定向到本地固定提交 `UniXNU-sm7675-common`。
- `secrets\UNIXNU_UNIQUE_CHIP_ID.txt`
  - 已生成随机、非零的 16 位十六进制 ID。
  - 必须在这台设备上保持稳定，不要提交或公开。
  - GitHub Actions 中使用同名 repository secret。
- `UniXNU-muyu\unixnu.lock`
  - 已由 fetch 生成，记录公开 Git 引用。
  - `sm7675` 是本地 source override，因此 `unixnu status` 会提示 1 个本地源未由 lock
    固定；这是当前的预期状态。

`unixnu status` 已成功解析 `muyu`、iPadOS 27 profile、79 个 patch 和完整本地路径。
Windows 会打印“不支持”的警告，但 `status` 和 `defconfig` 仍可用于准备阶段。

## 仍需补齐的输入

以下文件没有在公开仓库、Release 或可确认的公开直链中发布。**不要用同名空文件、
随机数据或别的机型文件替代。**

### 构建和启动关键项

| 目标路径 | 用途 | 状态/来源 |
| --- | --- | --- |
| `Mu-Silicium\Platforms\Xiaomi\muyuPkg\muyu.dsc` | Muyu UEFI 源码入口 | 私有或未公开 |
| `Mu-Silicium\Build\muyuPkg\DEBUG_CLANGPDB\FV\SILICIUM_UEFI.fd` | 已验证 UEFI FD，或由私有源码构建 | 私有/历史产物 |
| `fw\vendor_boot_lite.img` | 已验证的 vendor_boot 基线，已知 SHA 前缀 `c58ad307` | 历史工作区 |
| `fw\vendor_boot_btn2.img` | Android/iPadOS 保底镜像，已知前缀 `534125e3` | 历史工作区 |
| `fw\data-seed\muyu-data-200g.dbr` | Muyu Data seed（`DBRDISK1`） | 设备原 Data 状态或历史工作区 |
| `fw\userdata-backup\userdata-root.sparse` | 约 8.9 GB 的 iPadOS root 备份 | 历史工作区；文档标记为唯一副本 |
| `fw\userdata-root-preboot.sparse` | 27 线 preboot/SystemOS sparse 容器 | macOS 构建后生成并修补 |

`fw\data-seed.img` 是旧文档中的历史名称，不是当前权威路径；不要复制成两个模糊输入。

### 原厂恢复和硬件数据

| 目标路径 | 用途 | 来源 |
| --- | --- | --- |
| `fw\stock\boot.img` | 原厂 boot 恢复/启动，历史前缀 `bf68c1be` | 与设备地区一致的原厂 ROM |
| `fw\stock\vendor_boot.img` | 原厂 vendor_boot 和 DTB 来源，历史前缀 `69f1e38c` | 同一原厂 ROM |
| `fw\stock\init_boot.img` | Android init_boot 恢复输入 | 同一原厂 ROM |
| `fw\stock\recovery.img` | 原厂 recovery，历史前缀 `c40dcb96` | 同一原厂 ROM |
| `fw\stock\dtb_3.dtb` | Muyu 主 DTB | 从 stock vendor_boot 提取 |
| `fw\dtb_04.dtb` | GPU 节点/属性 DTB | 从 stock vendor_boot 提取 |
| `fw\gpu-firmware\gen71100_zap.mbn` | Adreno 735 ZAP 固件 | 原厂 vendor 固件 |
公开 NT36532E 触摸固件已从 `map220v/nt36532e_win` 的固定提交
`603b0d2a8303ca95983bcf93be396a8c1a950d07` 取得并校验；来源记录在
`.cache\firmware\novatek\PROVENANCE.md`。

GPU 固件不是基础 kernel-only 构建的必需项，但完整硬件验证需要它们。SQE/GMU 已按摘要
接受；ZAP 仍未找到匹配副本。每个已知摘要都已写入 `manifests\inputs.json`，取得文件后
必须按摘要校验。

### 用户自行下载

| 目录/文件 | 说明 |
| --- | --- |
| `platform-tools\adb.exe`、`platform-tools\fastboot.exe` | Google Android SDK Platform Tools |
| `tools\xiaomi\` | Xiaomi 解锁/线刷工具；不重新打包或修改厂商工具 |
| `tools\muyu-flash-mode.sh` | 上游引用但未发布的安全刷写入口；缺失时禁止手敲 flash 序列 |

## 原厂 ROM 必须按设备地区选择

附件没有给出设备地区或当前 HyperOS/Android 版本，因此不能盲选 CN/Global ROM。
先通过 ADB 读取信息，不写设备：

```powershell
adb shell getprop | Select-String 'ro.product.device|ro.product.name|ro.build|mi.os|hyperos'
powershell -ExecutionPolicy Bypass -File scripts\download-stock-rom.ps1 -InspectDevice
```

脚本当前列出的公开候选：

| 地区 | 版本 | Android | MD5 |
| --- | --- | --- | --- |
| 中国 | `OS4.0.4.0.XOYCNXM` | 17.0 | `8306d3c307a0b29e19a036da51778086` |
| Global | `OS3.0.304.0.WOYMIXM` | 16.0 | `644a03686a4719d1edc8809c1c14eef9` |

此外，本目录已经保留一份固定提交的 Global `OS3.0.4.0.WOYMIXM` dump 作为可复现候选，
但它同样不匹配历史设备 pin，不能仅凭“Global”或“muyu”名称当作恢复包。

确认地区和版本后再下载，并解出 `fw\stock` 的原厂镜像：

```powershell
powershell -ExecutionPolicy Bypass -File scripts\download-stock-rom.ps1 -Region cn
# 或：-Region global

powershell -ExecutionPolicy Bypass -File scripts\extract-stock-images.ps1 `
  -Archive fw\stock\downloads\<下载到的.tgz>

python scripts\extract-vendor-boot-dtbs.py fw\stock\vendor_boot.img
```

## 软件和运行环境

已在本目录准备：

- `.venv`：Python 3.11 虚拟环境，包含 `lzfse 0.4.2.post1`、`remotezip 0.12.6`、
  `requests 2.34.2`。
- `.tools\python`：`lzfse` Windows amd64 wheel，供提取脚本直接使用。
- Git checkout 和固定源码 feed 已准备好。

实际构建所需环境：

- macOS 26（`macos-26` runner）和 Xcode 26.6，或受支持的 Linux 构建环境。
- Homebrew/Xcode 工具链：`llvm`、`lld`、`mtools`、`dtc`，以及可选的 `unifdef`。
- `unixnu` 本身会检测 Xcode、`hdiutil` 或 Linux 工具链；Windows 不能完成 kernel、
  payload、userdata、firmware 和 bootimg 的正式构建。

## GitHub Actions 事实和当前硬编码

官方 workflow：`UniXNU\.github\workflows\macos.yml`。

它支持：

- `kernel`
- `kernel payload`
- `kernel userdata`
- `kernel userdata payload`

需要配置的 repository secrets：

- `UNIXNU_DEVICE_TOKEN`：设备仓库为私有仓库时需要。
- `UNIXNU_UNIQUE_CHIP_ID`：payload 需要，且必须与本地稳定值一致。

该 workflow 的日志会脱敏，但只上传 `.log` 文件，不上传镜像产物。

设备仓库 `board.toml` 的 `[firmware].packages` 仍有原作者绝对路径：

```text
/Users/diannao/pad7pro-xnu/UniXNU-27/drivers/DarwinBoot
```

本目录准备了一个**未自动应用**的兼容补丁：

```text
patches\muyu-board-darwinboot-path.patch
```

它完成两件事：

1. 把该项改成 `{tree}/drivers/DarwinBoot`。
2. 把 `DarwinBoot` 加入 schema 2 的 `[components].include`；否则核心不会组装该组件。

使用前先 `git apply --check`；当前固定设备提交上已通过该检查。在 GitHub Actions 中
必须提交到设备 fork，或通过经过审查的 `pre_build` 应用，不能假设本地文件会自动出现在
runner 中。

`skip_setup_tool = "scripts/seed-data-skip-setup.py"` 和
`scripts/bundle-ipsw-trust.py` 已在当前 `UniXNU` 核心仓库中存在，不是缺失文件。

公开源码仍存在未闭合的能力漂移，完整记录见 `SOURCE-AUDIT.md`：

- `components.toml` 声明 DarwinBoot `3c757340...`，实际公共 checkout 是 `5243c68...`，
  设备文档引用的 `1598841` 不在公共历史中。
- 公共 DarwinBoot 能解析 MH_FILESET，但没有设备注释声称的
  `kernel.macho.0`/`kernel.macho.1` 拼装实现。
- `native_cpu_owner` 当前没有消费点，`scripts/patch-prelinked-personality.py` 不存在。
- `split_kernel` 只有注释，没有当前实现。

因此 `unixnu status` 能解析配置，不等于 personality 改命和分片内核加载已经验证。

## 校验命令

查看准备范围：

```powershell
powershell -ExecutionPolicy Bypass -File scripts\verify-preparation.ps1 -Scope Build
powershell -ExecutionPolicy Bypass -File scripts\verify-preparation.ps1 -Scope Payload
```

生成 checkpoint 哈希清单并做完整 Build 哈希校验：

```powershell
powershell -ExecutionPolicy Bypass -File scripts\write-checksums.ps1
powershell -ExecutionPolicy Bypass -File scripts\verify-preparation.ps1 -Scope Build -Full
```

Build 报告写入 `manifests\preparation-status-build.json`；机器可读输入清单是
`manifests\inputs.json`。checkpoint 哈希清单位于 `manifests\SHA256SUMS.txt`。
候选文件也会逐项校验，任何 candidate 的大小或 SHA-256 漂移都会使校验脚本失败。

2026-11-29 本次结果：

- `scripts\write-checksums.ps1`：写入 39 个现有文件，包含 `manifests\inputs.json` 自身。
- `-Scope Build -Full`：8 present / 16 missing / 0 mismatch /
  0 required missing；候选 11 present / 0 mismatch。
- `-Scope Payload`：8 present / 16 missing / 0 mismatch / 1 required missing；
  唯一 required missing 是 `fw\data-seed\muyu-data-200g.dbr`。报告保存在
  `manifests\preparation-status-payload.json`。
- `adb.exe`、`fastboot.exe` 仍缺失，`tools\xiaomi\` 仍只有占位说明文件。

Build 仓库检查使用 `manifests\inputs.json` 的当前 checkout `commit`，上游基线保存在
`upstream_commit`。Payload 的 required missing 是设备写入门禁，不影响已经通过的 M3
GitHub Runner 远端构建。

## 目录

```text
F:\33540\Downloads\muyu\
├─ UniXNU\                        核心构建器、固定 feed 和 submodule
├─ UniXNU-muyu\                   正式设备仓库 checkout
├─ UniXNU-sm7675-common\          固定 SoC 源
├─ UniXNU-muyu-main\              用户原有快照，保留不动
├─ Mu-Silicium\                   UEFI 私有源码/FD 待补
├─ fw\ipsw\                       已验证 IPSW、kernelcache、DeviceTree
├─ fw\trust-24A446\               已验证 trust bundle
├─ fw\data-seed\                  Data seed 待补
├─ fw\stock\                      设备匹配原厂集待补；Global 候选单独存放
├─ fw\gpu-firmware\               SQE/GMU 已接受；ZAP 待补
├─ fw\userdata-backup\            iPadOS root 备份待补
├─ platform-tools\                用户自行放入 adb/fastboot
├─ tools\xiaomi\                  用户自行放入小米工具
├─ scripts\                       下载、提取、校验脚本
├─ manifests\                     输入清单、状态和 SHA256
└─ patches\                       尚未自动应用的可移植性补丁
```

## 安全边界

在 Data seed、UEFI、region/build-matched stock recovery、精确 ZAP/DTB 和
`muyu-flash-mode.sh` 全部取得并核验前，不应进入设备写入阶段。当前 27 线仍依赖历史
设备状态和私有构建资产，不能把“源码已准备”或“已有 Global 候选”误写成“设备可以
直接刷写”。
