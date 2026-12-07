"""Pinned model distribution shared by the download notebook and application."""
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / 'models' / 'shared_models.json'
RECEIPT = '_shared_download.json'
INFERENCE_NAMES = {
    'config.json', 'generation_config.json', 'tokenizer.json', 'tokenizer_config.json',
    'special_tokens_map.json', 'vocab.json', 'merges.txt', 'tokenizer.model',
    'added_tokens.json', 'model.safetensors.index.json',
}
DOWNLOAD_PATTERNS = sorted(INFERENCE_NAMES) + ['*.safetensors', 'README.md', 'LICENSE*']


def read_config(root=ROOT):
    config = json.loads((Path(root) / 'models/shared_models.json').read_text(encoding='utf-8'))
    if config.get('schema_version') != 1 or set(config.get('models', {})) != {'baseline', 'books', 'science'}:
        raise ValueError('Invalid shared model configuration.')
    for label, spec in config['models'].items():
        if not re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+', spec.get('repo_id', '')):
            raise ValueError(f'{label}: set a Hugging Face owner/repository ID.')
        if 'REPLACE' in spec['repo_id'] or not re.fullmatch(r'[0-9a-f]{40}', spec.get('revision', '')):
            raise ValueError(f'{label}: replace the placeholder repository and full 40-character commit SHA in models/shared_models.json; main and movable tags are not allowed.')
        if not re.fullmatch(r'frozen_(baseline|books|science)', spec.get('folder', '')) or spec['folder'] != f'frozen_{label}':
            raise ValueError(f'{label}: use the fixed folder frozen_{label}.')
    return config


def file_hashes(folder):
    folder = Path(folder)
    files = sorted(p for p in folder.iterdir() if p.is_file()
                   and (p.name in INFERENCE_NAMES or p.suffix == '.safetensors'))
    hashes = {}
    for path in files:
        digest = hashlib.sha256()
        with path.open('rb') as handle:
            for chunk in iter(lambda: handle.read(1024 * 1024), b''):
                digest.update(chunk)
        hashes[path.name] = digest.hexdigest()
    return hashes


def check_files(folder, hashes):
    required = {'config.json', 'tokenizer.json', 'tokenizer_config.json'}
    if not required.issubset(hashes) or not any(n.endswith('.safetensors') for n in hashes):
        raise ValueError(f'Incomplete model/tokenizer in {folder}. Upload full standalone checkpoints, not adapters.')
    index = Path(folder) / 'model.safetensors.index.json'
    if index.exists():
        shards = set(json.loads(index.read_text(encoding='utf-8'))['weight_map'].values())
        if not shards or not shards.issubset(hashes):
            raise ValueError(f'Missing model weight shards in {folder}.')


def validate_local(folder, spec):
    folder = Path(folder)
    try:
        receipt = json.loads((folder / RECEIPT).read_text(encoding='utf-8'))
    except (OSError, ValueError) as error:
        raise ValueError(f'Missing verified shared model at {folder}. Run notebooks/download_models.ipynb.') from error
    if receipt.get('repo_id') != spec['repo_id'] or receipt.get('revision') != spec['revision']:
        raise ValueError(f'Shared model revision differs at {folder}. Move the old folder aside and rerun notebooks/download_models.ipynb.')
    hashes = file_hashes(folder)
    check_files(folder, hashes)
    if hashes != receipt.get('files_sha256'):
        raise ValueError(f'Shared model files changed at {folder}. Move this folder aside and rerun notebooks/download_models.ipynb.')
    return folder


def shared_model_paths(root=ROOT):
    root = Path(root)
    config = read_config(root)
    labels = {'baseline': 'baseline', 'fiction': 'books', 'science': 'science'}
    return {app_label: validate_local(root / 'models' / config['models'][label]['folder'], config['models'][label])
            for app_label, label in labels.items()}


def download_shared_models(root=ROOT, downloader=None, domains=None):
    """Download fixed snapshots, then publish only complete, hashed folders.

    domains optionally selects a subset, such as ("baseline",).
    Existing verified folders are reused offline. Partial or conflicting folders
    are never overwritten. No model Python code is executed during downloading.
    """
    root = Path(root)
    config = read_config(root)  # Validate every placeholder before any network activity.
    selected = tuple(config['models']) if domains is None else tuple(domains)
    if not selected or len(set(selected)) != len(selected) or any(label not in config['models'] for label in selected):
        raise ValueError('domains must contain unique baseline, books or science labels.')
    if downloader is None:
        from huggingface_hub import snapshot_download
        downloader = snapshot_download
    for label in selected:
        spec = config['models'][label]
        target = root / 'models' / spec['folder']
        if target.exists():
            validate_local(target, spec)
            print(f'Reusing verified {label}: {target}')
            continue
        staging = target.with_name(target.name + '.partial')
        if staging.exists():
            raise FileExistsError(f'Incomplete download at {staging}. Move it aside before retrying.')
        staging.mkdir(parents=True)
        print(f'Downloading {label}: https://huggingface.co/{spec["repo_id"]}/tree/{spec["revision"]}')
        downloader(repo_id=spec['repo_id'], revision=spec['revision'],
                   local_dir=str(staging), allow_patterns=DOWNLOAD_PATTERNS)
        hashes = file_hashes(staging)
        check_files(staging, hashes)
        receipt = {'repo_id': spec['repo_id'], 'revision': spec['revision'], 'files_sha256': hashes}
        (staging / RECEIPT).write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
        validate_local(staging, spec)
        staging.rename(target)
        print(f'Installed {label}: {target}')
    app_labels = {'baseline': 'baseline', 'books': 'fiction', 'science': 'science'}
    return {app_labels[label]: validate_local(root / 'models' / config['models'][label]['folder'], config['models'][label])
            for label in selected}
