
# Windows setup

Use Python 3.11 or 3.12. NumPy 1.26.4 does not support Python 3.13 or newer.
Run these PowerShell commands from the project root:

```powershell
# If py -3.12 is unavailable, use the full path to Python312/python.exe.
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

In VS Code, choose **Select Kernel > Python Environments** in the notebook
and select this project's `.venv\Scripts\python.exe` (Python 3.12).
Restart the notebook kernel if it was already running.

For NVIDIA GPU training, install the CUDA build after the requirements:

```powershell
.\.venv\Scripts\python.exe -m pip install "torch==2.14.1+cu130" --index-url https://download.pytorch.org/whl/cu130
```

Restart the notebook kernel after changing PyTorch. Verify GPU access with
`import torch; print(torch.cuda.is_available())` in a notebook cell.

To launch JupyterLab without activating the environment:

```powershell
.\.venv\Scripts\python.exe -m jupyter lab notebooks
```

PowerShell paths should end with `requirements.txt`, with no trailing backslash.
Use `python -m pip` with the intended interpreter to avoid installing into a
different Python version.

## Shared website checkpoints

After installing requirements, run `notebooks/download_models.ipynb`. The published `CS372Project/textleek_books` and `CS372Project/textleek_science` repositories and their full commit SHAs are already pinned in `models/shared_models.json`; use that configuration as-is. This installs the same verified `frozen_baseline`, `frozen_books` and `frozen_science` folders on every machine. The website no longer uses absolute training-experiment paths. Do not use `--run-name` for the server. See the README download section for release changes, partial downloads and runtime compatibility.
