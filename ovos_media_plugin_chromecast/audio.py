from ovos_plugin_manager.templates.audio import AudioBackend
from ovos_plugin_manager.templates.media import PlaybackEvent
from ovos_utils.log import LOG

from ovos_media_plugin_chromecast.media import ChromecastOCPAudioService


class ChromecastAudioService(AudioBackend):
    """
        Chromecast Audio backend - old style plugin for ovos-audio (not
        ovos-media). Wraps the MediaBackend v2 ``ChromecastOCPAudioService``.
        ``TRACK_START`` calls the track start callback with the track name.
        The end of the loaded track calls it with ``None`` (``ocp_stop()``
        when no callback is set): ``END_OF_MEDIA``, a ``STOPPED`` that the
        host did not ask for, and ``ERROR`` after ``ocp_error()``.
    """

    def __init__(self, config, bus, name='chromecast'):
        super().__init__(config, bus, name)
        self.chromecast = ChromecastOCPAudioService(self.config, bus=self.bus)
        self.chromecast.bind_event_reporter(self._on_chromecast_event)
        # stop() of the host since the last load_track() or play()
        self._host_stopped = False

    def _on_chromecast_event(self, event, **data):
        if event == PlaybackEvent.TRACK_START:
            if self._track_start_callback:
                self._track_start_callback(
                    self.track_info().get('name', f"{self.chromecast.identifier} Chromecast"))
            return
        if event not in (PlaybackEvent.END_OF_MEDIA, PlaybackEvent.STOPPED,
                         PlaybackEvent.ERROR):
            return
        # The v2 service reports the end of a replaced track with the
        # uri of that track, and a v2 host drops it by uri.
        if data["uri"] != self.chromecast.uri:
            return
        # After its own stop() ovos-audio sets self.current to None, so a
        # callback with None would raise there.
        if event == PlaybackEvent.STOPPED and self._host_stopped:
            return
        if event == PlaybackEvent.ERROR:
            self.ocp_error()
        if self._track_start_callback:
            self._track_start_callback(None)
        else:
            self.ocp_stop()

    def supported_uris(self):
        return self.chromecast.supported_uris()

    def load_track(self, uri):
        self._host_stopped = False
        super().load_track(uri)
        return self.chromecast.load_track(uri)

    def play(self, repeat=False):
        self._host_stopped = False
        self.chromecast.play()

    def stop(self):
        self._host_stopped = True
        self.chromecast.stop()

    def pause(self):
        self.chromecast.pause()

    def resume(self):
        self.chromecast.resume()

    def next(self):
        LOG.error("Chromecast does not support 'next'")

    def previous(self):
        LOG.error("Chromecast does not support 'previous'")

    def lower_volume(self):
        self.chromecast.lower_volume()

    def restore_volume(self):
        self.chromecast.restore_volume()

    def track_info(self):
        """ Extract info of current track. """
        return self.chromecast.meta

    def get_track_length(self) -> int:
        """
        getting the duration of the audio in milliseconds
        """
        # we only can estimate how much we already played as a minimum value
        return self.chromecast.get_track_length()

    def get_track_position(self) -> int:
        """
        get current position in milliseconds
        """
        return self.chromecast.get_track_position()

    def set_track_position(self, milliseconds):
        """
        go to position in milliseconds
          Args:
                milliseconds (int): number of milliseconds of final position
        """
        self.chromecast.set_track_position(milliseconds)


def load_service(base_config, bus):
    backends = base_config.get('backends', {})
    services = [(b, backends[b]) for b in backends
                if backends[b].get('type') in ['chromecast', 'ovos_chromecast'] and
                backends[b].get('active', True)]
    instances = [ChromecastAudioService(s[1], bus, s[0]) for s in services]
    if len(instances) == 0:
        LOG.warning("No Chromecast backends have been configured")
    return instances
