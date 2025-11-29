from url4audio import extract_audio

import subprocess
import whisper
import os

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
    
    with open(output_text_path, "w", encoding="utf-8") as f:
        for segment in result.get("segments", []):
            start = segment["start"]
            end = segment["end"]
            text = segment["text"].strip()
            line = f"[{start:.2f}s - {end:.2f}s] {text}\n"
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

if __name__ == "__main__":

    # url="https://www.youtube.com/watch?v=t2Qf28fAQNY"
    url='''
        https://www.youtube.com/watch?v=Nq-Faw_ENEQ
    '''
    input_file = extract_audio(url)


    # input_file = "造游戏.mp4"
    main(input_file, language="en")
