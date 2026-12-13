# Muyu M3 证据

判定时间：2026-11-29 12:54（Asia/Shanghai）

## 结论

**M3 PASS。** macOS hosted runner 在固定 source、device、workflow、Data seed 和工具链上
完成了 kernel、userdata 与 payload 的完整构建链。整次 run 为
`completed / success`，没有失败或跳过的核心构建步骤。

这不是真机启动验证，也不代表 UEFI、APFS/SystemCryptex 挂载、用户态、显示、触摸或
GPU/UI 已通过。M3 只证明固定输入可以在 GitHub Actions 上生成 userdata 镜像，并继续
完成 payload 构建。

## 运行

| 项目 | 值 |
| --- | --- |
| Run | `46157886626` |
| URL | <https://github.com/Echo76945/UniXNU-muyu/actions/runs/46157886626> |
| Attempt | `1` |
| 结果 | `completed / success` |
| Workflow | `Echo76945/UniXNU-muyu/.github/workflows/muyu-macos.yml` |
| Workflow commit | `a97f5eae4b1bf015fef155214e88204781b287ee` |
| Source repository / ref | `Echo76945/UniXNU@5fb27f3eece0512210eecfea18c551600db8e5b3` |
| Device repository / ref | `Echo76945/UniXNU-muyu@54f13e4ad6f8febf6d503ac3f6f21ecd773a80fb` |
| Data seed run / head | `46151641920` / `f6bd4007ecb2abe63640959869b10786c0e6dc4e` |
| Defconfig | `muyu-userland_defconfig` |
| OS profile | `ipados-27.0.1-24A446` |
| Runner | `macos-26-intel` |
| Xcode | `26.6` |
| 实际步骤 | `kernel userdata payload` |
| 开始时间 | `2026-11-28T15:04:08Z` |
| 完成时间 | `2026-11-28T15:48:42Z` |
| 耗时 | 约 44 分 34 秒 |

关键步骤均为 `success`：

- `Check the inputs`
- `Install host tools`
- `Prepare inputs`
- `Build kernel`
- `Verify the prelinked kernel`
- `Build userdata`
- `Configure payload toolchain`
- `Build payload`
- `Collect the text logs`
- `Upload the build logs`
- `Summary`
- `Remove proprietary inputs`

## Data seed 证据

Runner 在 `Prepare inputs` 中读取设备仓 Run `46151641920` 的加密 artifact，解密后按
固定 packed SHA-256 校验：

```text
EXPECTED_DATA_SEED_SHA256=99dca1bf0c0a96251156f9b11532bf1263845e7903ebf168416c03133c66b66b
/Users/runner/work/_temp/muyu-data-seed/muyu-data-200g.generated.dbr: OK
```

直接日志位置：

```text
artifacts/m3-run-46157886626/raw-logs/0_build.txt
  约第 862 行：expected SHA-256
  约第 866 行：decrypted seed: OK
```

对应 provenance：

| 字段 | 值 |
| --- | --- |
| Packed bytes | `1499264` |
| Packed SHA-256 | `99dca1bf0c0a96251156f9b11532bf1263845e7903ebf168416c03133c66b66b` |
| Logical bytes | `214748364800` |
| Logical size | `200.0 GiB` |
| Extents | `6` |
| Volume superblocks | `9` |
| Data volume UUID | `58B481F8-4243-4430-BF60-DDD1638D4C6E` |
| APFS container UUID | `2C9A77BB-445F-4262-A616-EA9D38F00E43` |
| `skip_setup` | `true` |
| `production_storage_qualified` | `false` |
| `device_boot_verified` | `false` |

这个 seed 是从 24A446 OS 镜像生成的首装候选，不是 Muyu 设备历史 Data 容器，也不含
已恢复的用户数据。Data seed 的完整归档位于
`artifacts/data-seed-run-46151641920/`。

## Kernel 证据

Run 生成的 `kernel.macho`：

| 字段 | 值 |
| --- | --- |
| Kernel 字节数 | `95780864` |
| Kernel SHA-256 | `e15c338adc965853efb0233c748e7b65fad9d695e984be1a543f47feccd9eba4` |
| CPU type | `0x0100000c` |
| CPU subtype | `0xc0000002` |
| File type | `12` |
| Fileset entry | `com.apple.kernel` |
| Entry is arm64e | `yes` |
| Split info | `version=2` |
| Split info bytes | `1460008` |

直接证据文件：

```text
artifacts/m3-run-46157886626/extracted/unixnu-muyu-logs-1/kernel-verification.log
```

## Userdata 证据

`Build userdata` 实际执行并成功。raw job log 直接记录：

| 字段 | 值 |
| --- | --- |
| Userdata image bytes | `15631122432` |
| Userdata image size | `14.56 GiB` |
| Userdata partition bytes | `241617055744` |
| OS image bytes | `9613344768` |
| OS image SHA-256 | `8a12cdad43f8f0d33dadcf01a800a560222baf40c05f71374c460ba57ba3a739` |
| SystemOS bytes | `6016729088` |
| SystemOS SHA-256 | `d5b4873d35c85f96eaafaa31c59602b485afe33b5067eff1af67ba31204cdb4a` |
| 输出路径 | `.../userdata/userdata-root.img` |

直接日志位置：

```text
artifacts/m3-run-46157886626/raw-logs/0_build.txt
  约第 1457 行：image and partition sizes
  约第 1460 行：OS size and SHA-256
  约第 1461 行：SystemOS size and SHA-256
  约第 1462 行：userdata-root.img path
```

