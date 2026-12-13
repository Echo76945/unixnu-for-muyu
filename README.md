# unixnu-for-muyu

在 **小米平板 7 Pro**（代号 `muyu`，Qualcomm SM8635 / 骁龙 8s Gen 3，Adreno 735）上运行
**UniXNU + iPadOS 27.0.1（24A446）** 的进度仓库。本仓库只跟踪 **27 线**；内容是一份可直接交接的快照：
进度文档、可 `fastboot boot` 的固件、可复现的构建输入、原厂回退镜像。

> **当前一句话**：系统已经能进锁屏，触摸事件也已进入 Backboard 队列；但"上滑 → 画面响应"
> 仍有 **5–7 秒延迟**，第一次上滑偶尔完全无效。为定位这条延迟构建的 M6-F 请求级追踪镜像
> 已于 2026-12-13 13:50:36 临时启动成功，**实机观察结果尚未记录**——这是当前第一优先级。

本仓库同时发布 **UniXNU 设备目录**所需的适配记录：`board.toml`（板级身份 `muyu` / `SM8635` /
`ipados-27.0.1-24A446`）与 `porting.toml`（13 个部分的适配记录，证据条目钉在源码仓库的固定 revision
`9c7c3a6`）。它让 <https://unixnu.com> 的小米 Pad 7 Pro 区以本仓库为来源；内核与可构建的板级配置仍在
`Echo76945/UniXNU-muyu`，本仓库只放产物、构建输入与文档。

---

## 状态（2026-12-13）

| 阶段 | 状态 | 证据 |
| --- | --- | --- |
| M1 内核构建（macOS CI） | ✅ 2026-11-28 | CI 46138496641 |
| M2 payload 组包 | ✅ 2026-11-28 | CI 46145728284 |
| M3 kernel + userdata + payload 全链 | ✅ 2026-11-29 | CI 46157886626 |
| M4 UEFI 出画面 | ✅ 2026-11-30 | Project Silicium 实机画面 |
| M5 苹果 Logo 上屏 | ✅ 2026-12-07 | `docs/HANDOFF-2026-12-07.md` §9 |
| M5 首次进锁屏 | ✅ 2026-12-08 | CI 48056792670，日期/时间 + "Press home to unlock" |
| M6 触摸事件进入 Backboard | ✅ 2026-12-09/10 | digitizer → HID → 队列全链路 |
| M6-D/E 触摸延迟拆解 | 🟡 2026-12-11 | 抬指→下次 validate 最长 **5893 ms**；验证→拷贝 566–688 ms；swap timeouts=0 |
| M6-F 请求级关联追踪 | 🟡 已构建、已启动，**观察未做** | 镜像 `22a168fb…`；CI 49068986562；13:50:36 boot OK |
| P0-A 单核启动确定性 | 🟡 **2/5** | STAGES-01/03 有效，STAGES-04 流程不符不计 |
| GPU（Adreno 735 / `Adreno740`、`AdrenoMetal`） | ⬜ 未开始 | 仍是 GOP legacy CPU 逐帧拷贝 |
| 热/电源（thermal、DVFS、watchdog） | ⬜ 未实现 | 无 thermal zone、无 DVFS、`wdt=-1` |

**上游对齐**：UniXNU 官方核心落后 **1152** 个提交、领先 **29** 个（2026-12-13 对表）。

### 当前卡点：5–7 秒触摸延迟

- HID 提交与 SPI 读取正常（`hid ok 301/301`），事件确实进 Backboard（`enq/drop = 301/0`）。
- **队列丢弃不是必要条件**：CONTROL-03 全程 `drop=0`，松手后仍约 5 秒才跳页。
- `swap timeouts = 0`；延迟主要落在"抬起手指 → 下一次 validate"的空档（最大 5.9 s），
  而不是单帧拷贝（566–688 ms）。
- 第一次上滑偶发完全无效，可能与同一空档有关。

M6-F 镜像给"输入消费 → UI 转场 → 提交上屏"三段打上可对齐的时间戳
（`GESTURE id=` / `DISPLAY request=` / `relation=unconfirmed`）。
**在看到配对数据之前，不要盲调触摸参数、队列长度或 swap 超时。**

---

## 仓库内容

