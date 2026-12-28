import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

import convert_ckpt_to_outer as converter


class SignalSetupTests(unittest.TestCase):
    def test_missing_bus_signal_still_installs_segv_handler(self):
        platform = SimpleNamespace(SIGSEGV=11, signal=Mock())
        with patch.object(converter, "signal", platform):
            converter._pool_worker_init()
        platform.signal.assert_called_once_with(11, converter._fatal_signal_handler)

    def test_both_handlers_are_attempted_even_if_one_is_unavailable(self):
        platform = SimpleNamespace(SIGBUS=7, SIGSEGV=11, signal=Mock(side_effect=[OSError, None]))
        with patch.object(converter, "signal", platform):
            converter._install_signal_handlers()
        self.assertEqual([args[0][0] for args in platform.signal.call_args_list], [7, 11])
