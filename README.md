# Voice Assistant Persistent Timers

Persistent voice assistant timers for Home Assistant satellite devices.

## The Problem

By default, Home Assistant Voice Assistant timers are stored on the satellite device. If your device restarts, loses WiFi, or crashes, your timer is gone.

## The Solution

This project moves timer state management to Home Assistant:

- **Persistent** - Timers survive device restarts
- **Visible** - See timers in HA dashboards
- **Multi-device** - Control from any voice assistant
- **Visual** - Progress bars and countdown displays

```mermaid
flowchart LR
    VA[Voice Assistant<br/>Satellite]
    HA[Home Assistant<br/>Timer Entity]

    VA -->|Voice Command| HA
    HA -->|Timer State Updates| VA
```

## Documentation

**📚 [Full Documentation](https://djelibeybi.github.io/voice-assistant-persistent-timers/)**

The documentation site is the canonical source for this project, containing:

- [Getting Started](https://djelibeybi.github.io/voice-assistant-persistent-timers/) - Quick start guide
- [Architecture](https://djelibeybi.github.io/voice-assistant-persistent-timers/architecture/) - How it works
- [Installation](https://djelibeybi.github.io/voice-assistant-persistent-timers/installation/) - Step-by-step setup
- [Device Configs](https://djelibeybi.github.io/voice-assistant-persistent-timers/devices/esp32-s3-box-3/) - Hardware-specific configurations

## Tested Hardware

| Device | Display | Features |
|--------|---------|----------|
| [ESP32-S3-BOX-3](https://djelibeybi.github.io/voice-assistant-persistent-timers/devices/esp32-s3-box-3/) | 320x240 LCD + Touch | Progress bar, countdown widget |
| [Waveshare Touch-LCD 1.83"](https://djelibeybi.github.io/voice-assistant-persistent-timers/devices/waveshare-touch-lcd-183/) | 240x284 LCD + Touch | Progress bar, orientation detection |
| [Waveshare ESP32-S3-Audio](https://djelibeybi.github.io/voice-assistant-persistent-timers/devices/waveshare-audio/) | 7 LEDs (Optional LCD) | LED ring progress |

## Contributing

This project uses a **literate programming** model where documentation contains the actual ESPHome configurations. The YAML files in `esphome/examples/` are automatically extracted from the markdown documentation.

See [Contributing](https://djelibeybi.github.io/voice-assistant-persistent-timers/contributing/) for details.

## License

[CC BY-NC-SA 4.0](LICENSE) - Non-commercial use with attribution.
