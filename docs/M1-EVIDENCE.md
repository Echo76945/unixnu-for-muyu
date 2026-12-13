# Muyu M1 证据

判定时间：2026-11-28 20:10（Asia/Shanghai）

## 结论

**M1 PASS。** macOS hosted runner 已完成原生 arm64e XNU kernel 构建、fileset
prelink，并通过同一 run 的 `kernel.macho` 结构校验。

这不是设备启动验证，也不代表 runtime qualification。M1 只证明构建链在固定输入上
可重复完成。

## 运行

| 项目 | 值 |
| --- | --- |
| Run | `46138496641` |
| URL | <https://github.com/Echo76945/UniXNU-muyu/actions/runs/46138496641> |
| Attempt | `1` |
| 结果 | `completed / success` |
| Workflow | `Echo76945/UniXNU-muyu/.github/workflows/muyu-macos.yml` |
| Workflow commit | `d5f07a9a5514f2c20ef50769e41b8827b732d76f` |
| Source repository / ref | `Echo76945/UniXNU@5fb27f3eece0512210eecfea18c551600db8e5b3` |
| Device repository / ref | `Echo76945/UniXNU-muyu@54f13e4ad6f8febf6d503ac3f6f21ecd773a80fb` |
| Defconfig | `muyu-userland_defconfig` |
| OS profile | `ipados-27.0.1-24A446` |
| Runner | `macos-26-intel` |
| Xcode | `26.6` |
| 耗时 | 约 53 分钟 |

关键步骤均为 `success`：

- `Check the inputs`
- `Install host tools`
- `Report the runner toolchain`
- `Build kernel`
- `Verify the prelinked kernel`
- `Collect the text logs`
- `Upload the build logs`
- `Summary`
- `Remove proprietary inputs`

`Prepare inputs`、`Build userdata` 和 `Build payload` 按 `steps=kernel` 正确
标记为 `skipped`。

## Kernel 证据

同一 run 的 `kernel-verification.log` 记录：

| 字段 | 值 |
| --- | --- |
| Kernel 字节数 | `95780864` |
| Kernel SHA-256 | `1ae30afe2b1b28bc2e0b95da9f8ce5d31c7a832f5d48a70f19fb9dd6816ea91d` |
| Magic | `0xfeedfacf` |
| CPU type | `0x0100000c` |
| CPU subtype | `0xc0000002` |
| File type | `12` |
| Fileset entry | `com.apple.kernel` |
| Entry is arm64e | `yes` |
| Entry segment | `__TEXT_EXEC` |
| Split info | `version=2` |
| Split info bytes | `1460008` |

Patch series 顺序也与计划一致：

```text
arch:patches/xnu/series
soc:patches/xnu-12377/series
os:patches/xnu/series
device:patches/xnu-27/series
```

## 归档

本地证据目录：

```text
artifacts/m1-run-46138496641/
```

| 文件 | 用途 | SHA-256 |
| --- | --- | --- |
| `run.json` | GitHub run API 快照 | API 生成 |
| `jobs.json` | GitHub job/step API 快照 | API 生成 |
| `job-logs.txt` | 完整 raw job log | `85a207389903d4bef533462bd149d97b44c5825d716d61f74e334ff76490120c` |
| `unixnu-muyu-logs-1.zip` | workflow 上传的脱敏日志 artifact | `7ff1ce3f4cf307b47f2746cf8e178e93e5ada8dc68db49f66b35069aabe47c48` |
| `logs/kernel-verification.log` | 同 run 内核结构校验 | `4c54258b9568df5ec2d4882e36757d0cf7dfffc4d3b8939bb8b275d159a00dcd` |
| `logs/kernel.log` | 原生 kernel 构建日志 | `90a24c188bd11ca10a300cb0fb900b28f30dc8cb5b3953d7387992c40b9b2218` |
| `logs/prelink.log` | fileset prelink 摘要 | `88cd71402d50c46c939c22a81cee48ed3c15b1a03194847a6903488a2c18a2e6` |
| `SHA256SUMS.txt` | 目录内全部 22 个文件的校验清单 | `25603b8ecc29f499a6bc11750cef80fd2aba8b72f166ad1d2426e5bbed86a7eb` |

GitHub artifact：

- ID：`15262347273`
- Name：`unixnu-muyu-logs-1`
- 大小：`98108` bytes
- 过期时间：`2026-12-05T12:01:02Z`
- 本地 ZIP 已下载并保留，不依赖 artifact 到期后再次获取。

## 预期告警

`prelink.log` 中的以下内容不是本次失败：

- `unresolved closure references: 2` 对应 24A446 基线的两项允许缺失。
- `stubbed functions: 19` 是当前 prelink 策略的已知边界。
- `runtime qualification: pending` 明确表示尚未做运行验证。

来源策略见：

```text
UniXNU/scripts/policies/ipados-27.0.1-24A446/prelink-regression.json
```

该策略文件自身声明它只用于限制回归，不构成 runtime qualification。

`archive-12-build-fileset-release-reference.log` 中的第一次 linker 报错后，构建器
移除了 67 个不可用 forced exports 并重新链接，最终记录：

```text
RELEASE reference exit 0
reference .../fileset-reference/mach.release.bcm2837.unstripped.noctf
```

因此该重试是已恢复的参考构建步骤，不是最终链接失败。

## 边界

- 没有上传或保留官方 artifact 中的 `kernel.macho`，其 SHA-256 来自 runner 内的
  校验日志。
- 没有执行刷机、擦除、恢复、格式化或任何设备写入。
- 没有真机启动、panic、APFS、用户态、显示、触摸或 GPU/UI 证据。
- M2 仍需单独通过 payload 构建，不能由 M1 PASS 推导。
