# 蝶月

[下载成片 movie.mp4](https://github.com/byxhouhou/dieyue/raw/refs/heads/main/movie.mp4) · [查看分镜总览](thumb.jpg) · [下载混音 mix.wav](https://github.com/byxhouhou/dieyue/raw/refs/heads/main/mix.wav)

短片时长 40 秒，共 1,200 帧。画面为 1920 × 1080、30 fps，采用 H.264 编码，音轨为 48 kHz AAC 立体声。

## 项目文件

| 文件 | 内容 |
| --- | --- |
| `movie.mp4` | 最终成片，可直接下载播放 |
| `thumb.jpg` | 制作时生成的分镜预览 |
| `A.png` 至 `M.png`、`T.png` | 分镜素材与片尾画面 |
| `score.wav`、`mix.wav` | 初版配乐与最终混音 |
| `score.py`、`fx.py`、`mix.py` | 音乐、音效与混音脚本 |
| `edit.py`、`movie.py`、`finish.py` | 镜头编排与两版导出脚本 |
| `glwin.py`、`rendergl.py`、`*.glsl`、`bits.vert` | Windows OpenGL 渲染与着色器 |
| `check.py`、`verify.py` | MP4 结构检查与时长校验 |

制作环境使用 Windows、OpenGL 4.3、Python、NumPy、Pillow 和 FFmpeg。脚本保留了制作时的本机路径。播放成片无需安装这些工具。

片头画面已包含在成片中。`rendergl.py` 引用的片头原图 `Z` 位于制作电脑的下载目录，未收录在本项目中。

## 成片校验

首版 `movie.mp4` 共 73,778,878 字节，SHA-256 校验值为

```text
d482769e4e8587d060f06013cebc45dd7796cebc0f2dc8b9600809e9c57ede3b
```
