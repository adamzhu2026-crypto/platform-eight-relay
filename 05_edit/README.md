# 分镜与后期

剪辑直接在 Blender 时间轴中绑定 4 台相机，分镜见 shotlist.csv。无外部后期制作工程。encode.py 用 Python 标准库调用 FFmpeg 7.1，从 04_render 按次序编码成片并生成分镜预览。每段 180 帧，首中尾选择镜内第 1、90、180 帧。match 为中帧原始副本。重建命令见 README.md。
