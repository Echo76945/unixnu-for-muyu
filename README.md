# unixnu-for-muyu

在 **小米平板 7 Pro**（代号 `muyu`，Qualcomm SM8635 / 骁龙 8s Gen 3，Adreno 735）上运行
**UniXNU + iPadOS 27.0.1（24A446）** 的公开进度仓库。本仓库保存 27 线交接文档、源码快照、
可复现的构建输入和成功启动镜像的证据，不包含私钥、口令或完整 IPSW。

> **当前冻结基线（2026-12-22）**：使用
> `cycle-gm171-coherent-noautoreset.img` 临时启动后，设备已进入系统激活/设置界面并到达桌面。
> 该镜像内置 8 GiB 逻辑容量的 Data seed，采用 `sheng-data-persist=2`，直接使用 `userdata`
> 根卷，没有单独根分区，也没有 `data-reset` 或 `autoreset`。
>
> **从现在起冻结 Data：不修改、不重建、不替换 dataseed。**

当前成功镜像为 130,985,984 字节，超过 GitHub 100 MiB 普通文件限制，因此不纳入 Git，
也不上传 Release；它保留在本地工作区，仓库只记录路径、哈希和验证证据：

- 本地路径：`D:\muyu-handoff-20261213\08-gpu\muyu-uke-gpu-gm171-20261219\images\cycle-gm171-coherent-noautoreset.img`
- 大小：130,985,984 字节
- SHA-256：`748bb0510c4b742db9cde54a05f3e455a09718e00e4728da0b8b6a01423b9a3f`

---

## 当前状态

| 阶段 | 状态 | 说明 |
| --- | --- | --- |
| UEFI、苹果 Logo、锁屏 | 已完成 | 早期里程碑保留在 11–12 月交接文档 |
| Adreno 735 原生 GPU 路径 | 已完成 | 12 月 19 日 300 秒测试无 GPU recovery，桌面与应用动画恢复 |
| 8 GiB Data / `userdata` 根卷 | 已完成 | 12 月 22 日成功进激活/设置界面并进入桌面 |
| 当前启动策略 | 已冻结 | 只用 `fastboot boot`，无 `data-reset`，无 `autoreset` |
| Wi-Fi | 未接入 | `board.toml` 尚无 `Ath12kWifi`；方案见 `docs/WIFI-PORT.md` |
| 热管理与 DVFS | 未完成 | 长时间运行仍需人工看护和间歇测试 |
| 上游同步 | 持续跟踪 | 设备源码快照 HEAD 为 `55ac972bef56c9e6ce7fcf6e3ecc6d1408408b08` |

本仓库同时提供 UniXNU 设备目录使用的 `board.toml` 与 `porting.toml`，板级身份为
`muyu` / `SM8635` / `ipados-27.0.1-24A446`。当前 `porting.toml` 的 `network` 区域仍为
`not-applicable`，与实际 Wi-Fi 状态一致。

---

## 当前基线与精确启动流程

| 项目 | 冻结值 |
| --- | --- |
| 成功镜像 | `cycle-gm171-coherent-noautoreset.img` |
| 镜像 SHA-256 | `748bb0510c4b742db9cde54a05f3e455a09718e00e4728da0b8b6a01423b9a3f` |
| 内嵌 `scratch-data.img` 大小 | 1,478,848 字节 |
| 内嵌 `scratch-data.img` SHA-256 | `88176027403c5c4f8a5f7bca8ddc81f38550e4908d656d756b2d739855375264` |
| Data 逻辑容量 | 8,589,934,592 字节（8 GiB） |
| 根卷 | `userdata`，不设置 `muyu-root-partition` |
| 持久化参数 | `sheng-data-persist=2` |
| 禁止参数 | `data-reset=1`、`sheng-autoreset` |

设备进入 Fastboot 后，成功流程只执行：

```cmd
D:\muyu-handoff-20261213\05-tool\platform-tools\fastboot.exe -s 8c0eb373 boot D:\muyu-handoff-20261213\08-gpu\muyu-uke-gpu-gm171-20261219\images\cycle-gm171-coherent-noautoreset.img
```

