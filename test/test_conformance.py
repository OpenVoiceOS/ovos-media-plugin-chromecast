"""MediaBackend v2 conformance of the Chromecast backends (ovoscope harness).

The fake device is the MagicMock of the other tests. Its media controller
feeds the real ``MediaStatusListener`` the status updates that a Chromecast
sends for each command.
"""
import queue
import threading
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from ovoscope.media_backend import MediaBackendConformanceHarness
from ovos_plugin_manager.templates.media import PlaybackEvent
from ovos_utils.log import LOG

from ovos_media_plugin_chromecast.ccast import CastListener, MediaStatusListener
from ovos_media_plugin_chromecast.media import (
    ChromecastOCPAudioService,
    ChromecastOCPVideoService,
)

DEVICE = "Living Room TV"


class _FakeCast:
    """A MagicMock cast whose media controller reports to a status listener.

    Statuses reach the listener in order on one worker thread, as on the
    pychromecast socket thread. ``play_media`` returns at once, because
    pychromecast sends LOAD with no wait. ``stop``, ``pause`` and ``play``
    return after their status, because pychromecast waits for the response.
    """

    def __init__(self, content_type):
        self.content_type = content_type
        self.listener = MediaStatusListener(DEVICE, None)
        self.uri = None
        self.session_id = 0
        self.fail_next = False
        self.queue = queue.Queue()
        self.hold_next_load = False
        self.hold_after_idle = False  # let the IDLE of the next load-over through, hold the rest
        self.held = threading.Event()  # set when the worker holds the statuses after that IDLE
        self.closed = False
        self.lock = threading.Lock()
        self.released = threading.Event()
        self.released.set()
        self.cast = MagicMock()
        mc = self.cast.media_controller
        mc.status = SimpleNamespace(player_is_playing=False, player_is_paused=False,
                                     media_session_id=None)
        mc.play_media.side_effect = self._play_media
        mc.stop.side_effect = lambda: self._command("IDLE", idle_reason="CANCELLED")
        mc.pause.side_effect = lambda: self._command("PAUSED")
        mc.play.side_effect = lambda: self._command("PLAYING")
        threading.Thread(target=self._deliver, daemon=True).start()

    def _deliver(self):
        while (job := self.queue.get()) is not None:
            self.released.wait()
            try:
                job()
            except Exception:
                LOG.exception("status callback failed")
            finally:
                self.queue.task_done()

    def _hold(self):
        with self.lock:
            if not self.closed:
                self.released.clear()
                self.held.set()

    def close(self):
        with self.lock:
            self.closed = True
            self.released.set()
        self.queue.put(None)

    def _status(self, player_state, uri, session_id, idle_reason):
        mc = self.cast.media_controller
        mc.status.player_is_playing = player_state in ("PLAYING", "BUFFERING")
        mc.status.player_is_paused = player_state == "PAUSED"
        mc.status.media_session_id = session_id
        self.listener.new_media_status(SimpleNamespace(
            player_state=player_state, content_id=uri,
            media_session_id=session_id, content_type=self.content_type,
            duration=120.0, images=[], idle_reason=idle_reason))

    def send(self, player_state, uri=None, session_id=None, idle_reason=None):
        """Queue one status. ``uri`` and ``session_id`` default to the current track."""
        args = (player_state, uri or self.uri,
                self.session_id if session_id is None else session_id, idle_reason)
        self.queue.put(lambda: self._status(*args))

    def _command(self, player_state, idle_reason=None):
        self.send(player_state, idle_reason=idle_reason)
        self.drain()

    def drain(self):
        self.released.set()
        self.queue.join()

    def _play_media(self, uri, mime, **kwargs):
        if self.fail_next:
            self.fail_next = False
            self.queue.put(lambda: self.listener.load_media_failed(self.session_id + 1, 104))
            return
        mc = self.cast.media_controller
        if mc.status.player_is_playing or mc.status.player_is_paused:
            if self.hold_next_load:
                # the statuses of this load come after the next command
                self.hold_next_load = False
                self.released.clear()
            # the old session ends with its own content_id
            self.send("IDLE", idle_reason="INTERRUPTED")
            if self.hold_after_idle:
                self.hold_after_idle = False
                self.queue.put(self._hold)
        self.uri = uri
        self.session_id += 1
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
    CHECK_FAILED_START_WHILE_PLAYING = True
    CHECK_STOP_BEFORE_START = True
    CHECK_STOP_WHILE_PAUSED = True
    CHECK_REPLAY = True
    REQUIRE_STOPPED = True
    REQUIRE_PAUSED = True
    LATE_EVENT_IS_REPORTED = True

    def make_backend(self):
        self.device = _FakeCast(self.content_type)
        self.addCleanup(self.device.close)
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
        # A real late IDLE carries the last content_id (the new track) and
        # the session id of the old track. The listener reads no session id.
        self.device.send("IDLE", session_id=self.device.session_id - 1,
                         idle_reason="FINISHED")

    def settle(self):
        self.device.drain()

    def hold_next_start(self):
        # the device sends no status, so it has no media session, until release_start()
        self.addCleanup(self.release_start)
        self.device.released.clear()

    def release_start(self):
        self.device.released.set()

    def test_stop_during_track_switch_reports_only_stopped(self):
        self.device.hold_next_load = True
        super().test_stop_during_track_switch_reports_only_stopped()

    def test_stop_while_paused_reports_stopped(self):
        self.start(self.uri_a)
        self.backend.pause()
        self.settle()
        mark = self.recorder.mark()
        self.backend.stop()
        self.settle()
        self.assertTrue(self.device.cast.media_controller.stop.called,
                        "stop() while paused did not send the stop command")
        events = self.recorder.since(mark)
        self.assertEqual([(e, d.get("uri")) for e, d in events],
                         [(PlaybackEvent.STOPPED, self.uri_a)],
                         f"after stop(): {self._describe(events)}")

    def test_stop_between_idle_and_buffering_reports_stopped(self):
        self.start(self.uri_a)
        self.device.hold_after_idle = True
        self.assertTrue(self.backend.load_track(self.uri_b))
        self.backend.play()
        # the IDLE is delivered; BUFFERING and PLAYING are held
        self.assertTrue(self.device.held.wait(self.event_timeout), "the load-over was not held")
        mark = self.recorder.mark()
        self.backend.stop()
        self.settle()  # delivers BUFFERING and PLAYING
        self.assertTrue(self.device.cast.media_controller.stop.called,
                        "stop() between IDLE and BUFFERING did not send the stop command")
        events = self.recorder.since(mark)
        names = [e for e, _ in events]
        if PlaybackEvent.TRACK_START in names:
            self.assertIn(PlaybackEvent.STOPPED,
                          names[names.index(PlaybackEvent.TRACK_START):],
                          f"after stop(): {self._describe(events)}")

    @pytest.mark.xfail(strict=True, reason="OpenVoiceOS/ovos-media-plugin-chromecast#55: "
                                           "a late IDLE of the old track is reported with the new uri")
    def test_late_event_carries_earlier_uri(self):
        super().test_late_event_carries_earlier_uri()

    @pytest.mark.xfail(strict=True, reason="OpenVoiceOS/ovos-media-plugin-chromecast#65: "
                                           "a failed load while a track plays reports the ERROR with the old uri")
    def test_failed_start_while_playing_names_new_track(self):
        super().test_failed_start_while_playing_names_new_track()

    @pytest.mark.xfail(strict=True, reason="OpenVoiceOS/ovos-media-plugin-chromecast#73: "
                                           "a stop() before the device has a media session is lost")
    def test_stop_before_track_start_reports_only_stopped(self):
        super().test_stop_before_track_start_reports_only_stopped()


_ChromecastHarness.__test__ = False  # __init_subclass__ sets it on every subclass


class TestChromecastAudioConformance(_ChromecastHarness):
    backend_class = ChromecastOCPAudioService
    content_type = "audio/mpeg"


class TestChromecastVideoConformance(_ChromecastHarness):
    backend_class = ChromecastOCPVideoService
    content_type = "video/mp4"
    uri_a = "http://example.com/a.mp4"
    uri_b = "http://example.com/b.mp4"