```
README.md                  ← 本文件
docs/                      ← 全部交接文档（40 份）+ photos/（10 张实机照片）
firmware/                  ← 3 个 fastboot boot 镜像 + evidence/（内核、验证报告、fastboot 日志）
build-inputs/              ← kernelcache、trust bundle、GPU 固件、seal 脚本
stock/                     ← 原厂 boot/vendor_boot/recovery/dtbo（Global OS3.0.4.0）
tools/                     ← platform-tools（adb/fastboot）+ Windows 上机说明
source/                    ← 设备仓库全部分支/标签的 git bundle + 还原说明
SHA256SUMS.txt             ← 全量校验和（逐文件复核）
```

### 固件

| 镜像 | 大小 | SHA-256 | 用途 |
| --- | --- | --- | --- |
| `firmware/m6f-touch-frame-24A446.img` | 104,767,488 | `22a168fb50f9f2181d0a7f04d17dfe24a0d7b072a9acce99bd2cf7dfb1e7c22a` | 当前：触摸请求级追踪 |
| `firmware/smp-s0-stages-24A446.img` | 104,767,488 | `56f1020d196909094b1f716f7c450e9c882bbcbaccd0d7cc8e2ba79c05080bcf` | P0-A 单核采样（2/5） |
| `firmware/m6e-baseline-24A446.img` | 104,767,488 | `1e3fcbd02b5fad5fa88208a2b18817e3b0319edd9553cbe8755591d8970836c9` | 已知能进锁屏的基线，回退/对照 |

三个都是 `fastboot boot` 用的完整 boot 镜像，**不要刷到分区**。

---

## 接手第一件事：完成 M6-F 观察

设备可能仍停在 13:50 那次启动的锁屏或诊断面板上，**先看设备，不要直接重启**。
若已关机，按 `tools/WINDOWS-FLASH.md` 用 `fastboot boot` 重新起一次（不写分区）。

采样流程：

1. 进锁屏后**静置 60 秒**，不碰屏幕。
2. 单击屏幕一次。
3. 之后每隔约 10 秒做一次"按住—上滑—松开"，共 **3 次**。
4. 全程录像，画面同时包含**手指、屏幕、面板诊断文字**，覆盖首触后约 **65 秒**。
5. 记录墙钟时间，以及从 `Booting OKAY` 起的秒数。

要读的面板：`MUYU TOUCH27`/延迟表（`GESTURE id`、`DISPLAY request`、阶段耗时）、
`MUYU S0 CPU`（A/B 核 online、`secondary=0/0`、CNTVCT）、`MUYU LATENCY`（Lift/Validate/Copy/Retire）。

判读：

- 三次上滑都能配对、能看出时间花在哪一段 → 成功，把录像和数值写进 `docs/HANDOFF-<日期>.md`。
- 仍只有 `relation=unconfirmed` → 追踪点没覆盖到真正的转场，补埋点，不要改行为参数。
- 发热 / panic / 黑屏 → 立即停，记录最后画面。

第二件事：用 `firmware/smp-s0-stages-24A446.img` 把 **P0-A 补到 5/5**
（判据见 `docs/SMP-S0-ACCEPTANCE.md`，还需 3 次有效采样）。

---

## 快速开始（Windows）

```powershell
git clone https://github.com/Echo76945/unixnu-for-muyu.git
cd unixnu-for-muyu
.\tools\platform-tools\fastboot devices

# 校验镜像
Get-FileHash .\firmware\m6f-touch-frame-24A446.img -Algorithm SHA256
# 期望 22A168FB50F9F2181D0A7F04D17DFE24A0D7B072A9ACCE99BD2CF7DFB1E7C22A

# 临时启动（不写任何分区）
.\tools\platform-tools\fastboot boot .\firmware\m6f-touch-frame-24A446.img
```

设备到锁屏约 **4–7 分钟**，属于已知现象。详细步骤、停止条件、禁止清单见
[`tools/WINDOWS-FLASH.md`](tools/WINDOWS-FLASH.md)。

---

## 构建

Windows 不能编 UniXNU 内核（缺 Xcode/lld）。当前流程是 **GitHub Actions + macOS**。

