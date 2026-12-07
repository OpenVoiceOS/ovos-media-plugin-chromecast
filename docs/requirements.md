# System requirements
<!-- agent-hint
covers: the Chromecast device and network that real playback needs, the URI schemes, and what the tests cover
source: ovos_media_plugin_chromecast/ccast.py:CastListener, ovos_media_plugin_chromecast/media.py:ChromecastBaseService
generated: no
verify: grep -q "return \['http', 'https'\]" ovos_media_plugin_chromecast/media.py && grep -q 'pychromecast.discovery.CastBrowser' ovos_media_plugin_chromecast/ccast.py && grep -q "or 'audio/mp3'" ovos_media_plugin_chromecast/media.py && grep -q 'sys.modules\["pychromecast"\]' test/conftest.py
see: configuration.md
-->

This page tells you what the network and the device need before the plugin can cast a track.

## Example

```bash
ovos-chromecast-autoconfigure
```

On a network with one Chromecast, the command prints lines of this form. The name and the address come from your device.

```text
Scanning...
    - Found Chromecast: Living Room TV - 192.168.1.40:8009

Found devices: ['Living Room TV']
```

When the command prints `ERROR: no chromecast devices found`, the device is off, or mDNS does not reach it.

## Steps

1. Turn on the Chromecast, and connect it to the same local network as the OVOS device.
2. Let mDNS (multicast DNS) traffic pass between the two. The plugin finds devices with `zeroconf`. A guest network or a firewall that blocks multicast stops the discovery.
3. Install the plugin in the same Python environment as ovos-media or ovos-audio.
4. Run `ovos-chromecast-autoconfigure`. See [Configuration](configuration.md).

## Reference

### What runs where

The plugin decodes no media. It sends the URL to the Chromecast with `media_controller.play_media`, and the Chromecast fetches the stream itself. Thus the Chromecast must reach the URL. A URL on `localhost` of the OVOS device does not play.

| Item | Value | Source |
| :--- | :--- | :--- |
| Device discovery | `zeroconf` and `pychromecast.discovery.CastBrowser`, started when each backend loads | `CastListener.start_browser` |
| Device match | The friendly name of the device must equal `identifier` | `ChromecastBaseService.cast` |
| URI schemes | `http`, `https`, only after the device is found; else none | `supported_uris()` |
| MIME type | From the file extension of the URL (`mimetypes.guess_type`), else `audio/mp3` | `play()` |
| Seek | yes (`can_seek = True`) | `ChromecastBaseService` |
| Pause | yes (`can_pause = True`) | `ChromecastBaseService` |
| Python dependencies | `ovos-config`, `ovos-plugin-manager>=3.2.4a1,<4.0.0`, `pychromecast`, `zeroconf` | `pyproject.toml` |

## What the tests cover

The tests in `test/` put fake `pychromecast` and `zeroconf` modules in `sys.modules` (`test/conftest.py`). They feed media status objects to `MediaStatusListener` by hand and check the events. No test finds or plays on a real Chromecast.

`test/test_conformance.py` runs the [MediaBackend conformance harness](https://github.com/OpenVoiceOS/ovoscope/blob/dev/docs/media-backend-conformance.md) of ovoscope against the audio and the video backend.

---
[Home](index.md) · [Configuration →](configuration.md)
