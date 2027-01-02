# wang-audio agent guidance

- Load [the repository skill](.agents/skills/wang-audio/SKILL.md) before changing or consuming this library. It contains exact API routing, known bounds, source pin and targeted validation.
- Follow Wang canonical `const` / `var`, `@Test`, PascalCase names and exact import paths where the current compiler supports them.
- Prefer local incremental checks; reuse the configured shared dependency cache. Keep logs, temporary fixtures and generated build data out of commits. Do not assume authority to contact an external service or push unrelated files.
- Update the skill when public APIs, failure semantics, dependencies, or verification commands change.

<!-- wang-cwang-policy:v2 -->
## Native dependency policy

- Default validation and final acceptance for every official Wang library/feature, including optional TLS, H2, H3 and QUIC, require explicit `CWANG=0` with compiler-shipped verified target providers. No user-installed external archive, native library or C toolchain for official features. Prefer only affected VM/WBC or supported stock native tests.
- Never silently set `CWANG=1` or retry using a hosted toolchain after a stock failure. Unset transitional behavior or a link-only artifact is not proof of stock native execution. Report unsupported targets and actual gaps honestly.
- `CWANG=1` is restricted to an explicitly selected user-supplied foreign C ABI, dynamic library or external provider. Current official adapters that still need a separately supplied archive may have explicitly selected `CWANG=1` transitional compatibility receipts only; this is not final/default acceptance. Keep exact pins and do not broaden runtime/platform claims.
<!-- /wang-cwang-policy:v2 -->

- Canonical entry `src/Audio.wang`, consumer alias `Audio`; exact normal v3 dependency `ByteCodec` from `https://github.com/neko233-com/wang-bytes`, named branch `main`, locked commit `090522f96fb8807257cd5109c7f921a60283caba`. Keep the checked lock and shared cache; never silently update the pin. No partial WAV success or codec claims.

- Raw PCM is `InspectWav`, `DecodeWavQ31`, `EncodeWavQ31`; use explicit caller budgets and Q31 signed little-endian interleaving. `wang-toolchain.toml` requires official Wang 1.1.0 (`v1.1.0`). Independent synthetic wire oracle is `scripts/WavReference.py`; never use copyrighted music fixtures, a runtime subprocess, or claim compressed decoding/playback from magic detection.

