# Public Global stock candidate

This directory is a reproducibility snapshot, not a device-matched recovery set.

- Repository: `https://github.com/ChkDumps/xiaomi_muyu_dump`
- Commit: `281a017dc7164d9215f228d9a9ed1d8cdcc3a71d`
- Region: Global
- Version: `OS3.0.4.0.WOYMIXM`
- Android: 16
- Build: `BP2A.250605.031.A3`
- Model: `24091RPADG`

Each split was checked with `git hash-object` against the fixed Git tree before
assembly. The split order was `aa`, `ab`, then `ac`. The common `ab` chunk is
identical in all three images.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `boot.img` | 100,663,296 | `b5a8f3759682b7c4e46896d02515b006a1d96f7eb55399502cd6dc0867635eb9` |
| `vendor_boot.img` | 100,663,296 | `f6ce090e98c5b9605e6206542de2cc1b266e57c0150711134a69ec38160eebf2` |
| `init_boot.img` | 8,388,608 | `a4295849ee303cfbb38be19989d360be32d4d790140fc7d72150ec3e3b89f5e1` |
| `recovery.img` | 104,857,600 | `50c0ab675263f8b8cea67c4a3d2e0cd2ea8698022bd55debbab2dab1ee82de8e` |
| `dtbo.img` | 20,971,520 | `3d71743e4569b4c4df2f8226b699d204205428c63448cce2ad98857dda921764` |

These SHA-256 values do not match the historical device prefixes recorded in
`manifests/inputs.json` (`bf68c1be`, `69f1e38c`, `c40dcb96`). The device region and
current HyperOS version must still be checked before choosing a recovery set.

`dtbs/` contains the four DTBs extracted from this candidate `vendor_boot.img`.
None matches the historical `muyu` hashes pinned for `fw/stock/dtb_3.dtb` or
`fw/dtb_04.dtb`, so they remain candidate-only files.