在镜像所在目录也可以执行同一条临时启动命令：

```cmd
fastboot.exe -s 8c0eb373 boot cycle-gm171-coherent-noautoreset.img
```

`fastboot boot` 只做临时启动，不写 `boot`、`userdata` 或其他分区。启动后等待进入激活/设置界面
和桌面。若串号不同，修改 `-s`；单设备环境可省略 `-s`。

这里的 8 GiB 是 **Data seed 逻辑容量**。成功镜像 ADT 里的 `dram-size` 仍为 2 GiB，详见
`docs/HANDOFF-2026-12-22.md` 和证据 JSON。

---

## 安全红线

1. **只允许 `fastboot boot`。** 不执行 `fastboot flash`、`fastboot erase userdata`、
   `fastboot -w`、recovery factory reset 或 lock bootloader。
2. **不再修改或重建 dataseed。** 所有后续实验镜像都必须保留成功镜像中的
   `Payloads/scratch-data.img`，SHA-256 必须仍是
   `88176027403c5c4f8a5f7bca8ddc81f38550e4908d656d756b2d739855375264`。
3. **禁止使用 seed-reset 镜像。** 不使用任何文件名包含 `seed-reset` 或启动参数包含
   `data-reset=1` 的镜像。12 月 21 日的 8 GiB 生成候选
   `build-inputs/data-8g/muyu-data-8g.generated.dbr` 只是构建输入，不是当前设备 seed。
4. `fastboot getvar` 必须重定向到文件，不要接 `head` 或 `grep -m1`；提前关闭管道可能卡住
   fastboot。
5. 使用墙充并保持设备有人看护；当前还没有完整 thermal/DVFS/watchdog 策略。
6. 不要把 `UNIXNU_UNIQUE_CHIP_ID`、`MUYU_DATA_SEED_PASSPHRASE`、设备锁屏密码或用户数据
   上传到公开仓库。

---

## 仓库内容

```text
README.md                       当前冻结基线和接手入口
docs/                           交接、GPU、Data、Wi-Fi 与历史里程碑文档
docs/HANDOFF-2026-12-22.md      当前成功基线与 Data 冻结规则
docs/WIFI-PORT.md               Wi-Fi 四阶段修复方案
board.toml                      Muyu / SM8635 板级配置
porting.toml                    设备目录适配记录
build-inputs/                   内核、GPU、8 GiB seed 候选、日志与构建证据
firmware/                       12 月 13 日历史镜像及当前成功镜像证据
source/                         UniXNU-muyu 全部分支与标签的 git bundle
stock/                          原厂 boot / vendor_boot / recovery / dtbo
tools/                          Windows platform-tools 与上机文档
SHA256SUMS / SHA256SUMS.txt     Git 文件全量 SHA-256 清单
```

### 当前成功镜像（未纳入仓库）

| 镜像 | 大小 | SHA-256 | 说明 |
| --- | --- | --- | --- |
| `cycle-gm171-coherent-noautoreset.img` | 130,985,984 | `748bb0510c4b742db9cde54a05f3e455a09718e00e4728da0b8b6a01423b9a3f` | 保留在本地工作区，不进入 Git 或 Release；临时 `fastboot boot` |

### 12 月 13 日历史镜像

以下文件保留在 `firmware/`，仅用于历史对照，不是当前基线：

| 镜像 | SHA-256 | 历史用途 |
| --- | --- | --- |
| `m6f-touch-frame-24A446.img` | `22a168fb50f9f2181d0a7f04d17dfe24a0d7b072a9acce99bd2cf7dfb1e7c22a` | M6-F 触摸请求级追踪 |
| `smp-s0-stages-24A446.img` | `56f1020d196909094b1f716f7c450e9c882bbcbaccd0d7cc8e2ba79c05080bcf` | P0-A 单核采样 |
| `m6e-baseline-24A446.img` | `1e3fcbd02b5fad5fa88208a2b18817e3b0319edd9553cbe8755591d8970836c9` | 早期锁屏基线 |

