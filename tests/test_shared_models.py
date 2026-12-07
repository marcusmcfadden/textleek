"""Offline release download and integrity checks; no model weights or network needed."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
import shared_models as shared

class SharedModelsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / 'models').mkdir()
        self.config = {'schema_version': 1, 'models': {
            key: {'repo_id': 'team/' + key, 'revision': str(i) * 40, 'folder': 'frozen_' + key}
            for i, key in enumerate(('baseline', 'books', 'science'), 1)}}
        self.write_config()
        self.calls = []

    def write_config(self):
        (self.root / 'models/shared_models.json').write_text(json.dumps(self.config))

    def downloader(self, **kwargs):
        self.calls.append(kwargs)
        dest = Path(kwargs['local_dir'])
        for name, value in {'config.json': '{}', 'tokenizer.json': '{}',
                            'tokenizer_config.json': '{}', 'model.safetensors': 'fake test weights'}.items():
            (dest / name).write_text(value)

    def test_fixed_revisions_and_offline_reuse(self):
        paths = shared.download_shared_models(self.root, self.downloader)
        self.assertEqual(set(paths), {'baseline', 'fiction', 'science'})
        self.assertEqual(paths['fiction'].name, 'frozen_books')
        self.assertEqual(len(self.calls), 3)
        self.assertEqual(self.calls[1]['revision'], '2' * 40)
        self.assertIn('tokenizer.json', self.calls[1]['allow_patterns'])
        shared.download_shared_models(self.root, lambda **kw: self.fail('Must reuse offline'))

    def test_baseline_download_independent_of_specialists(self):
        paths = shared.download_shared_models(self.root, self.downloader, domains=("baseline",))
        self.assertEqual(set(paths), {"baseline"})
        self.assertEqual(len(self.calls), 1)
        self.assertEqual(self.calls[0]['repo_id'], 'team/baseline')
        self.assertFalse((self.root / 'models/frozen_books').exists())
        shared.download_shared_models(self.root, self.downloader, domains=("books", "science"))
        self.assertEqual(set(shared.shared_model_paths(self.root)), {'baseline', 'fiction', 'science'})
        with self.assertRaises(ValueError):
            shared.download_shared_models(self.root, self.downloader, domains=("unknown",))

    def test_placeholders_stop_before_any_download(self):
        self.config['models']['science']['repo_id'] = 'REPLACE_WITH_OWNER/frozen_science'
        self.write_config()
        with self.assertRaisesRegex(ValueError, 'placeholder'):
            shared.download_shared_models(self.root, self.downloader)
        self.assertEqual(self.calls, [])

    def test_moving_branch_and_path_escape_rejected(self):
        for key, value in [('revision', 'main'), ('folder', '../elsewhere')]:
            with self.subTest(key=key):
                original = self.config['models']['books'][key]
                self.config['models']['books'][key] = value
                self.write_config()
                with self.assertRaises(ValueError): shared.read_config(self.root)
                self.config['models']['books'][key] = original

    def test_tampering_or_extra_weights_rejected(self):
        shared.download_shared_models(self.root, self.downloader)
        folder = self.root / 'models/frozen_books'
        (folder / 'model.safetensors').write_text('changed')
        with self.assertRaisesRegex(ValueError, 'changed'): shared.shared_model_paths(self.root)

    def test_changed_revision_rejected(self):
        shared.download_shared_models(self.root, self.downloader)
        self.config['models']['books']['revision'] = 'a' * 40
        self.write_config()
        with self.assertRaisesRegex(ValueError, 'revision differs'): shared.shared_model_paths(self.root)

    def test_partial_download_never_published(self):
        def broken(**kwargs):
            (Path(kwargs['local_dir']) / 'config.json').write_text('{}')
            raise OSError('interrupted')
        with self.assertRaises(OSError): shared.download_shared_models(self.root, broken)
        self.assertFalse((self.root / 'models/frozen_baseline').exists())
        with self.assertRaises(FileExistsError): shared.download_shared_models(self.root, self.downloader)

    def test_incomplete_or_missing_shards_rejected(self):
        def incomplete(**kwargs):
            self.downloader(**kwargs)
            (Path(kwargs['local_dir']) / 'model.safetensors.index.json').write_text(
                json.dumps({'weight_map': {'weight': 'missing.safetensors'}}))
        with self.assertRaisesRegex(ValueError, 'shards'): shared.download_shared_models(self.root, incomplete)
        self.assertFalse((self.root / 'models/frozen_baseline').exists())

    def test_unverified_existing_folder_rejected(self):
        (self.root / 'models/frozen_baseline').mkdir()
        with self.assertRaisesRegex(ValueError, 'Missing verified'): shared.download_shared_models(self.root, self.downloader)
        self.assertEqual(self.calls, [])

if __name__ == '__main__': unittest.main()
