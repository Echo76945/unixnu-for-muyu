# 源码还原说明（`source/`）

`UniXNU-muyu-all-branches.bundle` 是**设备仓库 `UniXNU-muyu`** 的完整历史快照
（23 个 refs，`git bundle verify` 通过，5,484,059 字节）。包含全部分支、标签与 worktree HEAD；
不含 UniXNU 官方核心仓库、CI 产物和 `out/` 构建目录。

## 1. 还原

```bash
git clone source/UniXNU-muyu-all-branches.bundle UniXNU-muyu
cd UniXNU-muyu

git branch -a
git log --oneline -3

# 当前主线（M6-F 触摸请求追踪）
git checkout m6f-touch-frame        # a8b396a
```

分支一览：

| 分支 | 提交 | 内容 |
| --- | --- | --- |
| `m6f-touch-frame` | `a8b396a` | 当前主线：M6-F 请求级追踪 |
| `main` | `7c206ed` | 主工作树 |
| `muyu-ipados27` | `9c7c3a6` | 12-12 的 S0 / P0-A 文档 |
| `smp-s0-observe` | `47d7953` | 12-12 单核观察 |
| `m6e-lift-timeline` | `655a878` | 12-11 延迟拆解 |
| `m6d-swap-timing` | `fe939d8` | swap 时序 |
| `m5-fv-config-check` | `2df8d43` | M5 配置检查 |
| tag `smp-s0-base-m6e-48787710953` | `41d39be` | M6E 基线代码 |

bundle 的 `HEAD` 指向 `a8b396a`；clone 后若停在 detached HEAD，执行 `git switch m6f-touch-frame`。

## 2. 与 CI 的对应关系

| 项 | 提交 |
| --- | --- |
| M6-F 设备代码 | `5068a49899d901b00728ced688a55a67b8c9f49b` |
| 工作流 `muyu-macos.yml` | `15fc2c5c11238f432e734c90c3fe61355ab1f536` |
| UniXNU 核心（官方仓库） | `2c0b7ad6b07b9f64206991ee0647a29cb0ec7b0a` |
| GOP 组件 | `f3e29a2401cf1242b4e2eaf2b89ef2dd2fcacbaa` |

CI 仓库是私有的 `https://github.com/Echo76945/UniXNU-muyu`，重跑需要仓库权限。

## 3. 还需要什么

1. **UniXNU 官方核心**：<https://github.com/UniXNU/UniXNU>，checkout 到 `2c0b7ad`。
   组包用的 `seal-source-crypto-kernel.py` 已放在 `build-inputs/scripts/`。
2. **GitHub secrets**：`UNIXNU_UNIQUE_CHIP_ID`、`MUYU_DATA_SEED_PASSPHRASE`（向机主索取）。
3. **内核缓存**：`build-inputs/kernelcache.decompressed` 已足够，不必下载 11.6 GB IPSW。

## 4. 注意

- 仓库里的 `fw/`、`artifacts/`、`out/` 都不在 Git 历史中，所以 bundle 只有 5.5 MB。
- 上机镜像以 `firmware/` 的三个为准，不要用历史分支里的旧产物覆盖设备状态。
- 改驱动/机制前先在官方文档与仓库查是否已有实现（规范名：`ShengUfs`、`GopFramebuffer`、
  `Adreno740`、`AdrenoMetal`、`ShengNovatekTouch` 等）。
