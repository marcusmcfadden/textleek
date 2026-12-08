"""Exercise the notebook's cache preparation without training or network access."""
import ast
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class CharacterTokenizer:
    def __len__(self):
        return 256

    def encode(self, text, *, add_special_tokens, truncation, max_length):
        return [ord(character) for character in text[:max_length]]


class TrainingCacheTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        notebook = json.loads((ROOT / 'notebooks/finetuning.ipynb').read_text(encoding='utf-8'))
        names = {'write_json', 'content_hash', 'prepare_split'}
        functions = []
        for cell in notebook['cells']:
            if cell['cell_type'] == 'code':
                functions.extend(node for node in ast.walk(ast.parse(''.join(cell['source'])))
                                 if isinstance(node, ast.FunctionDef) and node.name in names)
        if {node.name for node in functions} != names or len(functions) != len(names):
            raise AssertionError('Expected the notebook cache helpers exactly once.')
        cls.helpers = compile(ast.Module(body=functions, type_ignores=[]),
                              'notebooks/finetuning.ipynb', 'exec')

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.path = Path(temporary.name) / 'books_train.jsonl'
        self.meta_path = self.path.with_suffix('.meta.json')
        # Use the committed metadata schema with small offline token budgets.
        self.metadata = json.loads(
            (ROOT / 'data/domain_gpu_lr_v1/books_train.meta.json').read_text(encoding='utf-8'))
        self.metadata['config'].update(budget=6, max_doc_tokens=4, min_chars=1)
        config = self.metadata['config']
        self.namespace = {
            'json': json, 'hashlib': hashlib, 'tokenizer': CharacterTokenizer(),
            'MAX_TOKENS_PER_DOCUMENT': config['max_doc_tokens'],
            'MIN_DOCUMENT_CHARS': config['min_chars'],
            'base_record': {'commit': config['base_commit']}, 'SOURCES': config['sources'],
            'SEED': config['seed'], 'SHUFFLE_BUFFER': config['shuffle_buffer'],
            'MAX_SOURCE_DOCUMENTS': config['max_source_documents'],
            'cache_tokenizer_fingerprint': lambda: None,
        }
        exec(self.helpers, self.namespace)
        self.prepare = self.namespace['prepare_split']
        self.content_hash = self.namespace['content_hash']
        self.rows = [{'id': 'first', 'text': 'abcd'}, {'id': 'second', 'text': 'efgh'}]

    def write_metadata(self):
        self.meta_path.write_text(json.dumps(self.metadata), encoding='utf-8')

    def unavailable_rows(self):
        self.fail('Existing or invalid caches must not access the source iterator.')
        yield

    def test_matching_metadata_without_data_regenerates_then_reuses_offline(self):
        self.write_metadata()
        seen_ids, seen_hashes = set(), set()
        documents = self.prepare(iter(self.rows), self.path, 6, seen_ids, seen_hashes)
        self.assertEqual([document['token_ids'] for document in documents],
                         [[97, 98, 99, 100], [101, 102]])
        metadata = json.loads(self.meta_path.read_text(encoding='utf-8'))
        self.assertEqual((metadata['documents'], metadata['tokens']), (2, 6))
        self.assertEqual(seen_ids, {'first', 'second'})
        self.assertEqual(seen_hashes, {self.content_hash(row['text']) for row in self.rows})
        reused = self.prepare(self.unavailable_rows(), self.path, 6, set(), set())
        self.assertEqual(reused, documents)

    def test_metadata_settings_mismatch_refused_before_regeneration(self):
        self.metadata['config']['seed'] += 1
        self.write_metadata()
        original = self.meta_path.read_bytes()
        with self.assertRaisesRegex(ValueError, 'settings differ'):
            self.prepare(self.unavailable_rows(), self.path, 6, set(), set())
        self.assertFalse(self.path.exists())
        self.assertEqual(self.meta_path.read_bytes(), original)

    def test_data_without_metadata_remains_unverified(self):
        self.path.write_text('{}\n', encoding='utf-8')
        with self.assertRaisesRegex(FileExistsError, 'Incomplete cache pair'):
            self.prepare(self.unavailable_rows(), self.path, 6, set(), set())
        self.assertFalse(self.meta_path.exists())

    def test_regenerated_split_excludes_duplicate_ids_and_content(self):
        self.write_metadata()
        prior_hash = self.content_hash('zzzz')
        seen_ids, seen_hashes = {'prior'}, {prior_hash}
        rows = [
            {'id': 'prior', 'text': 'iiii'},
            {'id': 'same-prior-content', 'text': 'zzzz'},
            self.rows[0],
            {'id': 'first', 'text': 'wwww'},
            {'id': 'same-new-content', 'text': 'abcd'},
            self.rows[1],
        ]
        documents = self.prepare(iter(rows), self.path, 6, seen_ids, seen_hashes)
        self.assertEqual([document['id'] for document in documents], ['first', 'second'])
        self.assertEqual(seen_ids, {'prior', 'first', 'second'})
        self.assertEqual(seen_hashes, {prior_hash, *(self.content_hash(row['text']) for row in self.rows)})

    def test_failed_regeneration_preserves_metadata_and_split_tracking(self):
        self.write_metadata()
        original = self.meta_path.read_bytes()
        seen_ids, seen_hashes = {'prior'}, {self.content_hash('zzzz')}
        original_tracking = copy.deepcopy((seen_ids, seen_hashes))
        with self.assertRaisesRegex(RuntimeError, 'Only collected 4/6'):
            self.prepare(iter(self.rows[:1]), self.path, 6, seen_ids, seen_hashes)
        self.assertEqual((seen_ids, seen_hashes), original_tracking)
        self.assertEqual(self.meta_path.read_bytes(), original)
        self.assertFalse(self.path.exists())

    def test_existing_cache_still_rejects_cross_split_duplicates(self):
        self.prepare(iter(self.rows), self.path, 6, set(), set())
        seen_ids, seen_hashes = {'second'}, {self.content_hash('zzzz')}
        original_tracking = copy.deepcopy((seen_ids, seen_hashes))
        with self.assertRaisesRegex(ValueError, 'Duplicate document'):
            self.prepare(self.unavailable_rows(), self.path, 6, seen_ids, seen_hashes)
        self.assertEqual((seen_ids, seen_hashes), original_tracking)


if __name__ == '__main__':
    unittest.main()
