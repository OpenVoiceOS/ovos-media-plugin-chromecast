"""pause() before the device has a media session sends nothing (#74).

With no session, pychromecast 14 raises RequestFailed for pause().
"""
import importlib
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock

from ovos_media_plugin_chromecast.audio import ChromecastAudioService
from ovos_media_plugin_chromecast.ccast import CastListener
from ovos_media_plugin_chromecast.media import ChromecastOCPAudioService

DEVICE = "Living Room TV"
CFG = {"identifier": DEVICE}


def real_media_controller_class():
    """The installed MediaController class. conftest stubs pychromecast in
    sys.modules, so remove the stubs for the import and put them back."""
    names = [n for n in sys.modules if n.split(".")[0] in ("pychromecast", "zeroconf")]
    stubs = {n: sys.modules.pop(n) for n in names}
    try:
        return importlib.import_module("pychromecast.controllers.media").MediaController
    finally:
        for n in [n for n in sys.modules if n.split(".")[0] in ("pychromecast", "zeroconf")]:
            del sys.modules[n]
        sys.modules.update(stubs)


class TestPauseNoSession(unittest.TestCase):

    def setUp(self):
        self.cast = MagicMock()
        self.cast.media_controller.status = SimpleNamespace(
            media_session_id=None, player_is_paused=False, player_is_playing=False)
        CastListener.found_devices[DEVICE] = self.cast
        self.service = ChromecastOCPAudioService(CFG, bus=MagicMock())
        self.events = []
        self.service.bind_event_reporter(lambda event, **data: self.events.append(event))

    def tearDown(self):
        CastListener.found_devices.clear()

    def test_no_session_sends_nothing_and_reports_nothing(self):
        self.service.pause()
        self.assertEqual(self.cast.media_controller.pause.call_count, 0)
        self.assertEqual(self.events, [])

    def test_playing_session_sends_one_pause(self):
        self.cast.media_controller.status = SimpleNamespace(
            media_session_id=1, player_is_paused=False, player_is_playing=True)
        self.service.pause()
        self.assertEqual(self.cast.media_controller.pause.call_count, 1)

    def test_real_media_controller_with_no_session_raises_nothing(self):
        controller = real_media_controller_class()()
        self.assertIsNone(controller.status.media_session_id)
        self.cast.media_controller = controller
        self.service.pause()

    def test_legacy_pause_with_no_session_raises_nothing(self):
        controller = real_media_controller_class()()
        self.cast.media_controller = controller
        legacy = ChromecastAudioService(CFG, bus=MagicMock())
        legacy.pause()
        self.assertIsNone(controller.status.media_session_id)


if __name__ == "__main__":
    unittest.main()
