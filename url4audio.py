import yt_dlp

def extract_audio(url, output_path='./downloads', format='mp3'):
    """
    下载指定视频链接的音频文件。

    :param url: 视频的 URL (Bilibili 或 YouTube)。
    :param output_path: 音频保存的目录。
    :param format: 提取的音频格式 (例如 'mp3', 'm4a', 'flac', 'wav')。
    """
    ydl_opts = {
        'format': 'bestaudio/best',      # 选择最佳音频流
        'postprocessors': [{             # 后处理器：将音频流转换为指定格式
            'key': 'FFmpegExtractAudio',
            'preferredcodec': format,    # 优先使用的音频编码
            'preferredquality': '192',   # 音频质量，例如 192kbps
        }],
        'outtmpl': f'{output_path}/%(title)s.%(ext)s', # 文件命名模板
        'noplaylist': True,              # 不下载整个播放列表，只下载单个视频
        'proxy': None                    # 如果需要，可以在这里设置代理
    }
    filename=None
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info).replace(info['ext'], format)
            print(f"✅ 音频提取完成，文件保存为: {filename}")
    except Exception as e:
        print(f"❌ 提取音频时发生错误: {e}")
    
    return filename

# --- 示例用法 ---

if __name__ == "__main__":

    # YouTube 视频链接
    # youtube_url = 'https://www.youtube.com/watch?v=dQw4w9WgXcQ' # 请替换为你自己的链接

    # Bilibili 视频链接
    bilibili_url = 'https://www.bilibili.com/video/BV1c8yPBsE8y/?vd_source=3b18c507ca4a2b7659c43b556a90edc8' # 请替换为你自己的链接

    # 提取音频 (保存为 mp3)
    # extract_audio(youtube_url, format='mp3')
    extract_audio(bilibili_url, format='mp3')

    print("请替换上面的示例 URL 为您想下载的视频链接，并取消注释调用行。")