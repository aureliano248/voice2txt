"""
diarize.py - 带说话人分离的语音转文字工具

使用 WhisperX + pyannote.audio 实现:
  1. 语音转文字 (faster-whisper)
  2. 时间戳对齐 (wav2vec2)
  3. 说话人分离 (pyannote speaker-diarization-3.1)

首次使用前需要:
  1. 在 https://huggingface.co/pyannote/speaker-diarization-3.1 接受用户协议
  2. 在 https://huggingface.co/pyannote/segmentation-3.0 接受用户协议
  3. 获取 HuggingFace Access Token: https://huggingface.co/settings/tokens
  4. 通过 --hf-token 参数传入，或设置环境变量 HF_TOKEN

用法示例:
  python diarize.py -f interview.mp3 --hf-token hf_xxxx
  python diarize.py -f interview.mp3 --hf-token hf_xxxx --zh --num-speakers 2
  python diarize.py -u https://www.youtube.com/watch?v=xxx --hf-token hf_xxxx
"""

import os
import sys
import time
import argparse
import subprocess
from typing import Optional

import torch

# PyTorch 2.6 将 weights_only 默认值改为 True，导致 pyannote 模型无法加载。
# 这里 monkey-patch torch.load，强制恢复 weights_only=False 的行为。
_original_torch_load = torch.load

def _patched_torch_load(*args, **kwargs):
    kwargs["weights_only"] = False
    return _original_torch_load(*args, **kwargs)

torch.load = _patched_torch_load

import whisperx
import whisperx.diarize as diarize_module

from url4audio import extract_audio


# 支持的视频格式
VIDEO_EXTENSIONS = {".mp4", ".mkv", ".avi", ".mov", ".flv", ".wmv", ".webm"}

# 本地 faster-whisper 模型路径
LOCAL_WHISPER_MODEL = "/home/wfw/models/faster-whisper-large-v3"


def is_video_file(file_path: str) -> bool:
    ext = os.path.splitext(file_path)[1].lower()
    return ext in VIDEO_EXTENSIONS


def convert_to_wav(input_path: str, output_path: str) -> None:
    """将视频或非 WAV 音频转换为 WAV 格式供 WhisperX 处理。"""
    command = [
        "ffmpeg", "-y",
        "-i", input_path,
        "-vn",
        "-acodec", "pcm_s16le",
        "-ar", "16000",
        "-ac", "1",
        output_path,
    ]
    print(f"[转换] {input_path} -> {output_path}")
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"[转换] ffmpeg 错误:\n{result.stderr[-1000:]}")
        raise subprocess.CalledProcessError(result.returncode, command)
    print("[转换] 完成")


def format_time(seconds: float) -> str:
    """将秒数格式化为 HH:MM:SS。"""
    return time.strftime("%H:%M:%S", time.gmtime(seconds))


def save_transcript(result: dict, output_path: str) -> None:
    """将带说话人标签的转写结果保存为文本文件。"""
    lines = []
    current_speaker = None

    for seg in result.get("segments", []):
        speaker = seg.get("speaker", "UNKNOWN")
        start = format_time(seg["start"])
        end = format_time(seg["end"])
        text = seg["text"].strip()

        # 说话人切换时打印分隔
        if speaker != current_speaker:
            current_speaker = speaker
            lines.append(f"\n[{speaker}]")

        line = f"  [{start} - {end}] {text}"
        lines.append(line)

    content = "\n".join(lines).strip() + "\n"

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(content)

    print(f"\n[保存] 转写结果已保存到: {output_path}")


def transcribe_with_diarization(
    audio_path: str,
    output_path: str,
    language: Optional[str] = None,
    hf_token: Optional[str] = None,
    num_speakers: Optional[int] = None,
    min_speakers: Optional[int] = None,
    max_speakers: Optional[int] = None,
    device: str = "cuda",
    compute_type: str = "float16",
) -> None:
    """
    执行完整的转写 + 对齐 + 说话人分离流程。

    Args:
        audio_path:    输入音频文件路径
        output_path:   输出文本文件路径
        language:      语言代码，如 "zh"、"en"；None 则自动检测
        hf_token:      HuggingFace Access Token（用于下载 pyannote 模型）
        num_speakers:  已知说话人数量（可选，提高准确性）
        min_speakers:  最少说话人数（可选）
        max_speakers:  最多说话人数（可选）
        device:        推理设备，"cuda" 或 "cpu"
        compute_type:  计算精度，GPU 推荐 "float16"，CPU 用 "int8"
    """

    # ── 步骤 1: 加载 Whisper 模型并转写 ─────────────────────────────────
    print(f"\n[步骤 1/4] 加载 Whisper 模型: {LOCAL_WHISPER_MODEL}")
    model = whisperx.load_model(
        LOCAL_WHISPER_MODEL,
        device=device,
        compute_type=compute_type,
        local_files_only=True,
    )

    print(f"[步骤 1/4] 转写中: {audio_path}")
    audio = whisperx.load_audio(audio_path)
    transcribe_kwargs = {}
    if language:
        transcribe_kwargs["language"] = language
    result = model.transcribe(audio, **transcribe_kwargs)

    detected_language = result.get("language", language or "en")
    print(f"[步骤 1/4] 检测到语言: {detected_language}，共 {len(result['segments'])} 段")

    # 释放 GPU 显存
    del model
    if device == "cuda":
        torch.cuda.empty_cache()

    # ── 步骤 2: 时间戳对齐 ───────────────────────────────────────────────
    print(f"\n[步骤 2/4] 加载对齐模型（语言: {detected_language}）")
    try:
        align_model, align_metadata = whisperx.load_align_model(
            language_code=detected_language,
            device=device,
        )
        print("[步骤 2/4] 对齐中...")
        result = whisperx.align(
            result["segments"],
            align_model,
            align_metadata,
            audio,
            device,
            return_char_alignments=False,
        )
        del align_model
        if device == "cuda":
            torch.cuda.empty_cache()
        print("[步骤 2/4] 对齐完成")
    except ValueError as e:
        print(f"[步骤 2/4] 警告: 无法加载对齐模型（{e}），跳过对齐步骤")

    # ── 步骤 3: 说话人分离 ───────────────────────────────────────────────
    print("\n[步骤 3/4] 加载说话人分离模型（pyannote/speaker-diarization-3.1）")
    if not hf_token:
        print(
            "  警告: 未提供 HuggingFace Token。\n"
            "  首次运行需要 token 才能下载 pyannote 模型。\n"
            "  请访问 https://huggingface.co/settings/tokens 获取 token，\n"
            "  并通过 --hf-token 参数传入，或设置环境变量 HF_TOKEN。"
        )

    diarize_pipeline = diarize_module.DiarizationPipeline(
        use_auth_token=hf_token,
        device=device,
    )

    print("[步骤 3/4] 说话人分离中...")
    diarize_segments = diarize_pipeline(
        audio,
        num_speakers=num_speakers,
        min_speakers=min_speakers,
        max_speakers=max_speakers,
    )
    print(f"[步骤 3/4] 说话人分离完成，识别到说话人: "
          f"{diarize_segments['speaker'].unique().tolist()}")

    # ── 步骤 4: 将说话人标签分配到转写片段 ──────────────────────────────
    print("\n[步骤 4/4] 合并转写与说话人标签...")
    result = diarize_module.assign_word_speakers(diarize_segments, result)

    # ── 输出结果 ─────────────────────────────────────────────────────────
    print("\n========== 转写结果预览 ==========")
    current_speaker = None
    for seg in result.get("segments", []):
        speaker = seg.get("speaker", "UNKNOWN")
        start = format_time(seg["start"])
        end = format_time(seg["end"])
        text = seg["text"].strip()
        if speaker != current_speaker:
            current_speaker = speaker
            print(f"\n[{speaker}]")
        print(f"  [{start} - {end}] {text}")

    save_transcript(result, output_path)


