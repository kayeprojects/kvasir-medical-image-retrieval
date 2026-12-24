"""Unit tests for the scientific definitions, independent of the clinical images."""
import unittest

import numpy as np

from src.dataset import partition
from src.retrieval import SCENARIOS, counts_at_ten, measure, rank, representation


class ProtocolTests(unittest.TestCase):
    def test_partition(self):
        keys, mask = partition()
        self.assertEqual((len(keys), sum(mask)), (4000, 800))

    def test_ap_includes_ranks_beyond_twenty(self):
        rel = np.zeros((1, 25), dtype=bool)
        rel[0, [1, 3, 24]] = True
        scores = measure(rel)
        self.assertAlmostEqual(scores["mAP"][0], (.5 + .5 + 3/25) / 3)
        self.assertAlmostEqual(scores["P@5"][0], .4)
        self.assertAlmostEqual(scores["R@20"][0], 2/3)
        stats = counts_at_ten(rel)
        self.assertEqual([stats[k] for k in ["TP", "FP", "FN", "TN"]], [2, 8, 1, 14])

    def test_equal_weight_cosines(self):
        rng = np.random.default_rng(42)
        blocks = {}
        for name, width in (("joint", 1024), ("marginal", 32), ("cnn", 2048)):
            x = rng.normal(size=(12, width))
            blocks[name] = x / np.linalg.norm(x, axis=1, keepdims=True)
        for name, parts in SCENARIOS.items():
            x = representation(blocks, name)
            target = sum(blocks[p] @ blocks[p].T for p in parts) / len(parts)
            np.testing.assert_allclose(x @ x.T, target, atol=1e-12)
            order, scores = rank(x, [0], np.arange(1, 12))
            self.assertTrue(np.all(np.diff(scores[0]) <= 0))
            self.assertEqual(set(order[0]), set(range(1, 12)))

    def test_empty_relevance_is_an_error(self):
        with self.assertRaises(ValueError):
            measure(np.zeros((1, 25), dtype=bool))
