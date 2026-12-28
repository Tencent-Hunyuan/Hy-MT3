import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from safetensors.torch import save_file
import torch

import check_converted as checker


class CheckpointIndexTests(unittest.TestCase):
    def test_shard_keys_must_match_the_index(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "model.safetensors"
            save_file({"model.norm.weight": torch.ones(2)}, str(path))
            correct = {"model.norm.weight": path.name}
            self.assertEqual(checker.spot_check_shards(directory, correct, {}), [])
            errors = checker.spot_check_shards(directory, {"lm_head.weight": path.name}, {})
            self.assertIn("model.norm.weight", " ".join(errors))
            self.assertIn("lm_head.weight", " ".join(errors))

    def test_empty_map_reports_a_validation_error(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "config.json").write_text('{"num_hidden_layers": 0}')
            index = {"metadata": {"total_size": 0}, "weight_map": {}}
            (root / "model.safetensors.index.json").write_text(json.dumps(index))
            result = subprocess.run([sys.executable, checker.__file__, directory],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertIn("weight_map is empty", result.stdout)
            self.assertNotIn("Traceback", result.stderr)