---

## 文档索引

| 文档 | 内容 |
| --- | --- |
| `docs/HANDOFF-2026-12-22.md` | **当前入口**：成功镜像、精确启动命令、8 GiB Data 审计和冻结规则 |
| `docs/WIFI-PORT.md` | **下一步**：Wi-Fi 的 PMU/PCIe、MHI/QMI/QRTR、Ath12kWifi 和系统网络四阶段方案 |
| `docs/HANDOFF-2026-12-21.md` | 独立驱动 CI、原生链接审计修复 |
| `docs/HANDOFF-2026-12-20.md` | macOS 重建修复、链接兼容和参考仓库对照 |
| `docs/HANDOFF-2026-12-19.md` | Adreno 735 Uke 对齐、coherent 修复与桌面进入过程 |
| `docs/HANDOFF-USERDATA-8G.md` | 12 月 21 日 8 GiB Data 生成与安装记录（历史，已被 12 月 22 日冻结基线取代） |
| `docs/NATIVE-METAL-A735.md` | NativeMetal / AIR worker 与 A735 状态 |
| `docs/GPU-UKE-ALIGNMENT.md` | GPU 与 Uke 对齐记录 |
| `docs/HANDOFF-2026-12-13.md` | 12 月 13 日 M6-F 触摸追踪快照 |
| `docs/HANDOFF-2026-12-08.md` | 首次进入锁屏 |
| `docs/HANDOFF-2026-12-07.md` | 首次苹果 Logo 上屏 |
| `docs/IPADOS17-ARCHIVE.md` | iPadOS 17 历史线说明 |
| `docs/AGENTS.md` | 源码工作区约束 |

---

## 源码快照与构建输入

`source/UniXNU-muyu-all-branches.bundle` 已更新为本轮源码快照，大小为 3,354,359 字节，
包含 9 个分支、1 个历史 tag 和 bundle HEAD，共 11 个 refs。当前 bundle HEAD 与主线
`gpu-gm171-m6e-port` 均为：

```text
55ac972bef56c9e6ce7fcf6e3ecc6d1408408b08
```

还原和分支说明见 `source/RESTORE.md`。GPU 包、AIR addon、owner trust、内核报告、日志、
源码归档及 8 GiB Data 审计位于 `build-inputs/gm171-20261219/` 和
`build-inputs/userdata-8g/`。

构建输入清单及历史说明见 `build-inputs/BUILD-INPUTS.md`。Windows 上机步骤见
`tools/WINDOWS-FLASH.md`，其中 12 月 22 日更新说明优先于旧的 M6-F 采样段落。

---

## 校验

`SHA256SUMS` 和 `SHA256SUMS.txt` 覆盖仓库中所有纳入版本控制的普通文件，不包含 `.git`，
也不包含未纳入仓库的 130,985,984 字节成功镜像。该镜像哈希单独记录在本 README、交接文档和
证据 JSON 中。

每次启动本地成功镜像前应核对：

```text
748bb0510c4b742db9cde54a05f3e455a09718e00e4728da0b8b6a01423b9a3f
```

---

## 贡献者

- [Echo76945](https://github.com/Echo76945)：仓库维护与 27 线移植推进
- [yehua123-oos](https://github.com/yehua123-oos)：UniXNU / Muyu 基础移植、GPU 源分支与参考包贡献

---

## 未包含

- 设备 `userdata` 备份：不存在；格式化或重建会破坏当前已进入桌面的 iPadOS 环境。
- 完整 IPSW（约 11.6 GB）：未上传；构建资料在 `build-inputs/`。
- `UNIXNU_UNIQUE_CHIP_ID`、`MUYU_DATA_SEED_PASSPHRASE`、设备锁屏密码。
- 未验证的 Wi-Fi 固件组合或 `data-reset=1` 安装镜像。

本仓库中的 Apple、Qualcomm 和小米二进制仅用于个人设备移植研究，版权归各自权利人所有，
不构成再分发授权；仓库不提供任何形式的担保。
