"""MediaBackend v2 conformance of the Chromecast backends (ovoscope harness).

The fake device is the MagicMock of the other tests. Its media controller
feeds the real ``MediaStatusListener`` the status updates that a Chromecast
sends for each command.
"""
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from ovoscope.media_backend import MediaBackendConformanceHarness

from ovos_media_plugin_chromecast.ccast import CastListener, MediaStatusListener
from ovos_media_plugin_chromecast.media import (
    ChromecastOCPAudioService,
    ChromecastOCPVideoService,
)

DEVICE = "Living Room TV"


class _FakeCast:
    """A MagicMock cast whose media controller reports to a status listener."""

    def __init__(self, content_type):
        self.content_type = content_type
        self.listener = MediaStatusListener(DEVICE, None)
        self.uri = None
        self.fail_next = False
        self.cast = MagicMock()
        mc = self.cast.media_controller
        mc.is_playing = False
        mc.is_paused = False
        mc.play_media.side_effect = self._play_media
        mc.stop.side_effect = lambda: self.send("IDLE", idle_reason="CANCELLED")
        mc.pause.side_effect = lambda: self.send("PAUSED")
        mc.play.side_effect = lambda: self.send("PLAYING")

    def send(self, player_state, uri=None, idle_reason=None):
        mc = self.cast.media_controller
        mc.is_playing = player_state in ("PLAYING", "BUFFERING")
        mc.is_paused = player_state == "PAUSED"
        self.listener.new_media_status(SimpleNamespace(
            player_state=player_state, content_id=uri or self.uri,
            content_type=self.content_type, duration=120.0, images=[],
            idle_reason=idle_reason))

    def _play_media(self, uri, mime, **kwargs):
        if self.fail_next:
            self.fail_next = False
            self.listener.load_media_failed(None, 104)  # LOAD_FAILED
            return
        self.uri = uri
        self.send("BUFFERING")
        self.send("PLAYING")


class _ChromecastHarness(MediaBackendConformanceHarness):
    backend_class = None
    content_type = None
    uri_a = "http://example.com/a.mp3"
    uri_b = "http://example.com/b.mp3"
    SUPPORTS_FAILED_START = True
    SUPPORTS_LATE_EVENT = True  # the IDLE of the old track can follow the PLAYING of the new one
    CHECK_FAILED_START_ORDER = True
    CHECK_RESUME_NO_TRACK_START = True

    def make_backend(self):
        self.device = _FakeCast(self.content_type)
        CastListener.found_devices[DEVICE] = self.device.cast
        self.addCleanup(CastListener.found_devices.clear)
        return self.backend_class({"identifier": DEVICE}, bus=MagicMock())

    def finish_track(self):
        self.device.send("IDLE", idle_reason="FINISHED")

    def fail_track(self):
        self.device.send("IDLE", idle_reason="ERROR")

    def fail_next_start(self):
        self.device.fail_next = True

    def late_event_from(self, uri):
        self.device.send("IDLE", uri=uri, idle_reason="FINISHED")

    @pytest.mark.xfail(strict=True, reason="OpenVoiceOS/ovos-media-plugin-chromecast#55: "
                                           "a late IDLE of the old track is reported with the new uri")
    def test_late_event_carries_earlier_uri(self):
        super().test_late_event_carries_earlier_uri()


_ChromecastHarness.__test__ = False  # __init_subclass__ sets it on every subclass


class TestChromecastAudioConformance(_ChromecastHarness):
    backend_class = ChromecastOCPAudioService
    content_type = "audio/mpeg"


class TestChromecastVideoConformance(_ChromecastHarness):
    backend_class = ChromecastOCPVideoService
    content_type = "video/mp4"
    uri_a = "http://example.com/a.mp4"
    uri_b = "http://example.com/b.mp4"
