# Playback events
<!-- agent-hint
covers: which PlaybackEvent the chromecast backends report, and the device status behind each one
source: ovos_media_plugin_chromecast/ccast.py:MediaStatusListener.new_media_status, ovos_media_plugin_chromecast/media.py:ChromecastBaseService
generated: no
verify: f=ovos_media_plugin_chromecast/ccast.py; grep -q 'status.idle_reason == "FINISHED"' $f && grep -q 'status.idle_reason == "ERROR"' $f && grep -q 'status.player_state in ("PLAYING", "BUFFERING")' $f && grep -q 'def load_media_failed' $f && grep -q 'self.report(PlaybackEvent.STOPPED, uri=uri)' ovos_media_plugin_chromecast/media.py && grep -q 'self.report(PlaybackEvent.PAUSED)' ovos_media_plugin_chromecast/media.py
see: legacy-audio.md
-->

This page tells you which `PlaybackEvent` the ovos-media backends of this plugin report, and which device status causes each one. The legacy `ovos_chromecast` service wraps the audio backend; see [Legacy ovos-audio](legacy-audio.md).

## Example

A track that plays to its end gives this sequence:

```text
load_track(uri)  -> stores the uri, returns True, reports nothing
play()           -> play_media(uri) on the device, reports nothing
device status PLAYING, content_id = uri  -> TRACK_START(uri)
device status IDLE, idle_reason FINISHED -> END_OF_MEDIA(uri)
```

A track that a user stops in the Cast app gives `STOPPED(uri)`, also with no call to `stop()`.

## How the plugin reports

The device sends a media status on each change. `MediaStatusListener` receives it on the status thread of `pychromecast` and calls the backend. The command methods (`play`, `pause`, `resume`, `stop`) only send the command and report nothing. Thus the plugin reports a pause, a resume or a stop from the Cast app the same way as one from OVOS.

The plugin never sends playback state on the message bus. It calls `self.report(...)` or `self.report_track_end(...)` from `ovos-plugin-manager`. The ovos-media page [Backend events](https://github.com/OpenVoiceOS/ovos-media/blob/dev/docs/backend-events.md) tells what the daemon does with each event.

The backend ignores every status until `play()` sets `is_playing`. For a start, a pause, a resume, a stop and an end, it also ignores a status from a device with another name. An error has no such check: an error status from another Chromecast is reported too, and when it has no `content_id` the report names the loaded track. Only a start checks the content type: the video backend ignores an audio start, and the audio backend ignores a video start.

## Reference

| Event | Device status | Code |
| :--- | :--- | :--- |
| `TRACK_START` | `PLAYING` or `BUFFERING` with a new `content_id` that equals the loaded URI | `on_track_start` |
| `PAUSED` | Change from playing to `PAUSED`. It has no `uri`. | `on_track_paused` |
| `RESUMED` | Change from `PAUSED` to playing. It has no `uri`. | `on_track_resumed` |
| `END_OF_MEDIA` | `IDLE` with `idle_reason` `FINISHED` | `on_track_end` |
| `ERROR` | `IDLE` with `idle_reason` `ERROR`, or a failed load (`load_media_failed`). Payload: the status data as text. | `on_track_error` |
| `STOPPED` | `IDLE` with another reason, after playing or paused: a stop from OVOS or from the Cast app | `on_track_stopped` |

### Replaced and changed tracks

When an end or an error names a track that a later `load_track` replaced, the plugin reports `END_OF_MEDIA` or `ERROR` with the URI of the replaced track. The current track keeps its state, and ovos-media drops the event as stale.

When the device starts a `content_id` that is not the loaded URI, for example a cast from another app, the plugin reports the end of its own track and no `TRACK_START`.

---
[← Configuration](configuration.md) · [Home](index.md) · [Legacy ovos-audio →](legacy-audio.md)
