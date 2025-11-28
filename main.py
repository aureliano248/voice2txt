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

def transcribe_audio(input_audio_path, output_text_path, language):
    model = whisper.load_model("base")
    result = model.transcribe(input_audio_path, language=language)
    text = result["text"]
    print("识别文本：", text)
    with open(output_text_path, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"识别文本已保存到 {output_text_path}")

def main(input_path, output_text_path, language):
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
    input_file = "应届生地狱开局，35岁被疯抢.mp4"  # 可改成音频文件也可
    output_file = "应届生地狱开局，35岁被疯抢.txt"
    main(input_file, output_file, language="zh")
