# AGENTS.md

## Purpose

Chromecast plugin. It casts `http` and `https` URLs to a Chromecast with `pychromecast`. It supplies a remote audio and a remote video backend for ovos-media (MediaBackend v2, `opm.media.audio` and `opm.media.video`), an audio service for the legacy ovos-audio (`mycroft.plugin.audioservice`), and a setup command.

## Map

| Path | Content |
| :--- | :--- |
| `ovos_media_plugin_chromecast/media.py` | `ChromecastBaseService`, `ChromecastOCPAudioService`, `ChromecastOCPVideoService` |
| `ovos_media_plugin_chromecast/ccast.py` | `CastListener` (mDNS discovery) and `MediaStatusListener` (device status to callbacks) |
| `ovos_media_plugin_chromecast/audio.py` | Legacy `ChromecastAudioService` and `load_service` |
| `ovos_media_plugin_chromecast/autoconfigure.py` | `ovos-chromecast-autoconfigure` |
| `ovos_media_plugin_chromecast/version.py` | Version block. The release automation writes it. |
| `test/` | Unit tests. `conftest.py` puts fake `pychromecast` and `zeroconf` modules in `sys.modules`. |
| `docs/` | User docs, start at `docs/index.md` |

## Setup and test

```bash
uv venv && uv pip install --python .venv/bin/python --prerelease=allow -e '.[test]'
.venv/bin/pytest test/
```

## Rules

- Never edit `version.py`.
- The ovos-media backends report playback only from the `MediaStatusListener` callbacks, through `self.report` and `self.report_track_end`. The command methods report nothing, and no code sends playback state on the bus.
- `stop()` belongs to the base class. Implement `_stop()`.
- Docs follow `docs/index.md`. A change to a config key or an event updates `docs/configuration.md` or `docs/events.md` in the same PR.
