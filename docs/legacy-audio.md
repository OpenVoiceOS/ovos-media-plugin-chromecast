# Legacy ovos-audio
<!-- agent-hint
covers: the mycroft.plugin.audioservice entry point, its config and how it reports playback to ovos-audio
source: pyproject.toml, ovos_media_plugin_chromecast/audio.py
generated: no
verify: python3 docs/check_examples.py
see: limits.md
-->

This page tells you how to use the plugin with the legacy `ovos-audio` service instead of ovos-media.

## Example

```json
{
  "Audio": {
    "default-backend": "chromecast-living-room-tv",
    "backends": {
      "chromecast-living-room-tv": {"type": "ovos_chromecast", "identifier": "Living Room TV", "active": true}
    }
  }
}
```

## Steps

1. Install the plugin in the environment of `ovos-audio`.
2. Add one entry under `Audio.backends` with `"type": "ovos_chromecast"` and the device name in `identifier`. `ovos-chromecast-autoconfigure` writes this entry for the default device.
3. To make the device the default of `ovos-audio`, set `Audio.default-backend` to the entry name. The command does not set it.
4. Restart `ovos-audio`.

The [OVOS technical manual](https://openvoiceos.github.io/beta-technical-manual/media-plugins/) tells how `ovos-audio` and the classic OCP plugin select an entry.

## Reference

| Item | Value |
| :--- | :--- |
| Entry-point group | `mycroft.plugin.audioservice` |
| Entry-point name | `ovos_chromecast` |
| Module | `ovos_media_plugin_chromecast.audio` |
| Accepted `type` values | `chromecast`, `ovos_chromecast` |
| `active` default | `true` |
| Keys | `identifier` (required) |

`load_service` makes one `ChromecastAudioService` for each active entry of an accepted type. When no entry matches, it logs `No Chromecast backends have been configured`. An entry with no `identifier` makes `load_service` fail, so no entry loads.

## Events to legacy calls

`ChromecastAudioService` wraps the audio backend and turns its events into legacy calls.

| Event | No `stop()` from `ovos-audio` | After a `stop()` from `ovos-audio` |
| :--- | :--- | :--- |
| `TRACK_START` | `_track_start_callback(name)` | a late start is dropped ([Playback events](events.md)) |
| `END_OF_MEDIA` | `_track_start_callback(None)` | no call |
| `STOPPED` | `_track_start_callback(None)` | no call |
| `ERROR` | `ocp_error()`, then `_track_start_callback(None)` | `ocp_error()` |
| `PAUSED` | no call | no call |
| `RESUMED` | no call | no call |

With no callback set, the service calls `ocp_stop()` in place of `_track_start_callback(None)`. The `name` value is the device name. The `stop()` record ends at the next `load_track()` or `play()`. The service drops an end, a stop or an error of a track that a later load replaced.

So a stop in the Cast app ends the track in `ovos-audio`. A pause or a resume in the Cast app does not reach `ovos-audio`.

## Playlists and commands

The service casts only the first track of a list ([#84](https://github.com/OpenVoiceOS/ovos-media-plugin-chromecast/issues/84)). `next()` and `previous()` log an error and do nothing. `play()` ignores `repeat`.

`stop()` returns no value. So `ovos-audio` does not publish its stopped state after a stop, and sends no `mycroft.stop.handled` message. See [Known limits](limits.md).

---
[← Playback events](events.md) · [Home](index.md) · [Known limits →](limits.md)
