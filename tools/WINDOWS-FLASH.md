# Windows 上机操作（只 `fastboot boot`，不写分区）

> **2026-12-22 更新：当前冻结基线是 Release
> [`snapshot-2026-12-22`](https://github.com/Echo76945/unixnu-for-muyu/releases/tag/snapshot-2026-12-22)
> 中的 `cycle-gm171-coherent-noautoreset.img`，SHA-256
> `748bb0510c4b742db9cde54a05f3e455a09718e00e4728da0b8b6a01423b9a3f`。
> 下面关于 M6-F 触摸追踪和旧镜像的内容是 12 月 13 日历史流程，不再代表当前基线。
> 当前启动只使用 `fastboot boot`，不修改或重建 Data，不使用 `data-reset=1` 或
> `sheng-autoreset`。精确命令和冻结规则见 `README.md` 与
> `docs/HANDOFF-2026-12-22.md`。**

适用：Windows 10/11 + USB 3 口 + 已解锁的 muyu。工具在 `tools/platform-tools/`。
本文件是本仓库唯一推荐的上机流程；不要凭记忆手敲 `fastboot flash`。

---

## 0. 先确认三件事

1. 设备电量 > 20%，旁边有**墙充**（不要用电脑 USB 口充）。
2. 设备当前是 fastboot 模式（屏幕显示 FASTBOOT 字样），或能进系统后用 `adb reboot bootloader`。
3. 镜像 SHA-256 与 `README.md` 一致：

```powershell
Get-FileHash .\firmware\m6f-touch-frame-24A446.img -Algorithm SHA256
# 期望 22A168FB50F9F2181D0A7F04D17DFE24A0D7B072A9ACCE99BD2CF7DFB1E7C22A
```

---

## 1. 看设备

```powershell
cd tools\platform-tools
.\fastboot devices
# 期望：8c0eb373    fastboot
```

看不到设备时：

- 设备已开机进系统：`.\adb devices` → `.\adb reboot bootloader`。
- 设备黑屏/卡住：长按电源键 10 秒以上强制关机，再按住 **电源 + 音量下** 进 fastboot。
- 仍看不到：换 USB 口/线；Windows 设备管理器里应出现 `Android Bootloader Interface`。

> **禁止** `fastboot getvar ... | head` / `| grep -m1`。管道提前关闭会让 fastboot 半途退出，
> 设备端 fastboot 服务会卡死，拔插 USB 也救不回。要看变量就重定向到文件：

```powershell
.\fastboot getvar all > $env:TEMP\fb.txt 2>&1
Select-String -Path $env:TEMP\fb.txt -Pattern 'current-slot|unlocked|battery-voltage|product'
```

期望：`current-slot: a`、`unlocked: yes`、`product: muyu`、`battery-voltage` > 3800 mV。

---

## 2. 临时启动（核心命令）

```powershell
.\fastboot boot ..\..\firmware\m6f-touch-frame-24A446.img
```

正常输出：

```
Sending 'boot.img' (102312 KB)          OKAY [  2.571s]
Booting                                 OKAY [  0.134s]
Finished. Total time: 2.705s
```

`fastboot boot` **不写任何分区**，重启即回原状。

### 启动后的时间预期

| 阶段 | 时间 |
| --- | --- |
| 苹果 Logo | 数十秒内出现 |
| 到锁屏 | **约 4–7 分钟**（偏慢是已知问题，不是失败） |
| 触摸响应 | 上滑后 5–7 秒才跳页（正在定位） |

15 分钟仍无锁屏 → 视为失败，记录最后画面，按 §4 收尾。

---

## 3. M6-F 采样

1. 到锁屏后**静置 60 秒**，不碰屏幕。
2. 单击屏幕一次。
3. 之后每隔约 10 秒做一次"按住—上滑—松开"，共 **3 次**。
4. 用另一台手机/相机录像，画面同时包含**手指、屏幕、诊断面板文字**，从首触前开始，
   覆盖首触后约 **65 秒**。
5. 记录：每次动作的墙钟时间；从 `Booting OKAY` 起算的秒数；面板关键行。

要读的面板：

- `MUYU TOUCH27` / 延迟表：`GESTURE id=`、`DISPLAY request=`、各阶段毫秒数。
- `relation=unconfirmed`：出现即表示请求与画面还没配上，需要补埋点，不要改行为参数。
- `MUYU S0 CPU`：A/B 核 online、`boot/cpu=0/0`、`ArmCpu/GIC=1/1`、`secondary=0/0`、CNTVCT。
- `MUYU LATENCY`：`Lift`/`Validate`/`Copy`/`Retire` 汇总。

结果写进 `docs/HANDOFF-<日期>.md`：时间、镜像哈希、每次动作、面板原文、录像文件名。

---

## 4. 收尾与回退

- 采样结束：长按电源键关机（**不要**用 `fastboot reboot`，历史上这条命令把设备搞到需要全量线刷）。
- 想回到"已知能进锁屏"的状态：`.\fastboot boot ..\..\firmware\m6e-baseline-24A446.img`（临时）。
- 想彻底回原厂安卓：先读 `stock/RESTORE.md`（会毁掉 iPadOS 根）。

### 设备卡住时的处理

1. 先等 30 秒，不要连续拔插。
2. 长按电源 10–20 秒强制关机。
3. 重新进 fastboot，`fastboot devices` 确认。
4. 仍无响应：换 USB 口/线/电脑；不要尝试 `fastboot flash` 任何东西。

---

## 5. 停止条件（任一出现就停）

- 机身明显发烫——本 port 无 thermal、无 DVFS、`wdt=-1`。
- 屏幕出现 panic/花屏/红屏，或长时间停在固件日志页。
- 15 分钟未到锁屏。
- 连续两次 `fastboot boot` 都失败。

停止后记录：最后画面照片、时间、镜像哈希、是否重启过；不要无人值守地让它跑。

---

## 6. 禁止清单

- ❌ `fastboot flash boot` / `flash vendor_boot` / `flash recovery` / `flash dtbo`
- ❌ `fastboot erase userdata` / `fastboot -w` / recovery 里 factory reset
- ❌ `fastboot flashing lock`
- ❌ `fastboot getvar ... | head` / `| grep -m1`
- ❌ 用电脑 USB 口长时间充电
- ❌ 没看哈希就 boot

---

## 7. 记录模板

```
时间：2026-__-__ __:__:__ +08
镜像：m6f-touch-frame-24A446.img  22a168fb…
串号：8c0eb373   slot a   电量：____ mV
boot：Sending OKAY _.___s / Booting OKAY _.___s
到锁屏：____ 秒（从 Booting OKAY 起算）
动作 1/2/3：墙钟 __:__:__ / __:__:__ / __:__:__
面板：GESTURE id=… DISPLAY request=… relation=…
延迟：Validate→Copy ___ ms，Copy→Retire ___ ms，Lift→next validate ___ ms
录像：____.mp4（__ 秒）
异常：无 / 发热 / panic / 黑屏
```