| 项 | 值 |
| --- | --- |
| CI 仓库 | `https://github.com/Echo76945/UniXNU-muyu`（私有） |
| 工作流 | `.github/workflows/muyu-macos.yml` |
| M6-F 代码提交 | `5068a49899d901b00728ced688a55a67b8c9f49b` |
| 工作流 pin | `15fc2c5c11238f432e734c90c3fe61355ab1f536` |
| UniXNU 核心 pin | `2c0b7ad6b07b9f64206991ee0647a29cb0ec7b0a` |
| GOP pin | `f3e29a2401cf1242b4e2eaf2b89ef2dd2fcacbaa` |
| secrets | `UNIXNU_UNIQUE_CHIP_ID`、`MUYU_DATA_SEED_PASSPHRASE` |

Dispatch（`ipsw_url` 必须留空）：

```json
{"defconfig":"muyu-logo_defconfig","steps":"kernel","xcode":"26.6",
 "runner":"macos-26-intel","ipsw_url":""}
```

产物是加密 artifact，解出 `kernel.macho` 后按
[`build-inputs/BUILD-INPUTS.md`](build-inputs/BUILD-INPUTS.md) 校验并组包。

---

## 文档索引（`docs/`）

| 文档 | 内容 |
| --- | --- |
| `HANDOFF-2026-12-13.md` | **最新**：M6-F 构建、哈希、13:50 启动、采样步骤 |
| `HANDOFF-2026-12-12.md` | P0-A 单核验收：2/5 明细、M6E 对照 |
| `HANDOFF-2026-12-11.md` | 触摸延迟拆解，5.9 s 空档第一次量化 |
| `HANDOFF-2026-12-08.md` | 首次进锁屏 |
| `HANDOFF-2026-12-07.md` | 首次苹果 Logo |
| `SMP-S0-ACCEPTANCE.md` | P0-A 判据与采样流程 |
| `TOUCH-PORT.md` | Novatek NT36532 触摸移植细节 |
| `GPU-PORT.md` / `THERMAL-PORT.md` | 显示加速与热管理规划（未实施） |
| `M1`–`M4-EVIDENCE.md`、`M5-*.md` | 各里程碑证据与 UEFI/BDS 阶段记录 |
| `IPADOS27-MIGRATION.md` | 27 线迁移记录 |
| `ABANDONED-CHANNELS.md` | 已否决的日志通道（别再重造） |
| `AGENTS.md` | 工作区强制规则（官方优先、构建、禁令） |
| `SOURCE-AUDIT.md`、`STAGE-STATUS.md` | 源码审计与阶段状态（历史） |

照片在 `docs/photos/`：P0-A 单核采样面板（01/03/04）、M6E 对照、S0 关闭对照。

---

## 注意与禁止

1. **只 `fastboot boot`**，不刷分区、不 `fastboot reboot`、不锁 bootloader。
2. **不要擦除 `userdata`**。iPadOS 根只存在于设备 userdata 上，**没有备份**；
   recovery 的 factory reset、`fastboot erase userdata`、系统里的"抹掉"都会让它永久消失。
3. `fastboot getvar` 必须重定向到文件，不接 `head`/`grep`（SIGPIPE 会卡死设备端 fastboot）。
4. 用墙充 5V/2A+，不要用电脑 USB 口充电。
5. 无 thermal / DVFS / watchdog，长时间测试必须间歇、有人看着。
6. 不要砍 `offline-legacy-*` / `offline-mobile-graphics-*`。
7. `board.toml` boot-args 上限 **1000 字节**。
8. 回原厂安卓会毁掉 iPadOS 根，见 [`stock/RESTORE.md`](stock/RESTORE.md)。

---

## 未包含

- **userdata 备份**：不存在；格式化即等于重装系统。
- **完整 IPSW**（11.6 GB）：未上传；内核构建只需 `build-inputs/kernelcache.decompressed`。
- **密钥/口令**：`UNIXNU_UNIQUE_CHIP_ID` 与 `MUYU_DATA_SEED_PASSPHRASE` 不在仓库中，需向机主索取。
- **设备锁屏密码**：同上。

## 说明

本仓库的二进制（Apple kernelcache、小米原厂镜像等）仅用于个人设备移植研究，
版权归各自权利人所有，不构成再分发授权。仓库不提供任何形式的担保。
