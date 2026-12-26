# ovos-media-plugin-chromecast documentation
<!-- agent-hint
covers: the reading order of the docs and one line for each page
source: docs/
generated: no
verify: python3 docs/check_examples.py
see: ../README.md
-->

This plugin lets ovos-media and ovos-audio play `http` and `https` media on a Chromecast.

The plugin supplies 3 backends: `ovos-media-audio-plugin-chromecast`, `ovos-media-video-plugin-chromecast` and the legacy `ovos_chromecast`. It also installs the command `ovos-chromecast-autoconfigure`.

## Quickstart

```bash
uv pip install --prerelease=allow ovos-media-plugin-chromecast
ovos-chromecast-autoconfigure
```

The command writes an `audio_players` and a `video_players` entry for each Chromecast that it finds. Keep one of them, then restart ovos-media. [Configuration](configuration.md) gives the steps.

## Pages

| Page | What you get there |
| :--- | :--- |
| [System requirements](requirements.md) | The device, the network, the URI schemes and what the tests cover |
| [Configuration](configuration.md) | The entry points, the config keys and the autoconfigure command |
| [Playback events](events.md) | Which `PlaybackEvent` the plugin reports, and the device status behind each one |
| [Legacy ovos-audio](legacy-audio.md) | The `mycroft.plugin.audioservice` entry point, its config and its behaviour |
| [Known limits](limits.md) | What does not work, with links to the issues |

## Related pages in ovos-media

- [Playback backends](https://github.com/OpenVoiceOS/ovos-media/blob/dev/docs/backends.md)
- [Backend events](https://github.com/OpenVoiceOS/ovos-media/blob/dev/docs/backend-events.md)
- [Configuration reference](https://github.com/OpenVoiceOS/ovos-media/blob/dev/docs/configuration.md)
- [Ecosystem](https://github.com/OpenVoiceOS/ovos-media/blob/dev/docs/ecosystem.md)
