# Muyu Wi-Fi 移植与修复方案

## 目标与当前缺口

目标是在 Xiaomi Pad 7 Pro（`muyu` / SM8635）的 UniXNU iPadOS 27 线上恢复可用的 Wi-Fi，
最终完成扫描、WPA2/PMF 关联、DHCP 和稳定数据收发。

当前缺口：

- `board.toml` 的 `[components] include` 没有 `Ath12kWifi`、`WifiProbe`、`WifiNet`
  或其他网络组件。
- `porting.toml` 的 `network` 区域仍是 `not-applicable`。
- 还没有 Muyu 的 WLAN PCIe/PMU/PDC、MHI/QMI/QRTR、固件加载和 Apple 网络栈绑定。
- 还没有 `/arm-io/wlan` 的 ADT 节点、MSI/SMMU 资源或可验证的 Wi-Fi 证据。

## 不可变基线

所有 Wi-Fi 实验都必须从 2026-12-22 成功镜像派生：

- 使用 `cycle-gm171-coherent-noautoreset.img` 的内核、payload、UEFI 和启动策略作为基线。
- `EFI/UniXNU/Payloads/scratch-data.img` 必须逐字节保持 SHA-256
  `88176027403c5c4f8a5f7bca8ddc81f38550e4908d656d756b2d739855375264`。
- 保留 `sheng-data-persist=2`，不增加 `data-reset=1` 或 `sheng-autoreset`。
- 只通过新的临时 `fastboot boot` 镜像验证，不写分区，不重建或格式化 Data。
- 每次上机前先核对镜像、seed 和启动参数，并保存构建报告与日志。

## 阶段 1：SM8635 平台资源

1. 从 Muyu 原厂 DTB、ACPI/UEFI 配置和厂商固件中提取 WLAN 所需的真实硬件参数。
2. 实现并核对 PMU/PDC、PCIe0/PHY、GPIO 复位与供电、SMMU、MSI/中断路由。
3. 先在独立诊断镜像中验证 PCIe 枚举、BAR 映射、链路训练和中断送达。
4. 通过判据：WLAN PCIe endpoint 稳定枚举，设备可见且无 SMMU fault、timeout 或复位循环。

## 阶段 2：MHI、QMI、QRTR 与固件

1. 实现或接回 MHI 环形队列、QMI 控制通道和 QRTR 传输。
2. 从 `linux-firmware` 获取并核对匹配 Muyu 的 `amss.bin`、`m3.bin` 和 BDF，
   记录版本、SHA-256 与来源；不要把机主私钥或口令写入仓库。
3. 在诊断镜像中启动 WLAN 固件并观察 MHI 状态、QRTR 节点和 WLAN 服务注册。
4. 通过判据：`amss.bin`/`m3.bin`/BDF 加载成功，QRTR 能看到 WLAN 服务，启动过程无超时。

## 阶段 3：Apple 网络栈接入

1. 在 `board.toml` 加入 `Ath12kWifi` 所需组件，在设备构建中加入 `WifiProbe` 与
   `WifiNet` 的构建和链接入口。
2. 补齐 `/arm-io/wlan` 的 ADT 节点、SMMU/MSI、固件路径和电源状态关系。
3. 接通驱动生命周期：上电、固件引导、通道初始化、扫描和中断处理。
4. 通过判据：IOService 中成功发布 WLAN 设备，`WifiProbe` 能看到扫描结果，
   关闭/恢复路径不 panic、不破坏 Data。

## 阶段 4：系统网络功能

1. 将驱动接到 Apple80211/`wifid` 所需接口，补全 supplicant 交互。
2. 依次验证扫描、WPA2 关联、PMF、DHCP 获取地址和持续数据收发。
3. 记录每个阶段的镜像、参数、日志与设备现象；失败时只回退到 12 月 22 日冻结基线。
4. 通过判据：扫描列表稳定、WPA2/PMF 网络可连接、DHCP 成功且短时流量测试稳定。

## 建议执行顺序

先完成阶段 1 的只读硬件调查和 PCIe 诊断，再实现 MHI/QMI/QRTR，最后才改
`board.toml` 的组件和 Apple 网络栈。每个阶段都使用单独命名的临时镜像和证据 JSON，
不要把这些实验与当前成功镜像混在一起。
