# Muyu M2 证据

判定时间：2026-11-28 21:10（Asia/Shanghai）

## 结论

**M2 PASS。** macOS hosted runner 在固定 source、device、workflow 和工具链上完成了
payload 构建。同一 run 的 kernel 构建与结构校验也再次通过，`Build userdata` 按
`steps=kernel payload` 正确标记为 `skipped`。

这不是真机启动验证，也不代表 runtime qualification、APFS 挂载、用户态、显示、
触摸或 GPU/UI 行为已通过。M2 只证明 payload 构建链在固定输入上可重复完成。

## 运行

| 项目 | 值 |
| --- | --- |
| Run | `46145728284` |
| URL | <https://github.com/Echo76945/UniXNU-muyu/actions/runs/46145728284> |
| Attempt | `1` |
| 结果 | `completed / success` |
| Workflow | `Echo76945/UniXNU-muyu/.github/workflows/muyu-macos.yml` |
| Workflow commit | `22bce0f03ef8581dd5cc57140d8b77058b8a9375` |
| Source repository / ref | `Echo76945/UniXNU@5fb27f3eece0512210eecfea18c551600db8e5b3` |
| Device repository / ref | `Echo76945/UniXNU-muyu@54f13e4ad6f8febf6d503ac3f6f21ecd773a80fb` |
| Data seed run / source | `46009161786` / `cef5de7b8e1135bbbde3d0070f08a0c425f6d640` |
| Defconfig | `muyu-userland_defconfig` |
| OS profile | `ipados-27.0.1-24A446` |
| Runner | `macos-26-intel` |
| Xcode | `26.6` |
| 实际步骤 | `kernel payload` |
| 耗时 | 约 23 分钟 |

关键步骤均为 `success`：

- `Check the inputs`
- `Prepare inputs`
- `Build kernel`
- `Verify the prelinked kernel`
- `Configure payload toolchain`
- `Build payload`
- `Collect the text logs`
- `Upload the build logs`
- `Summary`
- `Remove proprietary inputs`

`Build userdata` 为 `skipped`，符合本次 `steps=kernel payload` 的预期。

## Kernel 证据

同一 run 的 `kernel-verification.log` 记录：

| 字段 | 值 |
| --- | --- |
| Kernel 字节数 | `95780864` |
| Kernel SHA-256 | `0495108fcd0c4af889ee9eefd53ac2bf3fa81d7cede24bcecf49f928c7810235` |
| CPU type | `0x0100000c` |
| CPU subtype | `0xc0000002` |
| File type | `12` |
| Fileset entry | `com.apple.kernel` |
| Entry is arm64e | `yes` |
| Split info | `version=2` |
| Split info bytes | `1460008` |

## Payload 证据

- `Build payload` 实际执行并成功，不是跳过。
- `payload-patch.log` 记录 panic screen 补丁成功：
  `patched kernel.macho: no reset probe, panic screen (0xabb bytes ...)`。
- `payload-seal.log` 记录 source corecrypto POST integrity 已填充：
  `Source kernel POST integrity field populated; runtime selftests are still required`。
- Runner 输出 `payload.img` 为 FAT 镜像，大小 `94 MiB`。
- payload 中仍保留普通 `--trust-cache` 路径；`owner_trust_cache=false`。
- 本轮没有上传 kernel、payload、userdata、boot image 或 Apple 派生输入。

## 失败与修复

首个 payload Run `46143355578` 在 `Build payload` 失败。最早的真实错误为：

```text
FileNotFoundError: [Errno 2] No such file or directory:
'/opt/homebrew/opt/llvm/bin/llvm-nm'
```

原因是 Intel macOS runner 的 Homebrew 前缀为 `/usr/local`，而脚本硬编码了
Apple Silicon 的 `/opt/homebrew`。

修复提交：

`Echo76945/UniXNU-muyu@22bce0f03ef8581dd5cc57140d8b77058b8a9375`
（`fix(ci): expose llvm tools to payload builds`）

修复内容：

- payload 前动态执行 `brew --prefix llvm` 与 `brew --prefix lld`。
- 将两个 `bin` 目录写入 `GITHUB_PATH`。
- 检查 `llvm-nm`、`llvm-objcopy`、`llvm-size`、`llvm-readelf`、`ld.lld`。
- 修复步骤位于已通过的 kernel 构建之后，不改变 kernel 路径。

## 归档

本地证据目录：

```text
artifacts/m2-run-46145728284/
```

| 文件 | 用途 | SHA-256 |
| --- | --- | --- |
| `artifacts.json` | GitHub artifact API 快照 | `57f34daa7bd0a59a9dd18986263890361d9f1949ef6e93ab8b83241c63981503` |
| `job.log` | 完整 raw job log | `9dafb888c33c7161d1c44c314d59ed5ba162764ed393a7239e62c83dfd07ae79` |
| `jobs.json` | GitHub job/step API 快照 | `fe56e11bdc0d941e5961e52351124493cddb24fe976ed0d9183530e4028d3f02` |
| `run.json` | GitHub run API 快照 | `a5f7664b421901f1213562501702ee6c86142d204bb7b8c14c443f735a1f8b70` |
| `unixnu-muyu-logs-1.zip` | workflow 上传的脱敏日志 artifact | `030cfa007673f7f53222b05895ab4ffe5c723a1dacf7024f70bf6051284e66ac` |
| `logs/kernel-verification.log` | 同 run 内核结构校验 | `e7a742718f34df435d9db06e4659be805c15103c6b7e6df89a37c1332a30964c` |
| `logs/payload-patch.log` | panic screen 补丁摘要 | `16a6fbe96f160416295ef3258de79433e523ea93897a836cc1d433a9b941d9cd` |
| `logs/payload-seal.log` | source corecrypto POST integrity 摘要 | `8fe350155cd462688076c139c81d0f34679c197b2a7b97ab990de7ffef0aebee` |
| `SHA256SUMS.txt` | 目录内全部原始证据文件的校验清单 | `f8705dabf82e96bea485d44c4aeb676958297066876b40179819b7886595e36c` |

GitHub artifact：

- ID：`15263979149`
- Name：`unixnu-muyu-logs-1`
- 大小：`99318` bytes
- 过期时间：`2026-12-05T13:02:22Z`
- 本地 ZIP 已保留，不依赖 artifact 到期后再次获取。

失败 Run `46143355578` 的 raw log 和报告保留在：

```text
artifacts/m2-run-46143355578/
```

## 边界

- 没有执行刷机、擦除、恢复、格式化或任何设备写入。
- 没有真机启动、panic、APFS、用户态、显示、触摸或 GPU/UI 证据。
- M2 PASS 不能推导出 M3 PASS；`Build userdata` 仍需在单独的 run 中实际执行。
