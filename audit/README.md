# v1.1 复核记录

在同一台 Windows 电脑上将本次上传所用的全部 154 个本地分片放入单独目录，用下列命令重组成 19 个 ZIP，并解压到新的目录。已逐项核对分片、ZIP 及 1,532 个项目文件的 SHA-256。另含 SHA256SUMS.txt 本身，共 1,533 个文件。还原结果见 [restore.txt](restore.txt)。

```
python restore.py ./restored --parts-dir ./parts
blender -b --factory-startup --python-exit-code 1 -P inspect_delivery.py -- ./restored/BB-0556
```

六份镜头工程的输出目录都是项目内相对路径。展台刚体缓存已烘焙并嵌入工程。两条 1,440 帧剪辑时间线均含 6 条画面和 2 条声音，引用文件均可读。程序输出见 [reopen.json](reopen.json)。这是同机异盘测试，另一台电脑可用相同命令复核。

## 可编辑性与复现

用 Blender 4.5.3 LTS 从源场景重渲每镜第 1、120、240 帧。与正式 PNG 对照时转为 8 位 RGB，18 帧的最大单通道差为 2。另在 SH040 的内存副本修改书帖间距和封面颜色，重渲两次并重烘焙展台。可运行以下命令复做，输出目录请与原图目录分开。

```
blender -b --factory-startup --python-exit-code 1 -P reproduce.py -- ./restored/BB-0556 ./recheck
```

[重渲逐帧数据](../BB-0556/08_preview/Reproduction/comparison.csv) · [编辑前后对照](../BB-0556/08_preview/Reproduction/README.md) · [全部成片检查](../BB-0556/08_preview/MediaCheck.json)
