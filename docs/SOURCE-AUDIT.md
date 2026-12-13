# 源码兼容性审计

审计日期：2026-11-27

本文件记录准备阶段发现的源码漂移。它不替代 macOS/Linux 上的真实构建，也不表示任何
配置已经在设备上验证。

## 固定版本

| 仓库 | 提交 |
| --- | --- |
| `UniXNU` | `e7bddb9a7eecdcf81f36da9fa38bd9d4d3f155c2` |
| `UniXNU-muyu` | `5e99d2b16421b469a9961ec872d74ab4466f97b8` |
| `UniXNU-sm7675-common` | `7f857a825a3c1f0882a50eaa824249c714d9679d` |
| `UniXNU` 中的 DarwinBoot 子模块 | `5243c68ec332a227fe3680cd5da6d5a0e127035c` |

`UniXNU/components.toml` 把 DarwinBoot 的兜底 revision 写成
`3c75734014cdab0acd9541e88057b7606ee7ae08`，但核心 `.gitmodules` 和实际子模块
checkout 都是 `5243c68...`。两者都没有设备文档引用的 `1598841` 提交。

## 未落实的板级开关

### `native_cpu_owner`

`UniXNU-muyu/board.toml` 在 `[payload]` 中设置了 `native_cpu_owner = true`，注释还声称
payload 步骤会调用 `scripts/patch-prelinked-personality.py`。

实际检查结果：

- 核心的 `scripts/unixnu/payload.py` 不读取 `native_cpu_owner`。
- 在核心的 Python、TOML、C/C++ 源码中搜索不到该键的消费点。
- `scripts/patch-prelinked-personality.py` 在核心和设备仓库中都不存在。
- 因此当前只能确认 TOML 可以解析，不能确认 AppleARMCPU personality 会被改名。

### `split_kernel`

设备仓库只在 `board.toml` 注释中声称 `split_kernel` 默认是 true，并声称 DarwinBoot
会重新拼装 `kernel.macho.0` / `kernel.macho.1`。

实际检查结果：

- 核心 payload 构建器始终把输入复制为 `Payloads/kernel.macho`。
- `unixnu.toml` 生成的启动项也始终引用 `Payloads/kernel.macho`。
- 核心中搜索不到 `split_kernel` 的实现。
- 公共 DarwinBoot 的两个候选 revision 都解析 MH_FILESET，但都没有 `.0/.1` 文件拼装
  路径。

因此 27 线所说的分片内核路径是历史工作区声明，不能视为当前公开源码已经具备的能力。

## 已核实存在的脚本

以下文件确实在当前核心仓库中，不属于缺失项：

- `UniXNU/scripts/seed-data-skip-setup.py`
- `UniXNU/scripts/bundle-ipsw-trust.py`

`seed-data-skip-setup.py` 只有传入 Data seed 并启用 `--skip-setup` 时才会被 payload
构建器调用。

## BootReset 来源

M1 Run `46013974505` 的首个真实输入缺口是设备包缺少 `package/BootReset.c`。该文件已从
公开仓库 `UniXNU/UniXNU-sheng@965460a9ac1715636c769634fd0d69f58b2bd0f9`
原样引入：

- Git blob：`5958b8d197d60aa4e3877cca68d645f7d84f13f4`
- SHA-256：`c5357752d7fff8c4f16ddcb22685df48e939b0d27184c439366c1cde78adc5a6`
- 同目录 `BootResetCore.h` 的 Git blob 为
  `12f477934debed0a6f90fe606dacd93573669f18`，也与上述上游提交逐字节一致。

Muyu 自身的触摸探针记录已在该设备上只读验证相同的 SPMI arbiter 窗口
`0xc400000/0xc440000/0xc500000/0xc42d000`、EE 0、SDAM `PPID 0x071` 和
reboot-reason cell `0x48`。这不代表 reset 写入已在 Muyu 上实机验证；M1-M3 仍只做构建，
任何设备写入继续禁止。

## DarwinBoot 补丁边界

`patches/muyu-board-darwinboot-path.patch` 同时完成两项工作：

1. 把作者本机的 `/Users/diannao/.../drivers/DarwinBoot` 绝对路径改成
   `{tree}/drivers/DarwinBoot`。
2. 把 `DarwinBoot` 加入 schema 2 的 `[components].include`。

第二项是必需的：核心的 `components.selected()` 只遍历板级 `include` 列表。该补丁已通过
固定设备提交上的 `git apply --check`，但尚未应用、构建或启动验证。

## 结论

Apple 输入、公开源码和构建配置可以继续准备；涉及 prelinked personality、DarwinBoot
分片内核和私有 UEFI 的部分仍是未闭合链路。任何“可直接刷写”或“设备已验证”的表述都
需要先解决这些漂移并在目标平板和 macOS/Linux 构建机上验证。
