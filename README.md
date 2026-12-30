# wang-audio

English | [简体中文](README-CN.md)

WAV header parsing and audio magic detection.

## APIs

- `Detect` WAV/MP3/OGG/FLAC/MIDI
- `ParseWav` fmt/data chunks with channels, rate, bits, byteRate and duration
- `DurationMs` shortcut

## Test

```bash
CWANG=0 wang test tests/*.test.wang
CWANG=0 wang test --native tests/*.test.wang
```

Complete little-endian RIFF PCM only (8/16/24/32-bit): declared container, chunk sizes/padding, block/rate metadata and data alignment are checked; partial/truncated or unsupported WAV returns Ok=false. DataOffset is a hex-string character index, DataBytes is a byte count. Detect is a magic-only hint, distinguishes ADTS from MP3, not a decoder. WavDurationMs returns 0 for invalid/unrepresentable inputs, uses checked exact floor arithmetic.
