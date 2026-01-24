# Voice2Txt

一个基于 Whisper 的语音转文字工具，支持本地音频/视频文件和在线视频链接（YouTube、Bilibili）的转录。

## 功能特性

- 🎤 支持多种音频格式（WAV、MP3、M4A 等）
- 🎬 支持视频文件转录（自动提取音频）
- 🌐 支持从 URL 下载并转录（YouTube、Bilibili）
- 🌍 支持中英文转录
- ⏱️ 输出带时间戳的转录文本
- 🚀 使用 OpenAI Whisper 模型进行高精度转录

## 环境要求

- Python 3.8+
- FFmpeg（用于视频处理和音频转换）
- Conda（推荐）或 Python 虚拟环境

## 安装步骤

### 1. 创建 Conda 环境

```bash
conda create -n voice2txt python=3.10
conda activate voice2txt
```

### 2. 安装依赖

```bash
pip install openai-whisper
pip install yt-dlp
```

### 3. 安装 FFmpeg

**Linux/macOS:**
```bash
# Ubuntu/Debian
sudo apt-get install ffmpeg

# macOS
brew install ffmpeg
```

**Windows:**
- 从 [FFmpeg 官网](https://ffmpeg.org/download.html) 下载
- 解压并添加到系统 PATH

## 使用方法

### 转录本地文件

```bash
# 转录音频文件（英文）
python main.py -f audio.mp3

# 转录视频文件（中文）
python main.py -f video.mp4 --zh

# 转录音频文件（中文）
python main.py -f audio.wav --zh
```

### 转录在线视频

```bash
# 转录 YouTube 视频（英文）
python main.py -u https://www.youtube.com/watch?v=VIDEO_ID

# 转录 Bilibili 视频（中文）
python main.py -u https://www.bilibili.com/video/BVxxxxx --zh
```

## 参数说明

- `-f, --file`: 指定本地文件路径
- `-u, --url`: 指定视频/音频 URL
- `-z, --zh`: 使用中文语言模型（默认使用英文）

## 输出格式

转录结果会保存为 `.txt` 文件，格式如下：

```
[00:00:00 - 00:00:05] 这是第一段转录文本
[00:00:05 - 00:00:10] 这是第二段转录文本
...
```

## 项目结构

```
voice2txt/
├── main.py          # 主程序入口
├── mainv1.0.py      # 使用 WhisperX 的版本（需要 GPU）
├── url4audio.py     # URL 音频提取模块
├── env.sh           # 环境激活脚本
└── README.md        # 项目说明文档
```

## 注意事项

1. 首次运行时会自动下载 Whisper 模型（base 模型约 150MB）
2. 视频文件会先转换为 WAV 格式，转换后的临时文件会自动删除
3. 从 URL 下载的音频文件会保存在 `./downloads/` 目录
4. 转录大文件可能需要较长时间，请耐心等待

## 高级用法

### 使用 WhisperX（需要 GPU）

如果需要更快的转录速度和更高的准确度，可以使用 `mainv1.0.py`，它基于 WhisperX：

