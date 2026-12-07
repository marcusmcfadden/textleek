# Set up and run textleek

To get all three models, **run only [notebooks/download_models.ipynb](notebooks/download_models.ipynb), from top to bottom, once per machine or shared release**. This downloads the baseline, Books and Science models and verifies them. You do not need to run the baseline, fine-tuning or comparison notebooks, train models, copy model folders manually, or edit model paths.

## 1. Install the project dependencies

Use Python 3.11 or 3.12 and Node.js/npm compatible with the frontend (Node `^20.19.0 || >=22.12.0`). NumPy 1.26.4 does not support Python 3.13 or newer. Open a terminal in the repository root, the folder containing this file and `requirements.txt`.

### Windows PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

If `py -3.12` is unavailable, use Python 3.11 or the full path to your Python 3.12 executable.

### macOS

```sh
python3.11 -m venv .venv-mac
.venv-mac/bin/python -m pip install -r requirements.txt
```

Use `python3.12` instead if that is your installed supported version. You can reuse an existing project environment with the requirements installed.

## 2. Run the one model download notebook

In VS Code, open **`notebooks/download_models.ipynb`**, choose **Select Kernel > Python Environments**, and select the project environment you just created. Run every cell in order, including the separate baseline download cell and final verification cell.

Alternatively, launch JupyterLab from the repository root:

Windows:

```powershell
.\.venv\Scripts\python.exe -m jupyter lab notebooks/download_models.ipynb
```

macOS:

```sh
.venv-mac/bin/python -m jupyter lab notebooks/download_models.ipynb
```

The notebook reads the already configured Hugging Face repositories and fixed commit revisions from `models/shared_models.json`. Leave that file as-is. It downloads:

| App selection | Local model folder |
| --- | --- |
| General | `models/frozen_baseline` |
| Books | `models/frozen_books` |
| Science | `models/frozen_science` |

The final verification cell should list all three folders without an error. Internet access is needed for the first download; matching verified models are reused offline on later runs. No CUDA GPU or training is needed.

If a download is interrupted, follow the reported message to move its `.partial` folder aside and rerun the notebook. Do not rename older models into the frozen folders. The server checks the pinned release and file hashes and refuses missing or modified models.

## 3. Start the website

Run from the repository root.

### Windows PowerShell

```powershell
.\start_local.ps1
```

The launcher installs frontend dependencies if needed, builds the interface, and starts the Python server.

### macOS

Install and build the interface once:

```sh
cd project_ui
npm ci
npm run build
cd ..
```

Start the server:

```sh
.venv-mac/bin/python src/server.py
```

Open **http://127.0.0.1:8000**. Keep the server terminal open; press **Ctrl+C** to stop it. Try a short UTF-8 `.txt` file, download the `.leek` archive, then restore it through Decompress.

## Starting again later

You do not need to rerun a notebook or download models each time. On Windows, run `start_local.ps1`. On macOS, run `.venv-mac/bin/python src/server.py` from the repository root. Rebuild the frontend after interface changes. Restart a running server after updating its code or model release; refreshing the browser alone does not reload the server.

All machines use the same pinned model checkpoints. Archives still require a compatible numerical runtime; matching model downloads do not guarantee decoding across macOS, Windows and Linux.

## Optional experiments and GPU training

The other notebooks are for studying the codec, reproducing fine-tuning, and comparing results. They are not installation steps. See the README's [optional experiments](README.md#optional-experiments) for details.

Only `finetuning.ipynb` requires an NVIDIA CUDA GPU. If reproducing the recorded Windows GPU study, install its CUDA build in the project environment and restart the notebook kernel:

```powershell
.\.venv\Scripts\python.exe -m pip install "torch==2.14.1+cu130" --index-url https://download.pytorch.org/whl/cu130
```

This CUDA command is for a compatible NVIDIA Windows machine, not macOS, and is unnecessary for the website or download notebook.
