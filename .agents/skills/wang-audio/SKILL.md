---
name: wang-audio
description: "Inspect audio magic and WAV headers/duration for Wang import tooling."
---

<!-- wang-library-agent-skill:v1 -->
# wang-audio

Use the exact package API, not a guessed standard-library equivalent.

- Package: `wang-audio`, manifest version `0.1.0`, entry `src/Audio.wang`.
- Source revision: `3a3efc82bf5a26c4a7cd4ec7ddd854b9c4bc5ee1` (reviewed source, not a release tag).
- Catalog source evidence: `not catalogued (not a runtime proof)` (historical proof may differ from the source revision).
- Declared dependency aliases: ByteCodec. Preserve a checked lock and the configured shared cache.
- Read `wang.toml`, `src/Audio.wang`, and `README.md` before implementing a consumer; exact signatures and limitations live there. Relative imports are case-sensitive.
- For a new consumer, the named-ref descriptor is `Audio = { git = "https://github.com/neko233-com/wang-audio", branch = "main" }` under `[dependencies]`. Verify the resolved commit against the source you reviewed and retain its exact lock. Import with `import Audio;`. Do not silently update an existing lock.

## Choose the API

`Detect`, `ParseWav`, `WavDurationMs`, `DurationMs`

- Probe supported container signature/dimensions; inspect WAV fmt/data chunk metadata and report missing/invalid duration.

## Boundaries

- Header metadata only; no full audio decoding/playback or transcoding.

## Local validation

- Start with `wang check .`; run only the affected existing test group(s): `tests/Audio.test.wang`.
- Example from repo root: `wang test tests/Audio.test.wang --strict -j 1` and `wang test tests/Audio.test.wang --strict --native -j 1`. These are commands, not new verification receipts. Use only the changed test group during development; use explicit synthetic/local service fixtures and remove only owned scratch processes/files.
- If the checked compiler or dependency rejects older syntax, migrate intentionally with tests; never disable ownership to hide a diagnostic. Do not claim TLS, live service, platform or production acceptance beyond actual evidence.

Complete little-endian RIFF PCM only (8/16/24/32-bit): declared container, chunk sizes/padding, block/rate metadata and data alignment are checked; partial/truncated or unsupported WAV returns Ok=false. DataOffset is a hex-string character index, DataBytes is a byte count. Detect is a magic-only hint, distinguishes ADTS from MP3, not a decoder. WavDurationMs returns 0 for invalid/unrepresentable inputs, uses checked exact floor arithmetic.

Current receipt: stock0 strict root ownership0, VM2/2 on 1975465d, exact installed ByteCodec e5fda831; native not repeated in this source-only stage.
