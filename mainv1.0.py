import whisperx

import torch
import omegaconf.listconfig
import omegaconf.base
omegaconf.nodes
import omegaconf
import typing
import collections
import numpy
import datetime
import torch.nn
import torch.torch_version
import pyannote.audio.core.model
import pyannote.audio.core.task

torch.serialization.add_safe_globals([
    # pyannote
    pyannote.audio.core.model.Introspection,
    pyannote.audio.core.task.Specifications,
    pyannote.audio.core.task.Problem,
    pyannote.audio.core.task.Resolution,
    pyannote.audio.core.task.Scope,

    # Python 内建类型
    list,
    dict,
    tuple,
    set,
    frozenset,
    int,
    float,
    str,
    bool,
    bytes,
    complex,

    # collections 模块
    collections.defaultdict,
    collections.OrderedDict,
    collections.Counter,
    collections.deque,

    # omegaconf 相关
    omegaconf.listconfig.ListConfig,
    omegaconf.base.ContainerMetadata,
    omegaconf.base.Metadata,
    # 删除了 omegaconf.nodes.AnyNode 和 ScalarNode
    omegaconf.DictConfig,
    omegaconf.ListConfig,
    omegaconf.nodes.AnyNode,

    # typing
    typing.Any,
    typing.Union,
    typing.Optional,

    # numpy 相关（某些模型用到）
    numpy.dtype,
    numpy.ufunc,

    # datetime
    datetime.datetime,
    datetime.date,
    datetime.time,
    datetime.timedelta,

    # torch 相关
    torch.torch_version.TorchVersion,
    torch.Size,
    torch.nn.modules.module._IncompatibleKeys,  # Lightning 可能会用到
    torch.nn.parameter.Parameter,
])


model_dir = "/home/wfw/models/faster-whisper-large-v3"

model = whisperx.load_model(
    model_dir,
    device="cuda",
    compute_type="float16",
    local_files_only=True
)

import argparse

def parse_args():
    parser = argparse.ArgumentParser(description="WhisperX transcription")
    parser.add_argument("-f", "--file", type=str, help="input audio file")
    return parser.parse_args()


def main(audio_path: str) -> None:
    audio = whisperx.load_audio(audio_path)
    result = model.transcribe(audio)
    print(result["text"])


if __name__ == "__main__":
    args = parse_args()
    audio_file = args.file if args.file else "downloads/Koray Kavukcuoglu： \"This Is How We Are Going to Build AGI\".mp3"
    print(f"Transcribing: {audio_file}")
    main(audio_file)
