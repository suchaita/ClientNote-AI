# Clinical NLP SLM environment

This workspace is being prepared for a local clinical documentation assistant
using `Qwen/Qwen2.5-1.5B-Instruct` as the primary candidate and
`Qwen/Qwen2.5-0.5B-Instruct` as the backup. The current environment setup does
not download either model, access datasets, or run training.

## Python environment

Python 3.12.10 is installed alongside the machine's existing Python. The
project environment is isolated in `.venv`.

In PowerShell, from this folder:

```powershell
$python312 = Join-Path $env:LOCALAPPDATA 'Programs\Python\Python312\python.exe'
& $python312 -m venv .venv
.\.venv\Scripts\Activate.ps1
$env:PYTHONUTF8 = '1'
python -m pip install -r requirements.txt
```

`requirements.txt` pins the installed packages, including PyTorch,
Transformers, and Accelerate. To recreate the current environment, use the
same Python 3.12 minor release and install the pinned file.

## Verify the environment and hardware

```powershell
python -m pip check
python -c "import torch, transformers, accelerate; print('torch', torch.__version__); print('transformers', transformers.__version__); print('accelerate', accelerate.__version__)"
python environment/hardware_check.py
```
<!--
The hardware report shows CUDA visibility and VRAM when PyTorch can access a
CUDA device, system RAM, and free disk space. A missing CUDA device does not
prove there is no GPU: driver availability and the installed PyTorch build
also affect CUDA detection.
-->

## Model files and offline use

The model weights have not been downloaded. Offline inference requires approved
model files to be present locally first; runtime code must load those local
files and must not call an external inference API. No patient data should be
used in this project. The existing raw data folder is ignored by Git to avoid
accidentally committing unreviewed records.
