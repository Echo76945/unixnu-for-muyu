# 原厂回退（`stock/`）

本目录是 **小米平板 7 Pro Global 版 OS3.0.4.0.WOYMIXM** 的原厂分区镜像，
用于把设备恢复成原厂安卓。

> ## ⚠️ 回退是单向的
>
> iPadOS 的根文件系统**只存在于设备 userdata 上，没有备份**。
> 把 vendor_boot 换回原厂后，安卓无法识别 iPadOS 的 userdata，会停在开机/要求恢复出厂；
> 一旦 factory reset（或 `fastboot erase userdata`），**iPadOS 根永久消失**，
> 只能从 11.6 GB 的 IPSW 重建整个 root。

## 1. 镜像

| 文件 | 大小 | SHA-256 |
| --- | --- | --- |
| `boot.img` | 100,663,296 | `b5a8f3759682b7c4e46896d02515b006a1d96f7eb55399502cd6dc0867635eb9` |
| `vendor_boot.img` | 100,663,296 | `f6ce090e98c5b9605e6206542de2cc1b266e57c0150711134a69ec38160eebf2` |
| `recovery.img` | 104,857,600 | `50c0ab675263f8b8cea67c4a3d2e0cd2ea8698022bd55debbab2dab1ee82de8e` |
| `dtbo.img` | 20,971,520 | `3d71743e4569b4c4df2f8226b699d204205428c63448cce2ad98857dda921764` |

来源：`fw/stock/public-global-os3.0.4.0-woymixm/`，另见 `README-stock.md`。

## 2. 什么时候才该用

- 设备已经无法回到 UniXNU，且**确认放弃**当前 iPadOS 根；
- 或要把设备交还给日常安卓使用。

不要为了"清一下状态"就回退。日常实验失败用
`fastboot boot firmware/m6e-baseline-24A446.img` 即可。

## 3. 步骤（会毁掉 iPadOS 根，执行前二次确认）

```powershell
cd tools\platform-tools
.\fastboot devices

# 1) 回原厂引导（之后设备会尝试启动安卓，但 userdata 还是 iPadOS 的，起不来）
.\fastboot flash vendor_boot ..\..\stock\vendor_boot.img
.\fastboot flash boot        ..\..\stock\boot.img
.\fastboot flash dtbo        ..\..\stock\dtbo.img
.\fastboot flash recovery    ..\..\stock\recovery.img

# 2) 进 recovery（音量键选择），执行 Wipe data / factory reset
#    fastboot erase userdata 不会创建 f2fs，必须走 recovery 的格式化
```

格式化完成后设备才会以原厂状态启动。

## 4. 常见问题

| 现象 | 处理 |
| --- | --- |
| 刷回原厂后卡开机动画 | userdata 仍是 iPadOS 格式，进 recovery 做 factory reset |
| recovery 也进不去 | 重新 `fastboot flash recovery recovery.img`，再 `fastboot boot recovery.img` |
| 想回 UniXNU | 需要重新准备 userdata 根（从 IPSW 重建）；本仓库不含 userdata 备份 |
| 想保留 iPadOS 根再回安卓 | 做不到（userdata 格式冲突），只能二选一 |