- Current dependency alignment evidence: [run 53211052177](https://github.com/neko233-com/wang-audio/actions/runs/53211052177), exact source revision `0f82d445935b86660e9cb54062990512e71ecc96` and metadata candidate `7fdd4adcff1cace8df3d4217c7bcb01f4a7ede19`. Official stock Wang 1.1.0 Linux x64 `CWANG=0` installed the exact public ByteCodec pin over HTTPS, then empty-protocol offline get and strict ownership passed (37 modules, 756 functions, 98 structs, zero diagnostics). One synthetic empty 54-byte RIFF PCM header with odd JUNK padding and bad byte-rate refusal passed Source, WBC and native (3/3). The fixture contains no PCM samples; no historical-suite rerun, installed Audio consumer, native declaration enforcement, other target, global Latest, device or playback claim. Prior tags and historical receipts retain their original compiler/pin.

- FLAC entry functions delegate `src/Flac.wang`; PCM16 fixed independent constant/verbatim encode; decoder additionally fixed predictor0–4 Rice4/5, LPC1–32, wasted bits and stereo decorrelation (signed checked; see exact PCM16/24 and variable block scope below). Never bypass CRC/MD5 or silently accept unsupported subframes. `Md5Present` differs from independently `Md5Verified`. `scripts/FlacReference.py` synthetic format oracle; no runtime subprocess.
- Rice parser uses `FlacBits` bounded bit cursor, exact residual/predictor bounds, zero alignment padding and all existing CRC/MD5 controls. Never expand unsupported subframes through an untyped fallback.

- Ogg/Opus `DemuxOgg`,`OpusPacketDuration48k`,`InspectOggOpus` only container/framing/timeline. Do not claim decoded audio, real-time, network or external runtime. Preserve exact CRC/continuation/granule/packet bounds; independent synthetic dev oracle `scripts/OggReference.py`.
- `MuxOgg` is packet remux only; preserve exact lacing, zero terminal lace, CRC, serial/sequence, granule and all bounded geometry. No unsupported codec or file/runtime fallback.

- `NewOggPageAssembler` and `NewOggIncrementalDemux` are synchronous bounded generation-owned streaming framing. All complete-page CRC/sequence/granule/budget checks before demux state effects; malformed retry, zero-lace continuation, explicit cancel/reset; no external media process or hardware claim.

- Development FLAC PCM24 and variable-block decoder validates declared prior count, strictly ordered canonical sample index and bounded frame geometry; digest extracts exact signed little-endian 3 bytes from Q31. Encoder supports exact PCM16/24 constant/verbatim only.

- Exact Q31 conversion is separate from codec/container: mono/stereo, checked budgets, linear preview only vs explicit 48-tap fixed-profile FIR (including 24→16 kHz). `NewQ31LinearStream` bounded generation and no-consumption backpressure; no claimed high-quality streaming/hardware. Coefficients generated independently by `scripts/ResampleReference.py`.

- `CaptureMixer` is an owner-local recording sample-clock/mix boundary only. Host authorization remains separate; use exact generation/route-epoch consent and sample-index timebase, no hidden capture/resampler or cross-thread promise.

- `EncodeFlac24` exact Q31 alignment×256, fixed constant/verbatim, checked CRC and signed3-byte PCM MD5. No predictor encoder claim; independently synthetic byte oracle.

- Voice: `WavAdpcm` exact complete IMA WAVE decode with fact trim and greedy encode with independent blocks; `G711` raw deterministic A/μ-law 8k mono convention, no implicit resampling or RTP. Keep explicit signed16 near-zero quantization and independent decode tests, no universal encoder byte parity.

- `OggIncrementalMux` owner-local copies one admitted complete encoded packet and returns detached complete physical pages. Preflight total/lacing limits before admission; no partial page, generation guard, zero-tail exact. Returned page is not sink acknowledgment; no Opus DSP/file/network/parallel claim.

- Raw `ConvertQ31ToPcm16LE`/`ConvertPcm16LEToQ31`: explicit complete frames and caller rate metadata, toward-zero Q31 width conversion matching WAV or exact reverse scaling; no implicit rate/channel conversion or device access.

- `OpusEntropy` exact bounded RFC6716 entropy range/bit reader only; preserve virtual zero front and raw overlap, positive-first byte iCDF, integer tell and corrupt symbol refusal. Do not present entropy framing as Opus PCM or external provider.

- `OpusPvq` is bounded RFC6716 integer pulse index/count/rank/unrank only; retain exact independent closed-form/oracle, caller-owned entropy and no rejected-codebook state advance, no normalization/MDCT/PCM claim.

- `CeltMath` bounded Q30 pulse normalization, exact nominal 120 overlap window and direct 2/N unwindowed inverse MDCT reference only. Keep explicit numeric tolerance and work cap; no Opus packet synthesis or performance claim.

- `Q31BandlimitedStream` shares exact batch table selector, fixed carry48/24 future delay, detached output and generation-checked Feed/Finish/Cancel/Reset; preserve no consumption on output-budget failure and split byte equality. No realtime claim.

- `InverseMdctFftQ30` mathematical reference-equivalent bounded mixed-radix 2N FFT. Retain direct reference and independent full dense/sparse numeric vectors, explicit term/workspace cap, test-only microbenchmark scope. Do not imply packet decoder, realtime or process allocation guarantee.

- SILK rate level and shell pulse counts (development) exact bounded RFC primitive; preserve independent byte/state and metadata refusal; no packet PCM claim.

- SILK shell pulse locations (development) exact bounded RFC primitive; preserve independent byte/state and metadata refusal; no packet PCM claim.

- SILK raw signed excitation coefficients (development) exact bounded RFC primitive; preserve independent byte/state and metadata refusal; no packet PCM claim.

## Cross-platform text and byte contracts

- Source and generic text input must admit LF and CRLF with the same logical line semantics. Specify whether each format accepts, preserves or rejects mixed EOL, isolated CR, and a missing final newline. Distinguish logical line/column from raw byte offsets in diagnostics and edits.
- Generate ordinary source, documentation and scripts as LF unless a caller or protocol explicitly requires another EOL. Honor explicit Git attributes and compare canonical Git blob identity separately from raw checkout-byte hashes; do not depend on host defaults.
- Never bulk-normalize the repository or modify binary/codec data, checksum/signature input, byte-exact literals or golden wire fixtures because an adjacent text file uses a different EOL. Hex input and decoded bytes retain their existing format contract; do not silently trim or rewrite them.
- When an affected text path changes, use tiny LF/CRLF, mixed/refusal, final-newline and raw-offset/hash controls as appropriate. Reuse unchanged exact evidence; do not rerun unrelated full suites.

- Reusable PCM width bridge uses one privately owned bounded scratch and exact shared signed scalar law; caller buffers may overlap only through the snapshot/copy API. Preflight frame alignment/offset/extent before writes. No implicit rate/channel conversion, zero-allocation or device/throughput claim; retain exact prior batch behavior and synthetic selected parity/refusal cases.

- Q31PlayoutQueue is owner-serialized staging only: bounded raw bytes, exact generation/contiguous logical frame offsets, no offer progress on backpressure, partial read writes only admitted frames, no implicit silence, exact EOS/drain local not device ACK, cancel/reset wipe/stale refusal. No physical clock, permission, device or concurrency/realtime claim.

- Q31RollingMeter exact per-channel signed magnitude and floor RMS must use bounded two-limb square sum and integer root, fixed ring/max tree. FullScaleSamples counts exact signed endpoints only, not clipping or perceived loudness. Preserve tiny overflow/rollover/empty/stale tests, no hardware, intersample peak, LUFS, dB or realtime claims.

- AIFF signed BE PCM export (development) must validate complete Q31LE frame geometry, exact requested-width alignment before allocation, canonical integer binary80 and FORM/COMM/SSND/pad, no implicit lossy quantization, rate conversion or AIFF-C claim. Tiny independent original struct oracle and existing reader roundtrip only.

- Canonical CAF export `EncodeCafPcmQ31`: preserve finalized CAF v1 signed packed LPCM flags 0/2, explicit endianness, exactly aligned Q31LE source, bounded complete frames, integer binary64 rate and no odd-byte pad. Do not add implicit quantization, unknown-size stream, metadata, device or compression claims. Keep the existing reader and other codecs unchanged; verify tiny independently packed vectors and exact roundtrip/refusal.

### AIFF-C bounded integer import (development)

- Route only explicit `InspectAifcPcm` / `DecodeAifcPcmQ31` for AIFF-C v1 `NONE` big-endian or `sowt` little-endian signed PCM, complete mono/stereo 8/16/24/32 and exact integer 8–192k. Preserve classic AIFF APIs/Detect. Require one exact FVER/COMM/SSND, check Pascal opaque name extent and its internal pad, separate outer chunk pad, complete frames/window, caps before allocation; never treat the compression name as authoritative text.
- Keep the bounded original synthetic golden and malformed fixtures, no old-suite reruns or claims of compression, floating PCM, metadata, device, installed or general conformance.

- PCM24 sequential reads use the explicit canonical `InspectKnownPcm24Header` / `NewWavPcm24Reader` profile only. Enforce one exclusive owner, exact epoch/offset and complete frames, 768 KiB input/1 MiB detached Q31LE cap, exact signed24 ×256, odd data's explicit zero pad before finish, no advancement on refusal. Test only the affected `tests/WavPcm24Reader.test.wang`; the actual stock Wang 1.1.0 Linux x64 Source/Native 3/3 each and exact installed ByteCodec lock witness is [run 53245597773](https://github.com/neko233-com/wang-audio/actions/runs/53245597773). No WBC, file/sink/device, writer, old suite, other-platform or release claim.
