# Configuration
<!-- agent-hint
covers: the entry points, every config key that the plugin reads, and what ovos-chromecast-autoconfigure writes
source: pyproject.toml, ovos_media_plugin_chromecast/media.py, ovos_media_plugin_chromecast/autoconfigure.py
generated: no
verify: python3 docs/check_examples.py
see: events.md
-->

This page lists the entry points and the config keys of the plugin, and shows what `ovos-chromecast-autoconfigure` writes.

## Example

For one device that announces the name `Living Room TV`, the command writes these entries:

```json
{
  "media": {
    "audio_players": {
      "chromecast-living-room-tv": {
        "module": "ovos-media-audio-plugin-chromecast",
        "identifier": "Living Room TV",
        "aliases": ["Living Room TV"],
        "active": true
      }
    },
    "video_players": {
      "chromecast-living-room-tv": {
        "module": "ovos-media-video-plugin-chromecast",
        "identifier": "Living Room TV",
        "aliases": ["Living Room TV"],
        "active": true
      }
    }
  },
  "Audio": {
    "backends": {
      "chromecast-living-room-tv": {
        "type": "ovos_chromecast",
        "identifier": "Living Room TV",
        "active": true
      }
    }
  }
}
```

## Steps

1. Run `ovos-chromecast-autoconfigure`. It writes the user config, by default `~/.config/mycroft/mycroft.conf`.
2. Only the default device gets an `Audio.backends` entry. With more than one device, the command asks for the number of the default one.
3. Keep one entry under `media`. Delete the others, or set `"active": false` on each one. [Known limits](limits.md) gives the reason.
4. To use ovos-media, set the top-level key `enable_old_audioservice` to `false`. Then `ovos-audio` does not start its legacy audio service.
5. To make the device the first choice, add `preferred_audio_services` or `preferred_video_services` to the `media` block.
6. Restart ovos-media. It reads the `*_players` entries at start-up.

Each run of the command writes all the entries again, with `"active": true`. Do step 3 again after each run.

The entry key is `chromecast-` plus the device name in lower case, with spaces changed to `-`. The alias is the device name with `-` changed to spaces. A preferred list can name the key or the alias.

The backends are remote backends. ovos-media does not load a remote backend without a `*_players` entry. The ovos-media [Configuration reference](https://github.com/OpenVoiceOS/ovos-media/blob/dev/docs/configuration.md) describes the `media` block.

## Reference

### Entry-point names

| Group | Name | Object |
| :--- | :--- | :--- |
| `opm.media.audio` | `ovos-media-audio-plugin-chromecast` | `ovos_media_plugin_chromecast.media:ChromecastOCPAudioService` |
| `opm.media.video` | `ovos-media-video-plugin-chromecast` | `ovos_media_plugin_chromecast.media:ChromecastOCPVideoService` |
| `mycroft.plugin.audioservice` | `ovos_chromecast` | `ovos_media_plugin_chromecast.audio` |
| `console_scripts` | `ovos-chromecast-autoconfigure` | `ovos_media_plugin_chromecast.autoconfigure:main` |

### Plugin keys

| Key | Default | Effect |
| :--- | :--- | :--- |
| `identifier` | none (required) | The friendly name of the Chromecast. With no `identifier`, the constructor raises `ValueError("Chromecast identifier not set!")`, and the backend does not load. |

The plugin reads no other key. It has no volume key. ovos-media reads `module`, `aliases` and `active` from the same entry.

---
[← System requirements](requirements.md) · [Home](index.md) · [Playback events →](events.md)
