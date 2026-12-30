# wang-audio

English | [简体中文](README-CN.md)

Pure Wang little-endian RIFF/WAVE PCM and IEEE-float32 samples, plus audio magic detection. No external executable or C toolchain.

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

## Raw byte PCM (Wang 1.0.11)

- `InspectWav(data, maxInputBytes)` validates a complete RIFF/WAVE and returns byte offsets, frame count, format code (1 PCM, 3 IEEE float), channel count, rate, bit width, and block alignment. This bounded profile accepts mono/stereo 8–192 kHz, PCM 8/16/24/32 or 32-bit IEEE float, ordinary `fmt` (16 or 18 bytes with no extension), optional consistent `fact`, unknown chunks and even-byte padding. Duplicate required chunks, data preceding format, invalid geometry, trailing/truncated bytes and unsupported formats refuse.
- `DecodeWavQ31(data, firstFrame, frameCount, maxInputBytes, maxOutputBytes)` returns owned packed interleaved signed little-endian 32-bit samples. PCM8 is unsigned (128 silence); PCM16/24/32 is signed. Q31 is full scale, so PCM integer widths convert exactly by multiplication. Selected float32 NaN/infinity refuse; finite values clip to [-1,+1] and quantize toward zero, with +1 represented by 2147483647. Only the requested sample window is decoded. A zero-frame window at EOF is valid.
- `EncodeWavQ31(samples, rate, channels, bits, formatCode, maxOutputBytes)` accepts packed interleaved Q31 bytes, validates whole frames and produces owned RIFF bytes. Integer conversion quantizes toward zero without dithering; float32 output rounds to binary32 and has a `fact` frame count. Input/output hard cap 64 MiB, with explicit stricter caller budgets. Refused operations return `Ok=false` and empty bytes; no partial output or file effects.

Legacy `ParseWav(hex)` remains a header-only probe with hex-character offset; the raw API never converts buffers to hex. Neither API decodes FLAC/MP3/AAC/Ogg/Vorbis/Opus/MIDI. RF64, extensible WAV, multichannel layouts, hardware playback, streaming file I/O and real-time allocation behavior are not claimed.

Independent wire fixture: `python3 scripts/WavReference.py` generates four Python `wave` PCM files and one explicit IEEE-float RIFF via `struct`. Tests compare all five complete byte images and exercise malformed/seek/clipping controls using only synthetic samples. Actual scoped official Wang 1.0.11 Mac ARM64 `CWANG=0`: strict ownership zero, source VM 6/6, WBC 6/6, native 6/6 (two prior probe tests and four raw tests); no hardware or other-platform claim. Exact dependency lock unchanged.
