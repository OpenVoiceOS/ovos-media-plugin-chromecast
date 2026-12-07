"""The legacy ovos-audio shim casts the track that load_track() received."""
import unittest
from unittest.mock import MagicMock, patch

from ovos_utils.fakebus import FakeBus
from ovos_utils.ocp import MediaState, PlayerState

from ovos_media_plugin_chromecast.audio import load_service
from ovos_media_plugin_chromecast.ccast import CastListener


class TestLegacyPlay(unittest.TestCase):
    def setUp(self):
        with patch("ovos_media_plugin_chromecast.media.CastListener.start_browser"):
            config = {"backends": {"tv": {"type": "ovos_chromecast",
                                          "identifier": "Living Room TV"}}}
            self.bus = FakeBus()
            self.service = load_service(config, self.bus)[0]
        self.media_states = []
        self.player_states = []
        self.bus.on("ovos.common_play.media.state",
                    lambda m: self.media_states.append(m.data["state"]))
        self.bus.on("ovos.common_play.player.state",
                    lambda m: self.player_states.append(m.data["state"]))
        self.device = MagicMock()
        CastListener.found_devices["Living Room TV"] = self.device
        self.addCleanup(CastListener.found_devices.pop, "Living Room TV", None)

    def test_play_casts_loaded_uri(self):
        self.service.load_track("http://example.com/a.mp3")
        self.service.play()
        self.device.media_controller.play_media.assert_called_once_with(
            "http://example.com/a.mp3", "audio/mpeg", thumb="", title="Living Room TV")

    def test_load_track_sets_now_playing_and_emits_loading(self):
        self.service.load_track("http://example.com/a.mp3")
        self.assertEqual(self.service._now_playing, "http://example.com/a.mp3")
        self.assertEqual(self.media_states, [MediaState.LOADING_MEDIA])

    def test_ocp_stop_after_play_emits_stopped(self):
        self.service.load_track("http://example.com/a.mp3")
        self.service.play()
        self.service.ocp_stop()
        self.assertEqual(self.player_states, [PlayerState.STOPPED])
        self.assertEqual(self.media_states,
                         [MediaState.LOADING_MEDIA, MediaState.END_OF_MEDIA])

    def test_host_sequence_casts_each_list(self):
        controller = self.device.media_controller
        self.service.clear_list()
        self.service.add_list(["http://example.com/a.mp3"])
        self.service.play()
        controller.play_media.assert_called_once_with(
            "http://example.com/a.mp3", "audio/mpeg", thumb="", title="Living Room TV")
        self.service.stop()
        self.service.clear_list()
        self.service.add_list(["http://example.com/b.ogg"])
        self.service.play()
        self.assertEqual(controller.play_media.call_count, 2)
        self.assertEqual(controller.play_media.call_args.args,
                         ("http://example.com/b.ogg", "audio/ogg"))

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
