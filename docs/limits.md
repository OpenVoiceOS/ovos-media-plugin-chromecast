# Known limits
<!-- agent-hint
covers: the known limits of the chromecast plugin, each with its open issue or its code line
source: ovos_media_plugin_chromecast/media.py, ovos_media_plugin_chromecast/ccast.py, ovos_media_plugin_chromecast/audio.py, gh issue list -R OpenVoiceOS/ovos-media-plugin-chromecast
generated: no
verify: f=ovos_media_plugin_chromecast/media.py; grep -q 'MediaStatusListener.track_changed_callback = self.on_track_start' $f && grep -q 'self.found_devices.get(cast_info.friendly_name)' ovos_media_plugin_chromecast/ccast.py && grep -q 'self.cast.volume_down()' $f && sed -n '/def _stop/,/def pause/p' $f | grep -q 'self.cast.media_controller.is_playing:' && grep -q 'self.cast.media_controller.is_paused:' $f && grep -q 'CastListener.stop_discovery()' $f
see: index.md
-->

This page lists the limits of the plugin that a user can meet, and the issue that tracks each one.

## Example

```bash
gh issue list -R OpenVoiceOS/ovos-media-plugin-chromecast --state open
```

This command prints the open issues of the repository.

## Limits

| Limit | Where | Issue |
| :--- | :--- | :--- |
| The plugin knows a track only by its `content_id`. A late `IDLE`, a reconnect or a replay of the same URI can report an event for the wrong track. | `MediaStatusListener.new_media_status` | [#55](https://github.com/OpenVoiceOS/ovos-media-plugin-chromecast/issues/55) |
| The legacy `play()` raises `TypeError`, because `load_track` never gives the URI to the wrapped backend. | `ChromecastAudioService` | [#54](https://github.com/OpenVoiceOS/ovos-media-plugin-chromecast/issues/54) |
| `stop()` while the track is paused does nothing and reports no `STOPPED`, because `_stop` sends the stop command only when `media_controller.is_playing` is true, and it is false during a pause. | `ChromecastBaseService._stop` | [#66](https://github.com/OpenVoiceOS/ovos-media-plugin-chromecast/issues/66) |
| `stop()` between the `IDLE` status of the old track and the `BUFFERING` status of the next track does nothing, because of the same `is_playing` condition. The next track then plays and no `STOPPED` is reported. | `ChromecastBaseService._stop` | [#67](https://github.com/OpenVoiceOS/ovos-media-plugin-chromecast/issues/67) |
| With `pychromecast` 14, `stop()`, `pause()`, `resume()` and `set_track_position()` raise `AttributeError`: the plugin reads `media_controller.is_playing` and `is_paused`, and `pychromecast` 14 has neither. | `ChromecastBaseService._stop`, `pause`, `resume`, `set_track_position` | [#70](https://github.com/OpenVoiceOS/ovos-media-plugin-chromecast/issues/70) |
| The status callbacks are class attributes of `MediaStatusListener`. Each backend that loads replaces them, so only the last backend gets device events. `ovos-chromecast-autoconfigure` writes an audio and a video entry for each device, so this applies to a normal setup. | `ChromecastBaseService.__init__` | none |
| `remove_cast` does not remove a lost device from `found_devices`. | `CastListener.remove_cast` | none |
| `shutdown()` of one backend stops the shared device discovery for all backends. | `ChromecastBaseService.shutdown` | none |
| Ducking lowers the volume by one `volume_down()` step and raises it by one `volume_up()` step. It does not restore the exact earlier volume. | `lower_volume`, `restore_volume` | none |
| `play()` raises `RuntimeError` when the device is not found, and `cast.wait()` blocks until the device is ready. | `ChromecastBaseService.play` | none |
| The position is the time since `TRACK_START`. It does not stop during a pause, and a seek does not change it. | `get_track_position` | none |
| Real playback needs a Chromecast on the local network. The tests use fake `pychromecast` modules. | [System requirements](requirements.md) | none |

---
[← Legacy ovos-audio](legacy-audio.md) · [Home](index.md)
