# Muyu full-Uke GPU A735 调试包（2026-12-19）

> **仓库快照说明（2026-12-22）**：本目录保存生成该 GPU 基线的内核报告、AIR addon、
> owner trust、设备日志、源码归档和元数据；`images/` 中的完整可启动镜像因超过 GitHub
> 普通文件限制，只通过 Release `snapshot-2026-12-22` 发布。当前唯一冻结镜像是
> `cycle-gm171-coherent-noautoreset.img`，SHA-256
> `748bb0510c4b742db9cde54a05f3e455a09718e00e4728da0b8b6a01423b9a3f`。
> 本文提到的 `cycle-gm171-coherent.img` 会武装自动复位 watchdog，不是当前交互基线；
> 任何后续镜像都必须保留当前成功镜像内的 `scratch-data.img`，且只能临时 `fastboot boot`。

## 结论

2026-12-19 在 Muyu（SM8635 / Adreno 735，serial `a20248f7`）上，Uke 对齐后的 GPU
和显示栈成功进入 SpringBoard/桌面；用户确认应用打开动画恢复、不再黑屏。

300 秒设备日志（`logs/gm171/msgbuf.txt`）：

- `panic: none`，运行 301 秒
- `NativeAdreno recovery`: **0**（缺少 coherent 参数的版本 300 秒内为 157–158 次）
- `owned cached coherent=1`
- `Lightweight corpse`: 0
- 仍有 4 条非致命的 `backboardd ... AGXDeviceUserClient` sandbox 拒绝，不影响桌面

黑屏根因：Uke board 通过 `unixnu-driver-args` 传入
`sheng-gpu-owned-coherent=1`，之前的 Muyu 镜像没有传这个参数。缺失时新的
Uke Adreno740 驱动反复 GPU fence 超时，UI 渲染为黑。加入后恢复循环消失。

## 镜像

| 文件 | 用途 | SHA256 |
| --- | --- | --- |
| `images/cycle-gm171-coherent.img` | 已做 300 秒设备测试的版本；带 `sheng-autoreset=300`，300 秒后自动回 fastboot | `614b8c6e32fa61d546760f574260e80a4d47733913e68c7c0e4472d25efcf858` |
| `images/cycle-gm171-coherent-noautoreset.img` | 同一 kernel/boot 参数，去掉 `sheng-autoreset`（不武装 watchdog、无自动复位），用于交互调试；2026-12-19 13:59 重测已启动到桌面并枚举为 iPad；当天较早一次启动曾停在约 26 秒，原因待查 | `748bb0510c4b742db9cde54a05f3e455a09718e00e4728da0b8b6a01423b9a3f` |
| `optional/uefi-composed.img` | postprocess 之前的 Uke/Muyu 打包底图；**不要直接启动**，用于重新注入启动参数/打包 | 见 `MANIFEST.sha256` |

内核 SHA256：`776c969e036f18cc8de45d05e897574708b3d18f39bf2f5146c3285468efe6c7`。
内核 macho 没有单独重复放入本包（它已嵌入 boot image）；`kernel/` 里有
`kernel.json`、`gop-build-report.json`、`muyu-logo-verification.json` 和
`kernel.map.json`，源码可从 `source/` 的归档重建。

## 必需环境

- Muyu / SM8635 / Adreno 735 设备，bootloader 已解锁。
- 不要把镜像刷到其它 SoC / 其它设备。
- 不要抹除/重置 Data；本包不包含设备 Data 分区或用户数据。
- 测试包内的镜像包含 AIR worker、owner trust cache 和 Muyu 触摸/背光/USB 驱动。

## 上机方式

按项目现有的 Muyu 上机流程运行（优先用项目的 `muyu-cycle.sh`，不要手工
`fastboot flash boot/recovery`）。例如，从已有 Muyu 工作区的 `reproduce/cycles`
目录，把 `<bundle>` 替换成本包路径：

```sh
cd <workspace>/reproduce/cycles
../muyu-cycle.sh \
  --image <bundle>/images/cycle-gm171-coherent.img \
  --autoreset 300 --tag colleague-gm171 --no-build --out .
```

`cycle-gm171-coherent.img` 会在 300 秒后自动回 fastboot 并回收日志；
`cycle-gm171-coherent-noautoreset.img` 用于停留在桌面交互调试，不武装
watchdog、没有自动复位，会一直在桌面（除非手动重启或内核自身异常）。

启动参数中必须保留：

```text
sheng-gpu-power=9 sheng-gpu-metal=2 sheng-gpu-addon=1 gpu-pool=1
sheng-gpu-owned-coherent=1 sheng-gpu-preempt=2 sheng-gpu-dcvs=1
sheng-fb-gpu=1 sheng-fb-bgra=1 smp=1 armcpu-spi-ipi=1 usb=1
uke-aks-wrap=1 sheng-backlight=1 appsync=1 muyu-buttons=1
```