固定源码提交中的 `scripts/unixnu/userdata.py` 会在记录镜像输出路径之前写入
`userdata-root.json`，随后返回。由于 workflow 的 `Build userdata` 步骤成功结束，可据
源码控制流推断该 JSON 已生成；但公开日志没有打印 JSON 内容，构建产物也没有上传，
因此本轮没有独立归档或复核 `userdata-root.json`。镜像本身同样没有上传或本地归档。

## Payload 证据

- `Configure payload toolchain` 实际执行并成功。
- `Build payload` 实际执行并成功。
- Runner 直接输出 `payload.img` 路径和 `94 MiB` 大小；固定源码
  `scripts/unixnu/payload.py` 使用 `mformat -F` 与 `mcopy` 写卷，因此“FAT 镜像”是
  源码控制流推断，不是本机对镜像的独立文件系统探测。
- `payload-patch.log` 记录 panic screen 与 no-reset 补丁成功。
- `payload-seal.log` 记录 source corecrypto POST integrity 已填充。
- 日志直接显示传入普通 `--trust-cache`。固定源码在未传
  `--owner-trust-cache` 时选择该普通路径，因此 `owner_trust_cache=false` 属于源码
  分支推断，不是日志直接打印的字段。
- source corecrypto 的 runtime selftests 仍需真机执行，M3 没有运行它们。

## 失败与修复

### 首次 M3 Run

Run `46147814363` 的 `Build userdata` 失败。最早阻塞是 Intel runner 缺少 `ipsw` 工具。
设备提交 `06b0073` 安装并核验官方 `blacktop/ipsw v3.1.742` 后，输入阶段通过。

### 仅 Summary 失败

Run `46154225910` 已实际完成 kernel、userdata 和 payload 全部构建步骤，Data seed
SHA-256 校验也成功。整次 run 只因 `Summary` 中的
`xcodebuild -version | head -n 1` 触发 broken pipe 而失败。

修复提交：

`Echo76945/UniXNU-muyu@a97f5eae4b1bf015fef155214e88204781b287ee`
（`fix(ci): avoid xcodebuild broken pipe in summary`）

修复移除该管道。最终 Run `46157886626` 使用此提交，在 `Summary` 和
`Remove proprietary inputs` 均成功。

## 归档

本地证据目录：

```text
artifacts/m3-run-46157886626/
```

关键文件：

| 文件 | 用途 | SHA-256 |
| --- | --- | --- |
| `artifacts.json` | GitHub artifact API 快照 | `bc8fc977c95b1db8a3a7b65f44375843532c7ac83a690a2511dba54901214dd7` |
| `jobs.json` | GitHub job/step API 快照 | `cf92ae7eefe2c55d0f8d6a217596c5c0a75cafac63759ce2e80f1bc21407aaab` |
| `run.json` | GitHub run API 快照 | `0667c4888a32df8b4fba854230cc3987e6e96cfd1e0bd587b4cc04544b7b0362` |
| `raw-logs/0_build.txt` | 完整 raw job log | `58b41610a7d87933619a7aa2d8853990e554757d88d2f40ba1e8f3b52da3f352` |
| `raw-logs/build/system.txt` | runner 分配记录 | `1b017596524ab474fa86b50884132553081aa4ea8f2ac1ee2c657c87f4f2ec95` |
| `run-logs.zip` | GitHub raw logs ZIP | `fc0257e989827e93b4c4007f0bd520e9ff65926e31f75d58d3154945cbe4a9fb` |
| `extracted/unixnu-muyu-logs-1/kernel-verification.log` | kernel 结构校验 | `0cf84b8d430b17ec03029eecd2f340a64706d85507c87b8dfa802f030206d813` |
| `extracted/unixnu-muyu-logs-1/payload-patch.log` | payload 补丁摘要 | `16a6fbe96f160416295ef3258de79433e523ea93897a836cc1d433a9b941d9cd` |
| `extracted/unixnu-muyu-logs-1/payload-seal.log` | source corecrypto POST integrity 摘要 | `8fe350155cd462688076c139c81d0f34679c197b2a7b97ab990de7ffef0aebee` |
| `unixnu-muyu-logs-1.zip` | workflow 上传的脱敏日志 artifact | `7202c9002d3d49a70cb8e21a1478559ece4f904e5342df9bac1b043a74c29044` |
| `status-snapshot.json` | 2026-11-29 最终状态快照 | `a34a4b02cbb2cc6387de7e848765dff868fc9df29e189902ac1cd5c6266d230c` |
| `status-snapshot-in-progress-2026-11-28T234321+0800.json` | 保留的进行中历史快照 | `05e940f6f3912e95eb20826e3dbe0de43ebbba3fd690d2fa767565b487b704fe` |
| `SHA256SUMS.txt` | 目录内 30 个原始证据文件的校验清单 | `fa37282f423084c6e34cd9f7c2b078e5af72a0d76ca3bc340f35c802acb5dadf` |

GitHub artifact：

- ID：`15269636887`
- Name：`unixnu-muyu-logs-1`
- 大小：`99032` bytes
- 过期时间：`2026-12-05T15:47:59Z`
- 本地 ZIP 已保留，不依赖 artifact 到期后再次获取。

失败 Run 的日志和 API 快照保留在：

```text
artifacts/m3-run-46147814363/
artifacts/m3-run-46154225910/
```

## 边界

- 没有执行刷机、擦除、恢复、格式化或任何设备写入。
- 没有上传或归档 kernel、payload、userdata 或 boot image。
- 没有真机 UEFI、XNU、APFS/SystemCryptex、用户态、显示、触摸或 GPU/UI 证据。
- M3 PASS 不能推导出 M4 PASS；M4 仍需要设备、已生成并验证的 UEFI FD、
  匹配的 stock `vendor_boot`、完整恢复链和与设备地区/版本一致的原厂包。
