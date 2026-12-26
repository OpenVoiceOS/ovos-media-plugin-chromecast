# Playback events
<!-- agent-hint
covers: which PlaybackEvent the chromecast backends report, and the device status behind each one
source: ovos_media_plugin_chromecast/ccast.py, ovos_media_plugin_chromecast/media.py
generated: no
verify: python3 docs/check_examples.py
see: legacy-audio.md
-->

This page tells you which `PlaybackEvent` the two media backends report, and which device status causes each one. The legacy service wraps the audio backend. See [Legacy ovos-audio](legacy-audio.md).

## Example

A track that plays to its end gives this sequence:

```text
load_track(uri)  -> stores the uri, returns True, reports nothing
play()           -> play_media on the device, reports nothing
device status PLAYING, content_id = uri  -> TRACK_START(uri)
device status IDLE, idle_reason FINISHED -> END_OF_MEDIA(uri)
```

A track that a user stops in the Cast app gives `STOPPED(uri)`, with no call to `stop()`.

## How the plugin reports

The device sends a media status on each change. `MediaStatusListener` receives it on the status thread of `pychromecast` and calls the backend. The command methods (`play`, `pause`, `resume`, `stop`) send a command and report nothing. So a pause or a stop from the Cast app gives the same report as one from OVOS.

The media backends send no playback state on the message bus. They call `self.report(...)` or `self.report_track_end(...)` of `ovos-plugin-manager`. The ovos-media page [Backend events](https://github.com/OpenVoiceOS/ovos-media/blob/dev/docs/backend-events.md) tells what ovos-media does with each event.

A backend ignores every status until `play()` runs, and again after the track ends.

## Reference

| Event | Device status | Handler |
| :--- | :--- | :--- |
| `TRACK_START` | `PLAYING` or `BUFFERING`, with a `content_id` that is the loaded URI and is not the last started one | `on_track_start` |
| `PAUSED` | A change from playing to `PAUSED`. It has no `uri`. | `on_track_paused` |
| `RESUMED` | A change from `PAUSED` to playing. It has no `uri`. | `on_track_resumed` |
| `END_OF_MEDIA` | `IDLE` with `idle_reason` `FINISHED` | `on_track_end` |
| `ERROR` | `IDLE` with `idle_reason` `ERROR`, or a failed load. The `error` value is the status data as text. | `on_track_error` |
| `STOPPED` | `IDLE` with another reason, after `PLAYING` or `PAUSED` | `on_track_stopped` |

### Device name and content type

The handlers for start, pause, resume, stop and end ignore a status from a device with another name. The error handler does not check the name ([#62](https://github.com/OpenVoiceOS/ovos-media-plugin-chromecast/issues/62)).

Only the start handler checks the content type. The video backend reports a start only when the device gives a content type without `audio` in it. The audio backend ignores a start with such a type.

### A stop before the track starts

A stop can come before the device confirms the start. `stop()` sends a stop command only when the device has a media session. The `MediaBackend` template of `ovos-plugin-manager` drops a `TRACK_START` that comes after such a stop, within 30 seconds and before the next `load_track()` or `play()`. It calls `_stop()` again, and that track ends with `STOPPED`.

### Replaced and changed tracks

An end, a stop or an error can name a track that a later `load_track` replaced. The plugin then reports `END_OF_MEDIA` or `ERROR` with the URI of the replaced track. The loaded track keeps its state.

The device can start a `content_id` that is not the loaded URI, for example a cast from another app. The plugin then reports the end of its own started track, and no `TRACK_START`.

---
[← Configuration](configuration.md) · [Home](index.md) · [Legacy ovos-audio →](legacy-audio.md)