特别是 `sheng-gpu-owned-coherent=1` 不能省，否则会回到 GPU recovery 循环/黑屏。
最终菜单长度：xnu 978 字节，xnu-console 995 字节。`postprocess-log-boot.py`
默认 `--tag` 是 `m6f-log`，会额外写入 `sheng-build-tag=m6f-log` 导致菜单超过
1000 字节；重新打包时必须显式传 `--tag ''`。

## 根因与修复证据

- 黑屏镜像 `cycle-gm169-uke-full.img`（SHA `a245f681...`）和
  `cycle-gm170-preflight.img`（SHA `7bf4e433...`）日志里：
  300 秒 157–158 次 `NativeAdreno recovery`，`owned cached coherent=0`，UI 黑。
- 加入 `sheng-gpu-owned-coherent=1` 后：
  `NativeAdreno recovery=0`、`owned cached coherent=1`、桌面和应用动画恢复。
- 详细日志和原始命令见 `logs/gm171/`、`docs/HANDOFF-2026-12-19.md`。

## 组件/source pin

- 设备仓库提交：`4741be21bfe8a017335a471d489b83e3c3cb572a`
  （`gpu: align A735 stack with Uke and fix GPU coherency`）
- 内核构建使用的 core HEAD：`611c57624e4c04aef12bfba1f8212a2c79e516f1`
- Adreno740：`06c4c3a6fb54c528d3af46404232bd00719fdac4`
- GopFramebuffer：`2848d67262707487eabdfc2eca4a84da49348bd2`
- AdrenoMetal：`68c292a533f10e10342b73b18da6a78baa68b244`（Uke core 当前
  指定 `732ee4e8...`，但当前可达的 AdrenoMetal 仓库不含该对象）
- NativeMetal source：`6204e70`；AIR worker/addon 和 trust 的 SHA 见
  `metadata/PINS.txt`
- Sm7675Platform kit：
  `reproduce/UniXNU/out/feeds/UniXNU-sm7675-common-e2a62518/kits/Sm7675Platform`

源码归档 `source/muyu-gpu-4741be21.tar.gz` 是设备仓库在该提交的快照，
不包含外部组件仓库；外部 pin 和完整构建命令见 `metadata/PINS.txt` 和
`docs/HANDOFF-2026-12-19.md`。

## 已知未完成/注意

- `gpu-pool=1` 已传入，但日志没有 `sheng gpu reserved pool`；outside-memory
  范围还未成功交给 `ml_reserve_gpu_pool`，私有 GPU pool 实际未启用。
- AdrenoMetal 的 Uke core pin `732ee4e8` 在当前可获取仓库中不存在，暂用
  `68c292a5`；mode 2 走 NativeMetal，不依赖它。
- Uke 的 `unixnu-driver-args` ADT fallback 还没移植；coherent 参数目前由菜单
  直接传入，而不是由 ADT property 提供。
- 仍有 4 条 `backboardd ... AGXDeviceUserClient` sandbox 拒绝，但桌面和动画
  正常；旧 Muyu 驱动的无条件 `NativeSandboxGrant` 适配还没加到当前 Uke 驱动。
- `platform-sleep` 按之前约定未启用；Uke BootWatchdogPolicy 的 Gunyah
  watchdog 部分没有移植。
- 2026-12-19 调试：`noautoreset` 镜像当天较早一次启动在约 26 秒、root mount
  前停止（无 panic），但同日 13:59 重测又能启动到桌面。因此没有证据证明启动
  依赖 `sheng-autoreset`；该 26 秒启动失败仍是待查的早期启动问题。
  UEFI/DarwinBoot 二进制不引用该参数，XNU 里只有 BootLog/BootReset 用它做
  调试复位和 Gunyah watchdog。
- 保留 `sheng-autoreset=43200` 的 12h 镜像也能启动，但运行约 54 分钟后进入
  系统睡眠（`PMRD ... SleepWake/WillSleep`），随后被 Gunyah watchdog 复位回
  fastboot：`sheng-autoreset` 会武装 watchdog ping 线程，睡眠时 ping 停止，
  60 秒后 watchdog 超时。12h 镜像已从本包移除；交互调试请用不武装 watchdog 的
  `noautoreset` 版本。`sheng-autoreset` 本来只用于自动复位测试，不应作为普通
  启动依赖。

## 包内容

```text
images/    工作镜像和交互调试镜像
optional/  uefi-composed 预处理底图
logs/gm171/  300 秒设备日志、msgbuf、header、slots
kernel/      kernel.json、GOP build report、验证报告、kernel.map.json
addon/       AIR worker addon 和 owner trust
metadata/    boot 参数 JSON、组件 pin
docs/        交接文档和 NativeMetal 状态
source/      设备仓库提交的源码快照
```

校验所有文件：在包根目录执行 `shasum -a 256 -c MANIFEST.sha256`。
