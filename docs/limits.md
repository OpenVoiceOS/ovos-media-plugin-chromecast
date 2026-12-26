# Known limits
<!-- agent-hint
covers: the known limits of the chromecast plugin, each with the code that causes it and its issue
source: ovos_media_plugin_chromecast/media.py, ovos_media_plugin_chromecast/ccast.py, ovos_media_plugin_chromecast/audio.py
generated: no
verify: python3 docs/check_examples.py
see: index.md
-->

This page lists the limits of the plugin that a user can meet. A row with `none` has no issue.

## One backend in one process

Use one Chromecast backend in one process: one entry under `media` for ovos-media, or one `Audio.backends` entry for `ovos-audio`. The first two rows below give the reasons.

| Limit | Where | Issue |
| :--- | :--- | :--- |
| All backends share the status callbacks. Only the backend that is constructed last gets the device events. | `ChromecastBaseService.__init__` | [#58](https://github.com/OpenVoiceOS/ovos-media-plugin-chromecast/issues/58) |
| A second backend restarts the shared discovery. `stop_discovery()` of `pychromecast` 14 closes the `zeroconf` instance that the restart uses again. So the second backend can fail to load, and discovery can stop. This comes from the source, and no test runs it with the real libraries. | `CastListener.start_browser` | none |

## Device and discovery

| Limit | Where | Issue |
| :--- | :--- | :--- |
| A lost device stays in the list of found devices. One `shutdown()` stops the discovery for all backends. | `CastListener.remove_cast` | [#59](https://github.com/OpenVoiceOS/ovos-media-plugin-chromecast/issues/59) |
| `play()` raises `RuntimeError` when the device is not found. It waits with no time limit until a found device is ready. | `ChromecastBaseService.play` | none |

## Playback

| Limit | Where | Issue |
| :--- | :--- | :--- |
| The plugin knows a track only by its `content_id`. A late `IDLE`, a reconnect or a replay of the same URI can give an event for the wrong track, or none. | `MediaStatusListener.new_media_status` | [#55](https://github.com/OpenVoiceOS/ovos-media-plugin-chromecast/issues/55) |
| An error status from another Chromecast is reported as an `ERROR` of this backend. | `ChromecastBaseService.on_track_error` | [#62](https://github.com/OpenVoiceOS/ovos-media-plugin-chromecast/issues/62) |
| A failed load while a track plays reports `ERROR` for the old track. The failed track gets no event. | `MediaStatusListener.load_media_failed` | [#65](https://github.com/OpenVoiceOS/ovos-media-plugin-chromecast/issues/65) |
| A pause before the device has a media session is lost, and the track plays. | `ChromecastBaseService.pause` | [#88](https://github.com/OpenVoiceOS/ovos-media-plugin-chromecast/issues/88) |
| The position is the time since the track start. It does not stop during a pause, and a seek does not change it. | `ChromecastBaseService.get_track_position` | [#61](https://github.com/OpenVoiceOS/ovos-media-plugin-chromecast/issues/61) |
| Ducking is one `volume_down()` step of 0.1, and one `volume_up()` step. It can leave a volume that is not the earlier one. | `ChromecastBaseService.lower_volume` | [#60](https://github.com/OpenVoiceOS/ovos-media-plugin-chromecast/issues/60) |
| A URL with no known file extension goes to the device as `audio/mp3`. When the device reports that type, the video backend reports no `TRACK_START`. | `ChromecastBaseService.play` | none |

## Legacy ovos-audio

| Limit | Where | Issue |
| :--- | :--- | :--- |
| Only the first track of a list is cast. | `ChromecastAudioService` | [#84](https://github.com/OpenVoiceOS/ovos-media-plugin-chromecast/issues/84) |
| `play()` after `stop()` and `clear_list()` casts the last URI again. | `ChromecastAudioService.play` | [#85](https://github.com/OpenVoiceOS/ovos-media-plugin-chromecast/issues/85) |
| `stop()` returns no value, so `ovos-audio` does not publish its stopped state and sends no `mycroft.stop.handled`. | `ChromecastAudioService.stop` | none |
| `ovos-audio` calls `restore_volume()` after each stop, also the stop before the next play. Here that is one `volume_up()` step, so each stop raises the device volume. | `ChromecastAudioService.restore_volume` | none |

---
[← Legacy ovos-audio](legacy-audio.md) · [Home](index.md)
