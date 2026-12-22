"""The legacy ovos-audio shim reports the end and the error of a track (#83).

The fake device changes its status through ``MediaStatusListener``, so the
wrapped v2 service reports each event itself.
"""
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest
from ovos_plugin_manager.templates.media import PlaybackEvent
from ovos_utils.fakebus import FakeBus
from ovos_utils.ocp import MediaState, PlayerState

from ovos_media_plugin_chromecast.audio import load_service
from ovos_media_plugin_chromecast.ccast import CastListener, MediaStatusListener

NAME = "Living Room TV"
URI = "http://example.com/a.mp3"
URI_B = "http://example.com/b.ogg"


def status(player_state, idle_reason=None, content_id=URI):
    return SimpleNamespace(player_state=player_state, idle_reason=idle_reason,
                           content_id=content_id, content_type="audio/mpeg",
                           duration=10, images=[])


class TestLegacyEvents(unittest.TestCase):
    def setUp(self):
        with patch("ovos_media_plugin_chromecast.media.CastListener.start_browser"):
            config = {"backends": {"tv": {"type": "ovos_chromecast",
                                          "identifier": NAME}}}
            self.bus = FakeBus()
            self.service = load_service(config, self.bus)[0]
        self.messages = []
        for topic in ("ovos.common_play.media.state", "ovos.common_play.player.state"):
            self.bus.on(topic, lambda m, t=topic: self.messages.append((t, m.data["state"])))
        CastListener.found_devices[NAME] = MagicMock()
        self.addCleanup(CastListener.found_devices.pop, NAME, None)
        self.device = MediaStatusListener(NAME, CastListener.found_devices[NAME])
        self.calls = []

    def start(self, callback=True):
        if callback:
            self.service.set_track_start_callback(self.calls.append)
        self.service.load_track(URI)
        self.service.play()
        self.device.new_media_status(status("PLAYING"))

    def test_end_calls_callback_with_none(self):
        self.start()
        self.device.new_media_status(status("IDLE", "FINISHED"))
        self.assertEqual(self.calls, [NAME, None])

    def test_end_without_callback_runs_ocp_stop(self):
        self.start(callback=False)
        self.device.new_media_status(status("IDLE", "FINISHED"))
        self.assertEqual(self.messages, [
            ("ovos.common_play.media.state", MediaState.LOADING_MEDIA),
            ("ovos.common_play.player.state", PlayerState.STOPPED),
            ("ovos.common_play.media.state", MediaState.END_OF_MEDIA)])

    def test_device_error_runs_ocp_error_then_ends_track(self):
        self.start()
        self.device.new_media_status(status("IDLE", "ERROR"))
        self.assertEqual(self.calls, [NAME, None])
        # ocp_error() clears the track, so the ocp_stop() that ovos-audio
        # calls on the end of the track sends nothing more.
        self.service.ocp_stop()
        self.assertEqual(self.messages, [
            ("ovos.common_play.media.state", MediaState.LOADING_MEDIA),
            ("ovos.common_play.media.state", MediaState.INVALID_MEDIA)])

    def test_failed_load_runs_ocp_error(self):
        self.service.load_track("notaurl")
        self.service.play()
        self.device.load_media_failed(None, 104)
        self.assertEqual(self.messages, [
            ("ovos.common_play.media.state", MediaState.LOADING_MEDIA),
            ("ovos.common_play.media.state", MediaState.INVALID_MEDIA)])

    def test_failed_load_ends_track_with_callback(self):
        self.service.set_track_start_callback(self.calls.append)
        self.service.load_track("notaurl")
        self.service.play()
        self.device.load_media_failed(None, 104)
        self.assertEqual(self.calls, [None])

    def test_device_stop_calls_callback_with_none(self):
        self.start()
        self.device.new_media_status(status("IDLE", "CANCELLED"))
        self.assertEqual(self.calls, [NAME, None])

    def test_device_stop_without_callback_runs_ocp_stop(self):
        self.start(callback=False)
        self.device.new_media_status(status("IDLE", "CANCELLED"))
        self.assertEqual(self.messages, [
            ("ovos.common_play.media.state", MediaState.LOADING_MEDIA),
            ("ovos.common_play.player.state", PlayerState.STOPPED),
            ("ovos.common_play.media.state", MediaState.END_OF_MEDIA)])

    def test_unanswered_host_stop_does_not_hide_next_device_stop(self):
        self.service.set_track_start_callback(self.calls.append)
        self.service.stop()  # nothing plays: the device sends no answer
        self.service.load_track(URI)
        self.service.play()
        self.device.new_media_status(status("PLAYING"))
        self.device.new_media_status(status("IDLE", "CANCELLED"))
        self.assertEqual(self.calls, [NAME, None])

    def test_stale_stop_of_replaced_track_is_dropped(self):
        self.replace_with_b()
        self.device.new_media_status(status("IDLE", "CANCELLED"))
        self.assertEqual(self.calls, [NAME])

    def test_host_stop_sends_no_end(self):
        self.start()
        self.service.stop()
        self.device.new_media_status(status("IDLE", "CANCELLED"))
        self.assertEqual(self.calls, [NAME])
        self.assertEqual(self.messages, [
            ("ovos.common_play.media.state", MediaState.LOADING_MEDIA)])

    @pytest.mark.xfail(strict=True, reason="ovos-media-plugin-chromecast#92")
    def test_error_after_host_stop_sends_no_end(self):
        # ovos-audio dropped the service in its stop, so no end may follow.
        self.start()
        self.service.stop()
        self.device.new_media_status(status("IDLE", "ERROR"))
        self.assertEqual(self.calls, [NAME])

    @pytest.mark.xfail(strict=True, reason="ovos-media-plugin-chromecast#92")
    def test_failed_load_after_host_stop_sends_no_end(self):
        self.service.set_track_start_callback(self.calls.append)
        self.service.load_track(URI)
        self.service.play()
        self.service.stop()
        self.device.load_media_failed(None, 104)
        self.assertEqual(self.calls, [])

    def replace_with_b(self):
        self.start()
        self.service.load_track(URI_B)
        self.service.play()

    def test_stale_end_of_replaced_track_is_dropped(self):
        for reason in ("INTERRUPTED", "FINISHED"):
            with self.subTest(reason=reason):
                self.setUp()
                self.replace_with_b()
                self.device.new_media_status(status("IDLE", reason))
                self.device.new_media_status(status("PLAYING", content_id=URI_B))
                self.assertEqual(self.calls, [NAME, NAME])
                self.assertNotIn(("ovos.common_play.player.state", PlayerState.STOPPED),
                                 self.messages)
                self.device.new_media_status(status("IDLE", "FINISHED", content_id=URI_B))
                self.assertEqual(self.calls, [NAME, NAME, None])

    def test_stale_error_of_replaced_track_is_dropped(self):
        self.replace_with_b()
        self.device.new_media_status(status("IDLE", "ERROR"))
        invalid = ("ovos.common_play.media.state", MediaState.INVALID_MEDIA)
        self.assertNotIn(invalid, self.messages)
        self.device.new_media_status(status("PLAYING", content_id=URI_B))
        self.device.new_media_status(status("IDLE", "ERROR", content_id=URI_B))
        self.assertEqual(self.messages.count(invalid), 1)

    def test_pause_and_resume_have_no_uri_and_do_not_raise(self):
        self.start()
        forward, seen = self.service._on_chromecast_event, []

        def reporter(event, **data):
            # the template logs an exception of the reporter, so record it
            try:
                forward(event, **data)
                seen.append((event, data, None))
            except Exception as e:
                seen.append((event, data, repr(e)))

        self.service.chromecast.bind_event_reporter(reporter)
        self.device.new_media_status(status("PAUSED"))
        self.device.new_media_status(status("PLAYING"))
        self.assertEqual(seen, [(PlaybackEvent.PAUSED, {}, None),
                                (PlaybackEvent.RESUMED, {}, None)])
        self.assertEqual(self.calls, [NAME])


if __name__ == "__main__":
    unittest.main()
