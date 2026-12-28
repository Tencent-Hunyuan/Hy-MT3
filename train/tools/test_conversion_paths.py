import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import convert_ckpt_to_outer as converter


class ConversionPathTests(unittest.TestCase):
    def test_overlapping_directories_fail_before_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "checkpoint"
            src.mkdir()
            for dst in (src, src / "out", src / "a" / ".." / "out", src.parent):
                args = ["convert", "--input_dir", str(src), "--output_dir", str(dst)]
                with self.subTest(dst=dst), patch.object(sys, "argv", args):
                    with self.assertRaisesRegex(ValueError, "overlap"):
                        converter.main()
            self.assertEqual(list(src.iterdir()), [])

    def test_sibling_with_shared_prefix_reaches_shard_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "hf"
            src.mkdir()
            dst = Path(tmp) / "hf_outer"
            with patch.object(sys, "argv", ["convert", "--input_dir", str(src), "--output_dir", str(dst)]):
                with self.assertRaisesRegex(FileNotFoundError, "No .safetensors"):
                    converter.main()
