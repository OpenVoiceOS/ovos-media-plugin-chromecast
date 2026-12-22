# Legacy ovos-audio
<!-- agent-hint
covers: the mycroft.plugin.audioservice entry point, its config and how it reports playback to ovos-audio
source: pyproject.toml, ovos_media_plugin_chromecast/audio.py:load_service, ovos_media_plugin_chromecast/audio.py:ChromecastAudioService
generated: no
verify: grep -q '^ovos_chromecast = "ovos_media_plugin_chromecast.audio"' pyproject.toml && grep -q "in \['chromecast', 'ovos_chromecast'\]" ovos_media_plugin_chromecast/audio.py && grep -q "backends\[b\].get('active', True)" ovos_media_plugin_chromecast/audio.py && grep -q 'return self.chromecast.load_track(uri)' ovos_media_plugin_chromecast/audio.py && python3 -c "import json,re; [json.loads(b) for b in re.findall(r'\x60\x60\x60json\n(.*?)\x60\x60\x60', open('docs/legacy-audio.md').read(), re.S)]"
see: limits.md
-->

This page tells you how to use the plugin with the legacy `ovos-audio` service instead of ovos-media.

## Example

```json
{
  "Audio": {
    "backends": {
      "chromecast-living-room-tv": {"type": "ovos_chromecast", "identifier": "Living Room TV", "active": true}
    }
  }
}
```

## Steps

1. Install the plugin in the environment of `ovos-audio`.
2. Add a backend entry with `"type": "ovos_chromecast"` (or `"chromecast"`) and the device name in `identifier`. `ovos-chromecast-autoconfigure` writes this entry for the default device.
3. Restart ovos-audio.

## Reference

| Item | Value |
| :--- | :--- |
| Entry-point group | `mycroft.plugin.audioservice` |
| Entry-point name | `ovos_chromecast`, which points to the module `ovos_media_plugin_chromecast.audio` |
| Loader | `load_service(base_config, bus)` makes one `ChromecastAudioService` for each matching entry in `backends` |
| Accepted `type` values | `chromecast`, `ovos_chromecast` |
| `active` default | `true` |
| Keys | `identifier` (required) |

When no entry matches, `load_service` logs `No Chromecast backends have been configured` and returns no service.

`ChromecastAudioService` wraps a `ChromecastOCPAudioService` and binds its own reporter. `load_track(uri)` runs the `AudioBackend` load and then loads the URI into the wrapped backend. `play()` casts the URI of the wrapped backend. It turns four events into legacy calls:

| Event | Legacy call |
| :--- | :--- |
| `TRACK_START` | `_track_start_callback(name)` |
| `END_OF_MEDIA` | `_track_start_callback(None)`, or `ocp_stop()` when no callback is set |
| `STOPPED` after the `stop()` of the host | no call |
| `STOPPED` from the device side (the Cast app or another controller) | `_track_start_callback(None)`, or `ocp_stop()` when no callback is set |
| `ERROR` after the `stop()` of the host | `ocp_error()` |
| `ERROR` | `ocp_error()`, then `_track_start_callback(None)`, or `ocp_stop()` when no callback is set |

The service records each `stop()` of the host, and clears the record at the next `load_track()` or `play()`. While the record is set, no event calls `_track_start_callback(None)` or `ocp_stop()`, because ovos-audio no longer has a current service. An `ERROR` still calls `ocp_error()`. `ocp_error()` clears the track, so the `ocp_stop()` that ovos-audio calls at the end of the track sends no more messages. It does not pass on an end, a stop or an error of a track that a newer load replaced. It passes no other event to ovos-audio. After its own `stop()`, ovos-audio does the bookkeeping itself. `next()` and `previous()` log an error and do nothing.

---
[← Playback events](events.md) · [Home](index.md) · [Known limits →](limits.md)
