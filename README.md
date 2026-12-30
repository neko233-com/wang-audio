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

## FLAC independent PCM16 frame subset

`EncodeFlac16(samples, rate, channels, maxOutputBytes)` consumes exact PCM16-aligned Q31 words (nonintegral PCM16 input refuses). It emits ordinary native FLAC (`fLaC`), 4096-sample fixed blocks with short final block, canonical frame numbers, independent mono/stereo constant or verbatim subframes, common sample rates, exact STREAMINFO, CRC-8/CRC-16, and computed PCM16 MD5. Constant frames may compress; general compressed prediction is not implemented in this phase. `DecodeFlac16(data,maxInputBytes,maxDecodedBytes)` accepts complete bounded fixed-block 16-bit FLAC with independent constant/verbatim channels, validates STREAMINFO/metadata bounds, canonical ordered frame numbers, block geometry, header/frame CRCs and nonzero stream MD5. Decoder also supports fixed predictors of orders 0–4, Rice4/Rice5 residuals, partition order and escape raw residual widths; both subframes can be bit-unaligned. Encoder still constant/verbatim only. Unknown all-zero MD5 is accepted explicitly. `Md5Present` indicates a nonzero checksum; `Md5Verified` is true only when a decoder has actually compared the complete decoded sample digest. Encoder sets Present true/Verified false. MD5 is the format's corruption check, not authentication.

`DecodeFlac16Window(data,firstFrame,frameCount,maxInputBytes,maxDecodedBytes,maxWindowBytes)` validates and decodes the entire bounded stream before exposing an independently owned sample window. Full input/decoded cap 64 MiB plus caller limits, metadata cap 1 MiB/64 blocks; no unbounded file seeking or constant-memory streaming claim. Development branch adds variable blocks and explicit PCM24 decode below; other bit depths still refuse; decode additionally supports LPC orders 1–32 with signed nonnegative shift, wasted-bit subframes and left/side, right/side, mid/side stereo assignment. Residual magnitude is capped at signed32 maximum for LPC; no full conformance claim. No fallback. `scripts/FlacReference.py` builds a deterministic independent synthetic reference using Python integer arithmetic/hashlib. The input is independently accepted by macOS `afconvert` as file-only development oracle and its 17 stereo PCM16 samples match exactly. No external program is called by the Wang runtime.

