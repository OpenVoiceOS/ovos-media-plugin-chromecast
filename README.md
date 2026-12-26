# ovos-media-plugin-chromecast
<!-- agent-hint
covers: what the plugin does, install, the smallest working config, links into docs/
source: pyproject.toml, ovos_media_plugin_chromecast/media.py, ovos_media_plugin_chromecast/autoconfigure.py
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This plugin casts `http` and `https` media URLs to a Chromecast with `pychromecast`. The Chromecast fetches and plays the stream. [ovos-media](https://github.com/OpenVoiceOS/ovos-media) loads the plugin as a remote audio backend or a remote video backend. The legacy [ovos-audio](https://github.com/OpenVoiceOS/ovos-audio) service loads it as an audio service.

## Install

```bash
uv pip install --prerelease=allow ovos-media-plugin-chromecast
```

The stable release on PyPI needs `ovos-plugin-manager` below 3.0. The code that these pages describe is in the prereleases, so the command allows them.

Install the plugin in the Python environment that runs ovos-media or ovos-audio, then restart that service. The Chromecast must be on, on the same local network. See [System requirements](docs/requirements.md).

## Configuration

`ovos-chromecast-autoconfigure` finds the devices and writes their entries to your `mycroft.conf`. It writes an audio entry and a video entry for each device.

Keep only one `media` entry for this plugin. With more than one Chromecast backend in one process, only one backend gets the device events ([#58](https://github.com/OpenVoiceOS/ovos-media-plugin-chromecast/issues/58)). A second backend can also fail to load (see [Known limits](docs/limits.md)).

This audio config loads one Chromecast and makes it the first choice. `Living Room TV` is the name that the Chromecast announces. The `preferred_audio_services` key is optional. Without it, ovos-media puts a local audio backend before the Chromecast.

```json
{
  "media": {
    "preferred_audio_services": ["chromecast-living-room-tv"],
    "audio_players": {
      "chromecast-living-room-tv": {
        "module": "ovos-media-audio-plugin-chromecast",
        "identifier": "Living Room TV"
      }
    }
  }
}
```

For video, use `video_players`, `preferred_video_services` and the module `ovos-media-video-plugin-chromecast`.

| Key | Default | Effect |
| :--- | :--- | :--- |
| `module` | none (required) | The entry-point name of the backend. ovos-media reads it. |
| `identifier` | none (required) | The friendly name of the Chromecast. |

ovos-media loads a remote backend only from an entry. The name in `preferred_audio_services` is the key of that entry or one of its aliases.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Index](docs/index.md) | The reading order of all pages |
| [System requirements](docs/requirements.md) | The device, the network and what the tests cover |
| [Configuration](docs/configuration.md) | The entry points, the config keys and the autoconfigure command |
| [Playback events](docs/events.md) | Which `PlaybackEvent` the plugin reports, and when |
| [Legacy ovos-audio](docs/legacy-audio.md) | The config and behaviour with `ovos-audio` |
| [Known limits](docs/limits.md) | What does not work, with links to the issues |
| [OVOS technical manual: media plugins](https://openvoiceos.github.io/beta-technical-manual/media-plugins/) | This plugin next to the other playback backends |

## License

Apache-2.0. See [LICENSE](LICENSE).
