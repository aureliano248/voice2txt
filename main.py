from url4audio import extract_audio

import time
import subprocess
import whisper
import os
import argparse
import sys

VIDEO_EXTENSIONS = {".mp4", ".mkv", ".avi", ".mov", ".flv", ".wmv", ".webm"}

def is_video_file(file_path):
    ext = os.path.splitext(file_path)[1].lower()
    return ext in VIDEO_EXTENSIONS

def convert_to_wav(input_video_path, output_wav_path):
    command = [
        "ffmpeg",
        "-y",  # 覆盖输出
        "-i", input_video_path,
        "-vn",
        "-acodec", "pcm_s16le",
        "-ar", "44100",
        "-ac", "2",
        output_wav_path
    ]
    print(f"正在将视频转换为 wav：{input_video_path} -> {output_wav_path}")
    subprocess.run(command, check=True)
    print("转换完成")

# def transcribe_audio(input_audio_path, output_text_path, language):
#     model = whisper.load_model("base")
#     result = model.transcribe(input_audio_path, language=language)
#     text = result["text"]
#     print("识别文本：", text)
#     with open(output_text_path, "w", encoding="utf-8") as f:
#         f.write(text)
#     print(f"识别文本已保存到 {output_text_path}")

def transcribe_audio(input_audio_path, output_text_path, language):
    model = whisper.load_model("base")
    result = model.transcribe(input_audio_path, language=language)
    print("识别结果如下:")
    with open(output_text_path, "w", encoding="utf-8") as f:
        for segment in result.get("segments", []):
            start = segment["start"]
            end = segment["end"]
            text = segment["text"].strip()
                # 转换成 00:00:00 格式
            start_str = time.strftime("%H:%M:%S", time.gmtime(start))
            end_str = time.strftime("%H:%M:%S", time.gmtime(end))

            # line = f"[{start:.2f}s - {end:.2f}s] {text}\n"
            
            line = f"[{start_str} - {end_str}] {text}\n"
            f.write(line)
            print(text, end=' ')  # 同时打印到控制台


def main(input_path, output_text_path=None, language="en"):
    if output_text_path is None:
    # 从右向左找到第一个点分割文件名，替换后缀为 .txt
        base, ext = os.path.splitext(input_path)
        output_text_path = base + ".txt"

    if is_video_file(input_path):
        wav_path = "temp.wav"
        try:
            convert_to_wav(input_path, wav_path)
            transcribe_audio(wav_path, output_text_path, language)
        finally:
            if os.path.exists(wav_path):
                os.remove(wav_path)
    else:
        transcribe_audio(input_path, output_text_path, language)

def parse_args():
    parser = argparse.ArgumentParser(description="Audio transcriber")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("-f", "--file", type=str, help="input local file")
    group.add_argument("-u", "--url", type=str, help="input video/audio url")

    parser.add_argument("-z", "--zh", action="store_true", help="use Chinese language model")
    return parser.parse_args()

if __name__ == "__main__":
    args = parse_args()

    # 设置语言
    language = "zh" if args.zh else "en"

    # 处理输入方式
    if args.file:
        input_file = args.file
        print(f"使用本地文件: {input_file}")
    elif args.url:
        url = args.url
        print(f"使用URL地址: {url}")
        input_file = extract_audio(url)  # 你已有的函数

    # 开始执行
    main(input_file, language=language)
