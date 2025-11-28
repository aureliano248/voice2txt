import whisper

def main(input_audio_path, output_text_path):
    # 加载模型
    model = whisper.load_model("base")
    
    # 转录
    result = model.transcribe(input_audio_path, language="en")
    
    # 获取识别文本
    text = result["text"]
    
    # 打印识别文本
    print("识别文本：", text)
    
    # 保存到文本文件
    with open(output_text_path, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"识别文本已保存到 {output_text_path}")

if __name__ == "__main__":
    # 这里举例传入参数，你可以根据需要改
    input_file = "ilya.wav"
    output_file = "ilya_transcription.txt"
    main(input_file, output_file)
