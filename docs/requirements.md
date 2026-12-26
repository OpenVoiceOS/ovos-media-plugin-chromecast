# System requirements
<!-- agent-hint
covers: the Chromecast device and network that playback needs, the URI schemes, and what the tests cover
source: ovos_media_plugin_chromecast/ccast.py, ovos_media_plugin_chromecast/media.py, pyproject.toml, test/
generated: no
verify: python3 docs/check_examples.py
see: configuration.md
-->

This page tells you what the network and the device need before the plugin can cast a track.

## Example

```bash
ovos-chromecast-autoconfigure
```

The command prints one `Found Chromecast:` line for each device, with its name, host and port. It prints `ERROR: no chromecast devices found` when it finds none. Then the device is off, or mDNS does not reach it.

## Steps

1. Turn on the Chromecast, and connect it to the same local network as the OVOS device.
2. Let mDNS (multicast DNS) traffic pass between the two. The plugin finds devices with `zeroconf`. A guest network or a firewall that blocks multicast stops the discovery.
3. Install the plugin in the same Python environment as ovos-media or ovos-audio.
4. Run `ovos-chromecast-autoconfigure`. See [Configuration](configuration.md).

## Reference

### What runs where

The plugin decodes no media. It sends the URL to the Chromecast with `media_controller.play_media`, and the Chromecast fetches the stream. So the Chromecast must reach the URL. A `localhost` URL of the OVOS device does not play.

| Item | Value | Source |
| :--- | :--- | :--- |
| Device discovery | `zeroconf` and `pychromecast.discovery.CastBrowser`, started when a backend loads | `CastListener.start_browser` |
| Device match | The friendly name of the device is exactly `identifier` | `ChromecastBaseService.cast` |
| URI schemes | `http`, `https`. None until the device is found. | `supported_uris()` |
| MIME type | From the file extension of the URL (`mimetypes.guess_type`), else `audio/mp3` | `play()` |
| Seek | `can_seek = True`. The plugin sends a seek only while the device plays. | `set_track_position()` |
| Pause | `can_pause = True` | `ChromecastBaseService` |
| Python dependencies | `ovos-config>=0.0.12,<4.0.0`, `ovos-plugin-manager>=3.2.4a1,<4.0.0`, `pychromecast`, `zeroconf` | `pyproject.toml` |

### Title and picture on the device

`load_track(uri, metadata)` takes a `title`, a `thumbnail` and a `duration` from `metadata`. ovos-media and the legacy service give no metadata. So the device gets its own name as the title, and no picture.

## What the tests cover

The tests in `test/` put fake `pychromecast` and `zeroconf` modules in `sys.modules` (`test/conftest.py`). They feed media status objects to the plugin by hand and check the events. Two tests use the real `MediaController` of the installed `pychromecast` for a pause with no media session (`test/test_pause_no_session.py`). One test reads the source of the installed `pychromecast` and checks the attribute names (`test/test_pychromecast_api.py`). No test finds or plays on a real Chromecast.

`test/test_conformance.py` runs the [MediaBackend conformance harness](https://github.com/OpenVoiceOS/ovoscope/blob/dev/docs/media-backend-conformance.md) of ovoscope against the audio and the video backend.

---
[Home](index.md) · [Configuration →](configuration.md)
