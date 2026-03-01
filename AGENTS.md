# AGENTS.md - Agent Coding Guidelines for voice2txt

## Project Overview

Voice2Txt is a Python-based speech-to-text tool using OpenAI Whisper. It supports local audio/video files and online video links (YouTube, Bilibili) for transcription.

## Project Structure

```
voice2txt/
├── main.py          # Main entry point (Whisper)
├── mainv1.0.py      # WhisperX version (requires GPU)
├── url4audio.py     # URL audio extraction module
├── env.sh           # Environment activation script
├── downloads/       # Downloaded audio files
└── README.md        # Project documentation
```

---

## Build & Run Commands

### Environment Setup
```bash
conda create -n voice2txt python=3.10
conda activate voice2txt
pip install openai-whisper yt-dlp
pip install ffmpeg-python  # optional
```

### Running the Application
```bash
# Activate environment
source env.sh  # or: conda activate voice2txt

# Transcription from local file (English)
python main.py -f audio.mp3

# Transcription from local file (Chinese)
python main.py -f video.mp4 --zh

# Transcription from URL (YouTube/Bilibili)
python main.py -u https://www.youtube.com/watch?v=VIDEO_ID
python main.py -u https://www.bilibili.com/video/BVxxxxx --zh

# Run with WhisperX (GPU required)
python mainv1.0.py
```

### Testing
- **No formal test suite exists** - Manual testing required
- Test transcription with small audio files first
- Verify Chinese/English language flags work correctly

### Linting & Type Checking
```bash
# Install linting tools
pip install ruff flake8 mypy

# Run ruff linter
ruff check .

# Run ruff with auto-fix
ruff check --fix .

# Run mypy type checker
mypy .

# Run flake8
flake8 .
```

### Dependency Management
```bash
# Export current dependencies
pip freeze > requirements.txt

# Install from requirements
pip install -r requirements.txt
```

---

## Code Style Guidelines

### Import Organization
Group imports in the following order, with blank lines between groups:
1. Standard library imports
2. Third-party imports
3. Local application imports

```python
# ✅ Correct
import os
import time
import subprocess

import whisper
import yt_dlp

from url4audio import extract_audio
```

### Formatting
- **Indentation**: 4 spaces (no tabs)
- **Line length**: Maximum 100 characters
- **Blank lines**: Two blank lines between top-level definitions
- **Trailing whitespace**: Never include

### Type Hints
- **Use type hints** for function parameters and return values
- Use `Optional[X]` instead of `X | None`
- Use `List`, `Dict`, `Tuple` from `typing` module

```python
# ✅ Good
def transcribe_audio(
    input_audio_path: str,
    output_text_path: str,
    language: Optional[str] = None
) -> None:
    ...

# ❌ Bad - no type hints
def transcribe_audio(input_audio_path, output_text_path, language):
```

### Naming Conventions
- **Variables/functions**: `snake_case` (e.g., `input_path`, `convert_to_wav`)
- **Constants**: `UPPER_SNAKE_CASE` (e.g., `VIDEO_EXTENSIONS`)
- **Classes**: `PascalCase` (e.g., `AudioConverter`)
- **Modules**: `snake_case` (e.g., `url4audio.py`)

### Error Handling
- Use specific exception types rather than bare `except`
- Include informative error messages
- Log errors before re-raising when appropriate

```python
# ✅ Good
try:
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
except yt_dlp.utils.DownloadError as e:
    print(f"Failed to download: {e}")
    raise

# ❌ Bad - bare except
try:
    ...
except:
    print("Error")
```

### Function Design
- Keep functions focused and small (ideally < 50 lines)
- Use descriptive names that indicate purpose
- Add docstrings for public functions
- Prefer explicit returns (avoid implicit returns at function end)

### Constants
- Define magic numbers as named constants
- Group related constants in a class or module level

```python
# ✅ Good
VIDEO_EXTENSIONS = {".mp4", ".mkv", ".avi", ".mov", ".flv", ".wmv", ".webm"}

def is_video_file(file_path: str) -> bool:
    ext = os.path.splitext(file_path)[1].lower()
    return ext in VIDEO_EXTENSIONS
```

### CLI Argument Parsing
- Use `argparse` for CLI tools
- Use mutually exclusive groups for alternative inputs
- Provide help text for all arguments

```python
parser = argparse.ArgumentParser(description="Audio transcriber")
group = parser.add_mutually_exclusive_group(required=True)
group.add_argument("-f", "--file", type=str, help="input local file")
group.add_argument("-u", "--url", type=str, help="input video/audio url")
parser.add_argument("-z", "--zh", action="store_true", help="use Chinese language model")
```

### Subprocess Calls
- Always use `check=True` for commands that must succeed
- Consider using `subprocess.run()` over `subprocess.call()`

```python
# ✅ Good - captures output, checks return code
result = subprocess.run(
    ["ffmpeg", "-i", input_path, output_path],
    check=True,
    capture_output=True,
    text=True
)
```

### File Operations
- Use context managers (`with` statement)
- Always specify encoding for text files

```python
# ✅ Good
with open(output_text_path, "w", encoding="utf-8") as f:
    f.write(text)
```

### Code to Avoid
- Avoid commented-out code (remove or document why)
- Avoid using `print()` for debugging (use logging)
- Avoid global variables where possible
- Avoid mutable default arguments

---

## Development Workflow

1. **Create a feature branch**: `git checkout -b feature/your-feature`
2. **Make changes** following the style guidelines
3. **Run linter**: `ruff check .`
4. **Test manually** with sample audio/video files
5. **Commit with descriptive message**: `git commit -m "Add feature description"`

---

## Notes

- First run downloads Whisper model (~150MB for base model)
- Video files are converted to WAV, temporary files auto-delete
- Downloaded audio saved to `./downloads/` directory
- Proxy settings in `env.sh` may need adjustment for your network
