# Security

Segue runs entirely on your own computer. Your video, audio and transcript are never uploaded.

The only network requests it makes are one-time downloads of two open models, each checked
against a fixed SHA-256 checksum before use:

- the Parakeet speech model, from the [sherpa-onnx GitHub releases](https://github.com/k2-fsa/sherpa-onnx/releases)
- the YuNet face detector, from [opencv_zoo](https://github.com/opencv/opencv_zoo)

Both are stored in `~/.cache/segue`. There is no telemetry, no account and no API key.

## Reporting a vulnerability

Please don't open a public issue. Use GitHub's
[private vulnerability reporting](https://github.com/SophieLucassen/segue/security/advisories/new)
instead, and we'll reply as soon as we can.