def main(
    input_path: str,
    output_path: Optional[str],
    language: Optional[str],
    hf_token: Optional[str],
    num_speakers: Optional[int],
    min_speakers: Optional[int],
    max_speakers: Optional[int],
) -> None:
    # 确定输出路径
    if output_path is None:
        base, _ = os.path.splitext(input_path)
        output_path = base + "_diarized.txt"

    # 确定设备和精度
    device = "cuda" if torch.cuda.is_available() else "cpu"
    compute_type = "float16" if device == "cuda" else "int8"
    print(f"[设备] 使用: {device.upper()}，计算精度: {compute_type}")

    # 视频转换
    temp_wav = None
    try:
        if is_video_file(input_path):
            temp_wav = "temp_diarize.wav"
            convert_to_wav(input_path, temp_wav)
            audio_path = temp_wav
        elif not input_path.endswith(".wav"):
            # 非 WAV 音频统一转为 WAV，确保采样率正确
            temp_wav = "temp_diarize.wav"
            convert_to_wav(input_path, temp_wav)
            audio_path = temp_wav
        else:
            audio_path = input_path

        transcribe_with_diarization(
            audio_path=audio_path,
            output_path=output_path,
            language=language,
            hf_token=hf_token,
            num_speakers=num_speakers,
            min_speakers=min_speakers,
            max_speakers=max_speakers,
            device=device,
            compute_type=compute_type,
        )
    finally:
        if temp_wav and os.path.exists(temp_wav):
            os.remove(temp_wav)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="带说话人分离的语音转文字工具（WhisperX + pyannote）",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )

    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument("-f", "--file", type=str, help="本地音频/视频文件路径")
    input_group.add_argument("-u", "--url", type=str, help="视频 URL（YouTube/Bilibili）")

    parser.add_argument(
        "--hf-token",
        type=str,
        default=os.environ.get("HF_TOKEN"),
        help="HuggingFace Access Token（也可通过环境变量 HF_TOKEN 设置）",
    )
    parser.add_argument(
        "--zh",
        action="store_true",
        help="强制使用中文模式（默认自动检测语言）",
    )
    parser.add_argument(
        "--lang",
        type=str,
        default=None,
        help="指定语言代码，如 en、zh、ja（覆盖 --zh）",
    )
    parser.add_argument(
        "--num-speakers",
        type=int,
        default=None,
        help="已知说话人数量（可选，提高分离准确性）",
    )
    parser.add_argument(
        "--min-speakers",
        type=int,
        default=None,
        help="最少说话人数量",
    )
    parser.add_argument(
        "--max-speakers",
        type=int,
        default=None,
        help="最多说话人数量",
    )
    parser.add_argument(
        "-o", "--output",
        type=str,
        default=None,
        help="输出文本文件路径（默认与输入同名，后缀改为 _diarized.txt）",
    )

    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()

    # 确定语言
    if args.lang:
        language: Optional[str] = args.lang
    elif args.zh:
        language = "zh"
    else:
        language = None  # 自动检测

    # 确定输入文件
    if args.file:
        input_file = args.file
        print(f"[输入] 本地文件: {input_file}")
    else:
        print(f"[输入] URL: {args.url}")
        input_file = extract_audio(args.url)
        if not input_file:
            print("错误: 音频下载失败")
            sys.exit(1)

    main(
        input_path=input_file,
        output_path=args.output,
        language=language,
        hf_token=args.hf_token,
        num_speakers=args.num_speakers,
        min_speakers=args.min_speakers,
        max_speakers=args.max_speakers,
    )
