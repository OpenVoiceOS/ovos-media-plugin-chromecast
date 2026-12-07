"""The legacy ovos-audio shim casts the track that load_track() received."""
import unittest
from unittest.mock import MagicMock, patch

from ovos_utils.fakebus import FakeBus

from ovos_media_plugin_chromecast.audio import load_service
from ovos_media_plugin_chromecast.ccast import CastListener


class TestLegacyPlay(unittest.TestCase):
    def setUp(self):
        with patch("ovos_media_plugin_chromecast.media.CastListener.start_browser"):
            config = {"backends": {"tv": {"type": "ovos_chromecast",
                                          "identifier": "Living Room TV"}}}
            self.service = load_service(config, FakeBus())[0]
        self.device = MagicMock()
        CastListener.found_devices["Living Room TV"] = self.device
        self.addCleanup(CastListener.found_devices.pop, "Living Room TV", None)

    def test_play_casts_loaded_uri(self):
        self.service.load_track("http://example.com/a.mp3")
        self.service.play()
        self.device.media_controller.play_media.assert_called_once_with(
            "http://example.com/a.mp3", "audio/mpeg", thumb="", title="Living Room TV")

    def test_play_without_track_casts_nothing(self):
        self.service.play()
        self.device.media_controller.play_media.assert_not_called()

    def test_second_load_casts_second_uri(self):
        self.service.load_track("http://example.com/a.mp3")
        self.service.play()
        self.service.load_track("http://example.com/b.ogg")
        self.service.play()
        self.assertEqual(self.device.media_controller.play_media.call_args.args,
                         ("http://example.com/b.ogg", "audio/ogg"))
        self.assertEqual(self.device.media_controller.play_media.call_count, 2)


if __name__ == "__main__":
    unittest.main()
