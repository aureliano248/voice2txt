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

torch.serialization.add_safe_globals([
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

audio = whisperx.load_audio("ilya.wav")
result = model.transcribe(audio, vad_filter=False)
print(result["text"])