Format specification: RFC 9639 (https://www.rfc-editor.org/rfc/rfc9639.html); format licensing: Xiph (https://www.xiph.org/flac/license.html). Independent implementation, no libFLAC/reference code. MD5 arithmetic per RFC 1321. This is not a claim of general FFmpeg replacement or production lossless-compression performance.

Official Wang 1.0.11 Mac ARM64 `CWANG=0`: final FLAC strict ownership zero, four codec tests source VM/WBC/native each 4/4 and direct public-package wrapper each 1/1, including known/unknown checksum flags, negative integrity, independent exact full wire, two frames/final short block and bounded seek. This is scoped synthetic file evidence, not hardware, streaming or other-target qualification.

Fixed/Rice independent fixture: `scripts/FlacRiceReference.py` builds synthetic frames for both Rice methods, all fixed orders, escaped partitions and invalid-but-valid-CRC controls. Actual Mac `afconvert` independently decodes all six positive fixtures (both Rice methods and fixed orders 0–4), each to exact 16 stereo PCM16 frames. Wang official stock0 current decoder strict zero, 9 codec tests each Source VM/WBC/native (4 existing + 5 fixed/Rice). Final v0.3.0 integrated package strict ownership zero and all 17/17 tests each Source VM/WBC/native (6 WAV, 9 FLAC codec, 2 public FLAC adapters). The additional valid-CRC equal-partition residual case refuses per RFC9639. This is a bounded decoder subset, not general FLAC compression/performance or full reference parity.

## Ogg container / Opus packet framing

`DemuxOgg(raw,maxInputBytes,maxPages,maxPackets,maxPacketBytes,maxPayloadBytes)` validates one complete bounded logical Ogg stream, CRC32, serial/page sequence, BOS/EOS, lacing and packet continuations. First page contains one complete BOS packet; no chained/multiplexed streams. Nondecreasing signed64 granules, -1 only for pages without completed packets. Two complete validation passes allocate exact packed packet bytes and private index; `PacketAt(i)` returns owned packet copy and start/end page, final granule only on the last completed packet of page. Hard caps 64 MiB input/payload, 16,384 pages, 65,536 packets, 1 MiB packet. No partial result.

`OpusPacketDuration48k(data)` validates RFC6716 packet framing/TOC, including CBR/VBR lengths/padding/count and 120 ms maximum. Returns sample duration at 48 kHz, **not decoded PCM**. `InspectOggOpus` supports canonical mapping-family0 mono/stereo OpusHead v1, bounded UTF-8 tags (zero residual padding only), separate header pages, no initial granule offset, valid cumulative sample granule and last-packet EOS trimming plus pre-skip. Returns metadata only, no DSP, PLC, FEC, multistream, real-time or random-file seek.

Actual independent developer oracle: original synthetic 1440-frame mono PCM encoded to real 339-byte Ogg Opus (preSkip312, EOS1752, two 960-sample packets) and externally decoded exactly1440 sample frames; separately constructed synthetic silence stream externally decoded1488 frames. Official Wang1.0.11 Mac ARM64 CWANG=0 strict ownership zero and parser six tests plus one public entry smoke each Source VM/WBC/native actual. Developer comparison uses existing tool, never in library runtime. RFC3533, RFC6716, RFC7845 and RFC8251; independently implemented framing, no copied codec code or unsupported audio-decoder claim. Opus licensing terms at https://opus-codec.org/license/.

`MuxOgg(packets,granules,serial,maxOutputBytes,maxPages)` assembles owned native Ogg bytes from already encoded packets and caller-supplied monotonic signed64 terminal packet granules. One packet per page chain, first packet must fit one BOS page; precise 255-byte lacing, terminating zero segment for exact multiples, sequence/continuation/EOS and CRC. Bounds each packet≤1 MiB, ≤16,384 pages/65,536 packets and ≤64 MiB output, plus caller budget; refusals return no partial output or file effects. No PCM→Opus encoding, external runtime or streaming writer promise. Independent synthetic original Opus packet remux produces exact 366-byte reference and developer decoder yields byte-identical 2,880 PCM bytes to original encoded stream.

Official Wang 1.0.11 Mac ARM64 stock0: strict ownership zero diagnostics, integrated v0.4.0 all 28/28 each Source VM, WBC and Native across eight test files. Includes exact 65,025-byte terminating lace, invalid geometry/refusals and public synthetic Opus remux bytes/timeline controls. No hardware, real-time throughput, streaming I/O or general codec claim.

FLAC LPC decoder extension in v0.5.0 (not present in immutable v0.4.0): independent synthetic compressed stereo files for all four assignments exercise LPC and wasted bits; developer-only FFmpeg verifies decoded native PCM against separately generated original samples. Additional negative predictor floor and odd mid-side reconstruction plus valid-CRC malformed cases. Official Wang1.0.11 Mac ARM64 stock0 strict zero, 12 codec tests each Source VM/WBC/native (9 existing + 3 new). Immutable v0.5.0 encoder remains constant/verbatim PCM16; development branch extends decoder only as below.

Public FLAC adapter checks include exact signed mid-side samples and a final one-frame window; official strict ownership and all 3/3 public adapter tests each Source VM/WBC/native.

## Incremental Ogg framing

`NewOggPageAssembler()` carries exactly one physical page (65,307-byte fixed buffer). `Feed(generation,data,offset,count)` consumes at most the next complete page, reports exact bytes consumed/ready; caller retries remaining input. `Take(generation)` returns a detached complete page; malformed magic/version/flags is terminal until Reset. `NewOggIncrementalDemux(maxInputBytes,maxPages,maxPackets,maxPacketBytes,maxPayloadBytes)` accepts a complete page transactionally through `FeedPage(generation,page)`: CRC, exact serial/sequence/continuation, granule and cumulative caps first; result holds only completed detached packets; malformed page refusal leaves the session retryable. A pending continued packet is private and bounded. `Finish()` is true only after valid EOS/no pending; `Cancel()` wipes, `Reset()` explicitly increments generation, stale Feed/Take/FeedPage refuse. Synchronous owner-local state, not a socket/file transport, concurrent callback safety or real-time performance promise.

Official Mac ARM64 Wang 1.0.11 stock0 standalone 3/3 each Source VM/WBC/native: every split of a 30-byte page, multiple pages/chunk, malformed retry, stale generation, and exact 65,025-byte continued packet with zero ending lace. No Opus DSP.

Official Wang 1.0.11 Mac ARM64 stock0 integrated v0.5.0 strict ownership zero; all 36/36 tests each Source VM, WBC and Native across ten files, including LPC/decorrelation and public incremental generation-safe control. No hardware, concurrent callback, real-time or external-process runtime claims.

Development FLAC wide decoder: `DecodeFlac24`, `DecodeFlac24Window` accept complete bounded signed PCM24 fixed/variable blocks; existing `DecodeFlac16` also accepts strict variable blocks with distinct STREAMINFO min/max. Canonical ordered frame/sample numbers through bounded five-byte codes, final short block exception, sample range, CRC and signed little-endian 3-byte MD5. PCM24 Q31 scaling is exact (×256), stereo side can use 25-bit private words. Known positive count required, mono/stereo; no other bit depth or streaming seek; PCM24 encoder scope below. Official standalone 14/14 tests each Source VM/WBC/native incl original 12 and independent variable16/24 controls.

Official Wang 1.0.11 Mac ARM64 stock0 current package wrapper strict ownership zero and all4/4 Source/WBC/native; the independent variable PCM16/24 fixtures produced exact 652/978 PCM bytes respectively from the original synthetic reference and pinned developer-only FFmpeg decoder (SHA256 77367529437841cd32e99d3d0bc1466fa67ef126449a58418e0a0e9e6eea622f / 370bffc0a4090dfc530836f72711a84b156c0a65b4dfeb5b71b2430b9f8df02f). No external runtime, no physical audio.

## Q31 channel and sample-rate conversion

`ConvertQ31Channels` accepts interleaved signed32 LE Q31 mono/stereo at 8–192kHz, exact owned copy for unchanged channels, mono duplication, stereo average toward zero. `ResampleQ31Linear` is explicitly a preview (not anti-aliasing): exact rational floor output length, linear sample interpolation toward zero, endpoint extension and 64 MiB/caller budget. `ResampleQ31Bandlimited` supports four exact fixed profiles 48→16/24 kHz and 44.1↔48 kHz (unity any admitted rate); deterministic 48-tap Blackman-windowed sinc, exact Q30 normalized tables and safe int64 sum, round nearest ties away from zero and signed saturation. Source table oracle `scripts/ResampleReference.py`; independent synthetic DC, impulse and a 12k→16k anti-alias signal. No universal quality or real-time performance claim.

`NewQ31LinearStream` is owner-local linear preview only, exact output equal to batch with rational phase and up to26 input frames fixed history (at most208 bytes per history buffer). `Feed(generation,data,maxOutputBytes)` returns owned output or refuses without consuming input; `Finish` emits exact endpoint-clamped tail; `Cancel/Reset` owner-only synchronous control and checked generation for data path. Up to1e12 logical input frames, bounded chunk64 MiB. No bandlimited streaming, network, cross-thread or hardware claim. Official standalone strict zero and all7/7 each Source VM/WBC/native.

Official Wang 1.0.11 Mac ARM64 stock0 package strict zero, public Q31 converter/stream and fixed FIR unity test actual 1/1 each Source/WBC/native. No external runtime or measured device performance.

## Recording capture audio timeline

`NewCaptureMixer(originCaptureUs,capacityFrames,toleranceFrames)` provides synchronous owner-local 48 kHz signed Q31 LE mono/stereo ingress and interleaved stereo output. Shared monotonic `CaptureUs` microseconds map to nearest sample frame; exact returned `FirstFrame/48000` and `Frames/48000` avoid accumulated rounding. Independent explicit system/speaker (1) and microphone (2) route consent, generation/epoch, gain Q16, sequence and timestamps. Configure wipes prior route pending data; no stale/pre-enable replay. Small observed drift snaps to prior end within caller tolerance, larger positive gap is explicit and missing samples are silence, overlapping/late/out-of-capacity blocks refuse without payload/timeline mutation. This is not clock-rate estimation or time-stretch. Fixed ring ≤65,536 frames, input ≤64 KiB, explicit caller render watermark and byte budget, saturated signed stereo mix, diagnostic drops. Cancel wipes; reset admits new generation without inherited consent. No OS capture or device permission, concurrent callbacks, encoder or live transport here. Official Wang1.0.11 Mac ARM64 stock0 strict and all3 standalone tests pass each Source/WBC/native; Public package adapter actual 1/1 each Source/WBC/native, strict ownership zero.

## FLAC PCM24 encoding

`EncodeFlac24` uses the same bounded fixed-block constant/verbatim mono/stereo encoder as PCM16, with exact signed24 alignment (Q31 divisible by256), canonical frame/header/CRC and computed signed3-byte interleaved LE MD5. No predictor-compressed encoding. Official Mac ARM64 Wang1.0.11 stock0 strict zero, all15 codec and5 public tests in each Source/WBC/native mode. Independently constructed exact 72-byte synthetic FLAC SHA1319c3dc5f611ecae0fcb59e6aa1c25b7c5ee467b56c8103b230cab8fce6532d; external developer-only FFmpeg decoded exact 30 PCM bytes SHA6a5a63477cdc541d6444cc4aa5124d6f88c06461bc170673c5f48a40342e4811. No runtime external dependency or hardware.
