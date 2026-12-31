---
name: wang-audio
description: "Inspect audio magic and WAV headers/duration for Wang import tooling."
---

<!-- wang-library-agent-skill:v1 -->
# wang-audio

Use the exact package API, not a guessed standard-library equivalent.

- Package: `wang-audio`, manifest version `0.24.0`, entry `src/Audio.wang`.
- Source revision: `3a3efc82bf5a26c4a7cd4ec7ddd854b9c4bc5ee1` (reviewed source, not a release tag).
- Catalog source evidence: `not catalogued (not a runtime proof)` (historical proof may differ from the source revision).
- Declared dependency aliases: ByteCodec. Preserve a checked lock and the configured shared cache.
- Read `wang.toml`, `src/Audio.wang`, and `README.md` before implementing a consumer; exact signatures and limitations live there. Relative imports are case-sensitive.
- For a new consumer, the named-ref descriptor is `Audio = { git = "https://github.com/neko233-com/wang-audio", branch = "main" }` under `[dependencies]`. Verify the resolved commit against the source you reviewed and retain its exact lock. Import with `import Audio;`. Do not silently update an existing lock.

## Choose the API

`Detect`, `ParseWav`, `WavDurationMs`, `DurationMs`

- Probe supported container signature/dimensions; inspect WAV fmt/data chunk metadata and report missing/invalid duration.

## Boundaries

- Header probe APIs only; raw APIs support bounded PCM and float WAV sample conversion. No compression/playback/streaming claim.

## Local validation

- Start with `wang check .`; run only the affected existing test group(s): `tests/Audio.test.wang`.
- Example from repo root: `wang test tests/Audio.test.wang --strict -j 1` and `wang test tests/Audio.test.wang --strict --native -j 1`. These are commands, not new verification receipts. Use only the changed test group during development; use explicit synthetic/local service fixtures and remove only owned scratch processes/files.
- If the checked compiler or dependency rejects older syntax, migrate intentionally with tests; never disable ownership to hide a diagnostic. Do not claim TLS, live service, platform or production acceptance beyond actual evidence.

Complete little-endian RIFF PCM only (8/16/24/32-bit): declared container, chunk sizes/padding, block/rate metadata and data alignment are checked; partial/truncated or unsupported WAV returns Ok=false. DataOffset is a hex-string character index, DataBytes is a byte count. Detect is a magic-only hint, distinguishes ADTS from MP3, not a decoder. WavDurationMs returns 0 for invalid/unrepresentable inputs, uses checked exact floor arithmetic.

Current receipt: stock0 strict root ownership0, VM2/2 on 1975465d, exact installed ByteCodec e5fda831; native not repeated in this source-only stage.

## Raw PCM API

`InspectWav`, `DecodeWavQ31`, `EncodeWavQ31`: complete byte buffers, mono/stereo, 8–192 kHz, PCM 8/16/24/32 or IEEE float32. Packed signed Q31 LE, limits 64 MiB and caller budget; exact frame seek, unsigned PCM8, nonfinite float refusal and clipping. `tests/WavPcm.test.wang` covers the new path; `scripts/WavReference.py` independently constructs exact synthetic byte images. Official Wang1.0.11 Mac ARM64 stock0 strict and source/WBC/native 6 tests per mode actual. No compressed codec/physical hardware/platform-wide claim.

## FLAC PCM16

`EncodeFlac16`, `DecodeFlac16`, `DecodeFlac16Window` are bounded native FLAC fixed-block independent mono/stereo constant/verbatim. Exact Q31 PCM16; CRC8/16 and explicit known/unknown MD5. Window validates full stream; no streaming or generic compressed decoder claim. Test `tests/Flac.test.wang` and `tests/FlacPublic.test.wang`; independently synthetic `scripts/FlacReference.py`.

Actual official Mac ARM64 stock0 strict, source/WBC/native 4/4 codec + 1/1 public entry; independent synthetic afconvert exact sample proof.

Decoder also supports fixed predictors orders0–4 and Rice4/Rice5 partitions/escapes, bounded unary and residuals, zero footer padding. Encoder remains constant/verbatim. Independent source `scripts/FlacRiceReference.py`, `tests/FlacRice.test.wang` actual official Mac ARM64 all five additional tests in each mode; final integrated 17/17 each mode, strict ownership zero. Historical v0.3.0 excludes LPC, wasted bits and decorrelated stereo. Historical v0.5.0 adds bounded fixed PCM16 LPC1–32, wasted-bit and all stereo assignments, 12/12 codec tests in all three official Mac modes. That immutable version does not include variable blocks/higher-depth; current development decode below. Encoder unchanged.

## Ogg / Opus packet framing

Complete bounded single logical stream, CRC/serial/order/lacing/continuation/BOS/EOS and exact packet metadata. `OpusPacketDuration48k` validates packet lengths and duration; `InspectOggOpus` mapping0 canonical granules/pre-skip. No PCM decoder, external process or unbounded streaming. Actual six parser plus one public entry test each source/WBC/native, independent real synthetic reference decoded sample count verifies metadata.

`MuxOgg(packets,granules,serial,maxOutputBytes,maxPages)` remuxes already encoded packet bytes with exact supplied granules, bounded one packet per page chain, CRC/BOS/EOS/lacing and continuation, no codec DSP. Independent `scripts/OggMuxReference.py` byte oracle.

`NewOggPageAssembler` caller feeds chunks with explicit generation and reads one complete detached page at a time; `NewOggIncrementalDemux` validates complete pages transactionally and returns completed packet batches. Preserve exact stale generation, malformed retry, pending continuation/cumulative limits and explicit cancellation; no codec DSP or network claim. Test `tests/OggStream.test.wang`.

Development `DecodeFlac24` and `DecodeFlac24Window` admit signed PCM24 fixed/variable blocks; `DecodeFlac16` also admits strict variable blocks. Exact Q31 alignment and signed PCM MD5; no generic encoder or unknown duration. Test `tests/FlacWide.test.wang`.

`ConvertQ31Channels`, `ResampleQ31Linear` (preview), `ResampleQ31Bandlimited` (four explicit fixed rate profiles, 48 taps, Q30), and `NewQ31LinearStream` (bounded sample history, exact rational timing, caller budget/Finish/owner-only Reset) are independent pure Q31 transformations. Test `tests/PcmConvert.test.wang`; no automatic device/clock correction or realtime claim.

## Recording capture audio timeline

`NewCaptureMixer(originCaptureUs,capacityFrames,toleranceFrames)` provides synchronous owner-local 48 kHz signed Q31 LE mono/stereo ingress and interleaved stereo output. Shared monotonic `CaptureUs` microseconds map to nearest sample frame; exact returned `FirstFrame/48000` and `Frames/48000` avoid accumulated rounding. Independent explicit system/speaker (1) and microphone (2) route consent, generation/epoch, gain Q16, sequence and timestamps. Configure wipes prior route pending data; no stale/pre-enable replay. Small observed drift snaps to prior end within caller tolerance, larger positive gap is explicit and missing samples are silence, overlapping/late/out-of-capacity blocks refuse without payload/timeline mutation. This is not clock-rate estimation or time-stretch. Fixed ring ≤65,536 frames, input ≤64 KiB, explicit caller render watermark and byte budget, saturated signed stereo mix, diagnostic drops. Cancel wipes; reset admits new generation without inherited consent. No OS capture or device permission, concurrent callbacks, encoder or live transport here. Official Wang1.0.11 Mac ARM64 stock0 strict and all3 standalone tests pass each Source/WBC/native; Public package adapter actual 1/1 each Source/WBC/native, strict ownership zero.

`EncodeFlac24` exact signed24 Q31 and fixed constant/verbatim frames, official 15 codec+5 public tests each Source/WBC/native, independently exact synthetic 72B and developer-only decode30B. No predictor encoder, runtime subprocess or hardware.

`DecodeImaAdpcmWavQ31` bounded IMA WAVE mono/stereo with exact fact trim; `DecodeG711Q31`/`EncodeG711Q31` raw two laws 8k mono caller profile, explicit Q31 toward-zero PCM16 conversion and near-zero μ-law convention. All256 decodes each law exact external dev comparator, A-law14/14 and μ-law13/14 edge encode (−1 maps negative zero). Actual 4 codec+2 public tests each three modes. No external runtime, device, RTP or realtime.

`NewOggIncrementalMux`: bounded owner-local Offer/Take one packet/one complete page, exact cumulative caps, CRC/sequence/granule/BOS/EOS/zero-lace, cancel/reset and stale generation. Caller owns sink durability; no codec DSP or socket. Actual4 incremental+4 public each three modes, independent known 366B synthetic wire.

- v0.6.0 exact official Mac ARM64 stock0 source strict zero, all20 files/64 cases each Source/WBC/native. Keep capture sample-clock/generation consent separate from devices and encoded packet mux separate from codec DSP; no general FFmpeg replacement or realtime assertion.

Development raw `ConvertQ31ToPcm16LE` and `ConvertPcm16LEToQ31` preserve frame/channel/rate metadata and exact little-endian raw width conversion, no WAVE-header extraction or hidden resampling/dither. Actual two direct+two public tests each Source/WBC/native strict0.

Development `NewOpusEntropyReader` RFC6716 §4.1 bounded frame and operation count, exact range/PDF/iCDF/logp/uniform/raw/tell state. Actual3+1 each mode and independent synthetic integer oracle. No CELT/SILK/PCM decoding, external runtime or device.

`EncodeImaAdpcmWavQ31` bounded deterministic greedy IMA WAVE mono/stereo accepts Q31LE, repeats last sample for final block padding and writes exact logical fact count; independent integer and developer-only padded PCM oracle. No other ADPCM family or runtime process.

Actual strict ownership zero and 4 codec+3 public tests each Source/WBC/native.

- v0.7.0 exact official Mac ARM64 stock0 source strict zero, all24 files/74 each Source/WBC/native. Raw PCM width conversion, deterministic IMA encoding and Opus entropy only; no Opus DSP/device/realtime claim.

Development `OpusPvqCount/Rank/Unrank` and `DecodeOpusPvq` use exact integer pulse vectors and caller entropy uniform index (bounded dimension/pulses/table/count); actual standalone3/public1 each all3 strict0. No shape normalization or Opus DSP.

Development `NormalizeOpusPulseQ30`, `OpusOverlapWindowQ30`, `InverseOpusMdctReferenceQ30`: bounded Q30 math only, explicit 2/N scale, 120/240/480/960 and term budget. Independent Decimal65 synthetic checks ±2 Q30; actual standalone3/public1 each three modes strict0. No packet→PCM/overlap-add/codec realtime.

Development `NewQ31BandlimitedStream` exact four batch 48-tap Q30 profiles or identity, 48-frame retained history and 24-sample lookahead; rational phase, final clamp, generation-checked lifecycle and detached transactional budget. Actual new3 + prior7 + public1 each Source/WBC/native strict0. No throughput/device claim.

Development `InverseOpusMdctFftQ30` same explicit unwindowed2/N Q30 math, 15×2^k FFT, exact bounded caller budgets; numeric oracle full7200 outputs all four sizes within ±2, actual2+3+1 each modes. Native tiny N480 median17.345ms direct vs0.393ms FFT on one host/fixture only, no realtime/Opus PCM.

## SILK rate level and shell pulse counts (development) Actual standalone strict28/2 zero3×3, package strict360/16 zero public1×3. No PCM/external runtime.

## SILK shell pulse locations (development) Actual standalone strict32/2 zero2×3, package strict365/16 zero public1×3. No PCM/external runtime.

## SILK raw signed excitation coefficients (development) Actual standalone strict88/3 zero2×3, package strict374/16 zero public1×3. No PCM/external runtime.

- v0.8.0 exact official Mac ARM64 stock0 strict 374/16 zero, 38 files/99 each Source/WBC/native. CELT codebook/normalization/window/IMDCT math, Q31 batch-equivalent filtered stream, SILK raw pulse counts/locations/LSB/sign only; no complete Opus PCM, external runtime or physical/realtime claim. Independent installed consumer separately required.

## SILK signed Q23 reconstruction (development) Exact RFC Table53/LCG, complete padded raw metadata validation then actual samples only, signed23 range refusal before allocation; independent six offset/four seed vectors. Actual standalone2/public1 × Source/WBC/native strict0. No prediction synthesis/PCM or device claim.

SILK pitch Tables29–36 metadata only; explicit caller context, raw unclamped primary/delta and per-subframe clamps, actual standalone2/public1 each3 strict0.

SILK LTP Tables37–43 filter/scale/seed metadata only; signed Q7 taps and conditional Q14 scale + always-coded seed; actual standalone3/public1 each3 strict0.

SILK gain Tables11–13 exact log indices and Q16 gains, explicit caller context; independent all64 values, actual standalone3/public1 each3 strict0, no synthesis/PCM.

SILK LSF Tables14–19 both entropy index stages, signed int8 residual indices −10..10 and order10/16; exact independent vectors, actual standalone2/public1 each3 strict0, no dequantization/LPC/PCM.

SILK LSF residual Tables20–22 exact reverse Q10 dequantization with signed indices and arithmetic floor, 64 selector rows independent 3328-byte aggregate; actual standalone2/public1 each3 strict0. No coarse weighting/LPC/PCM.

SILK normalized LSF Q15 reconstruction/stabilization and Q12 LPC Tables23–25/27–28, RFC8251 §§6/7 saturation, both bounded range/inverse gain limiters. Independent 192× exact10560B and eight extremes. Actual standalone3/public1 each3 strict0. No interpolation/filter sample application/PCM.

- v0.9.0 exact official Mac ARM64 stock0 aggregate strict438/22 zero, 52 files 123 each Source/WBC/native, no skips/unsupported/failures, aggregate SHA256 `372ef280b1128d37fe51e179bdb8f8ef153634c8f0614c28220de72552f1d8cf`. Added bounded SILK Q23/pitch/LTP/gain/LSF Q15 and LPC Q12 parameters including RFC8251 safety; no full Opus PCM/sample prediction/interpolation or device/realtime. Separate exact installed source consumer required.

SILK LSF Table26 interpolation actual standalone3/public1 each3 strict0, explicit same-order stabilized previous/current and availability; 20ms factor consumed even reset, 10ms no read, signed-floor Q15 both detached, existing Q12 converter direct. No PCM.

SILK explicit unvoiced/inactive Q24 sample recurrence reference to detached Q31LE, owner epoch and ordered sequence, checked parsed carrier geometry, exact stabilized LSF-to-Q12 authority, bounded unclamped 10/16 sample history and output-only clamping; refuse before state commit. Actual independent synthetic standalone2 each3 strict0, public1 each3 strict453/23 zero. No voiced LTP/rewhitening, packet decode, stereo, bit-exact Opus, device or realtime.

SILK mono10/20ms header VAD/LBRR and explicit frame type/offset metadata (RFC6716 §4.2.3/Table9–10); caller supplies actual frame position and active context, LBRR bit never authorizes skip. Actual independent14 witnesses and standalone2 each3 strict0, public1 each3 strict459/24 zero. No packet-to-PCM or full Opus.

Restricted mono SILK-only code0 NB/MB/WB 10/20ms inactive/unvoiced packet Q24 reference to native-rate Q31LE; sole range reader, final actual bit extent and transactional history/previous gain/LSF. Refuse LBRR, voiced, stereo, multiframe, DTX empty, rate switch, other profiles and no automatic PLC. Actual standalone2 each3 strict0 (nine mixed synthetic vectors and two genuine original independent developer libopus NB20 packets); public1 each3 strict469/25 zero. Not bitexact/general Opus, no resampling, physical/realtime or external runtime.

- v0.10.0 actual stock Wang1.0.11 Mac ARM64 CWANG=0 strict469/25 zero, 60 files136 each Source/WBC/native (408 executions), unchanged exact83 readset/lock/version and no skips/failures/unsupported. New explicit previous/current LSF, unvoiced/inactive bounded Q24 sample reference, single mono header/type and restricted mono code0 SILK-only inactive/unvoiced packet composition to native-rate Q31LE. No bitexact libopus/full Opus, arbitrary PCM output, voiced/LBRR/stereo/hybrid/CELT, multiframe, physical/realtime or external runtime. Aggregate receipt `72179dc92dbc67eb65370e62a8e67e8e12ad1934914add908ac4f66d37d2a413`; independent exact immutable-tag installed consumer still required.

Explicit single 5ms voiced SILK residual numerical Q24 reference via `ReconstructSilkVoicedResidualQ24`: caller supplies exact old clamped/current unclamped aligned histories, selected stabilized LSF, Q23 excitation and typed subframe parameters; bounded signed64 floor/gain scaling and shared five-tap codebook, explicit residual bound, detached signed64LE Q24 result. Actual independent six rational synthetic vectors; standalone2×3 strict123/8 and public1×3 strict476/26 zero. No voiced sample/packet decoding, PCM, full/bitexact Opus, hardware or realtime. Stable v0.10.0 immutable.

Explicit named `NewSilkFrameReference(rate)` numerical owner with caller-supplied unvoiced/inactive or voiced typed parameters, sole shared exact split signed-floor LPC Q24 sample step and existing voiced residual per subframe. Fixed clamped history ring≤306 and separate unclamped prior≤16, candidate≤320 samples, epoch/sequence transactional and detached native-rate Q31LE output-only clamp. Actual original 12 exact independent mixed frame transitions and 3 recovery, late sample bound refusal/retry, old unvoiced and restricted packet unchanged regressions: standalone6×3 strict157/11, public3×3 strict490/28 zero. No voiced packet/full/bitexact Opus, standard resampling, hardware/realtime or external runtime; stable0.10.0 immutable.

Explicit new `NewSilkMonoVoicedPacketReference(rate)` opt-in adds type2 only to prior mono code0 SILK-only 10/20ms fixed internal-rate six configurations/no LBRR; original entry still inactive/unvoiced only. Sole existing parser uses exact interval-zero absolute pitch/LTP filters/scale/seed before existing pulses, final bit extent and shared transactional clamped/unclamped frame Q24 owner. Detached native-rate Q31LE; actual15 synthetic mixed and genuine developer nonmusical diagnostic prefix4 NB20 incl two voiced, standalone4×3 strict180/14 and public2×3 strict494/28 zero with old unchanged tests. Prior strict take failures retained; no bitexact/full/standard resampling/stereo/hybrid/multiframe/PLC/physical/realtime/external runtime claim. Stable0.10.0 immutable.

- v0.11.0 exact aggregate stock Wang1.0.11 Mac ARM64 CWANG=0 strict494/28 zero,66 files145 each Source/WBC/native (435 actual),92 source closure and manifest/toolchain/lock unchanged, no skips/fail/unsupported. Explicit voiced residual/frame and separate opt-in voiced numerical single mono code0 SILK packet reference only, original constructor refuses voiced and prior bytes unchanged. No full/bitexact Opus, standard resampling, other profiles, physical/realtime/runtime external. Actual aggregate `e4816fcc9dececee5f1df37bccb71de8e5cf93b814146dbbfdf40b096b3aa96a`; independent exact installed consumer separate.

Additive FIR development: existing batch/stream explicit 8/12/16k→48k ratios6/4/3 via same sole Q30 table selector/48-tap recurrence and bounded48 carry/24 lookahead. Independent15 synthetic vectors; actual standalone2+prior10 each3 strict88/2 and public1+prior3 each3 strict497/28 zero. Old invalid pair now 8→44.1k, exact unchanged assertions; no standard Opus resampler/packet integration/device/realtime claim; stable0.11.0 immutable.

`NewSilkPlayback48k` separate explicit caller-supplied restricted mono numeric packet result bridge, exact metadata/epoch/sequence/geometry preflight, same sole FIR stream and fixed24 native-frame lookahead, exact48kHz output start/count and Finish tail source sequence0, cap retry/cancel/reset/caller detachment. Independent13 original nonmusical packet numerical oracle→batch FIR exact chunks/tail, actual5+public1+prior3 each3 strict231/16 and510/29 zero. No provenance authentication, decoder transaction, standard Opus/bitexact/full codec, stereo/device/realtime/quality. Stable0.11 immutable.

- v0.12.0 exact aggregate stock Wang1.0.11 Mac ARM64 CWANG=0 strict510/29 zero,70 files154 each Source/WBC/native (462 actual),97 src/test unchanged with manifest/toolchain/lock, no skip/fail/unsupported. Explicit three additive FIR profiles and independent caller-supplied numerical SILK reference playback48k only; no provenance authentication/decoder transaction/standard Opus/bitexact/full codec/device/quality/realtime. Prior stable0.11 unchanged. Aggregate `abb939b73cbdc8249aac5f1ee16778df9d154b5477a6dfc6c6126fa64f642ed0`; exact installed consumer separate.

Known-final PCM16 sequential RIFF/RF64 writer development via NewWavPcm16Writer: shared classic fmt/header authority old batch PCM+float unchanged, RF64 ds64 first/sentinels and checked logical1TiB payload, explicit mode, ≤1MiB Q31 input/≤512KiB detached output, one header/payload lease + exact owner epoch/token/full byte Ack, no sink proof/replay/rollback, exact Finish. Independent tiny complete split wires and virtual header-only RIFF/4GiB/1TiB, actual3+public1+old8 each3 strict112/4 and535/31 zero. No RF64 reader/unknown final length/seek/device/physical/huge actual/realtime, v0.12 immutable.

- v0.13.0 aggregate official Wang1.0.11 Mac ARM64 CWANG=0 strict535/31 zero,72 files158 each Source/WBC/native (474 actual), exact101 source/test/manifest/toolchain/lock unchanged. Known-final explicit sequential PCM16 RIFF/RF64 caller leases and shared old batch header, checked virtual1TiB header only, no direct sink/proof/rollback, unknown length/seek/reader/huge actual/device/realtime. Prior0.12 immutable. Aggregate `22fcc967fe18cf0645d528698a8ddfc100cafe776279532c692825f86ea1f3b0`; independent exact installed consumer separate.

- Development after v0.13: `InspectKnownPcm16Header` exact canonical PCM16 RIFF44/RF6480 inverse using sole writer header authority, ds64/table0/sentinels/≤1TiB logical; `NewWavPcm16Reader` scalar owner, exact epoch/absolute offset/complete ≤512KiB PCM16 row chunks, shared PCM16→Q31 conversion detached ≤1MiB, preflight cap/refusal retry, exact finish/cancel. Actual standalone4×3 + public4+prior12 each3; zero diagnostic. Virtual header only, no fake transfer/general RF64/unknown chunks/seek/source proof/file/device. Prior v0.13 writer-only scope stays immutable.

- v0.14.0 exact aggregate official Wang1.0.11 Mac ARM64 CWANG=0, strict556/32 zero,73 files162 each Source/WBC/native (486 actual),103 source/test and manifest/toolchain/lock unchanged. Strict known canonical RIFF44/RF6480 supplied complete PCM16 rows only, detached Q31 and virtual logical boundaries, no general RF64/physical/source proof/large transfer. Prior0.13 immutable; aggregate `88675da1f88035f921c0d3c97025fcc9f755b54629f225e59fc2037ed8acceba`, independent tag-installed separate.

- Development after v0.14: `NewFlac16SequentialWriter` known total 1..2^36−1, aligned PCM16 Q31 fixed4096/final short, detached header42/frame≤16400 lease and exact epoch/token/full ACK, CRC8/16, unknown zero frame-byte bounds/MD5; virtual header only. Shared sole old batch authority now uses bounded extra per-block scratch≤24592 plus copy, exact bytes/MD5 retained. Standalone4×3 and corrected affected24×3 strict107/4 and575/32 zero; both ownership refusal raws and wrong WAV-only harness retained, zero FLAC counted in erroneous run. No sink/replay/rollback/file/device/huge/full codec. Receipt `scripts/FlacSequentialReceipt.json`.

- v0.15.0 exact aggregate official Wang1.0.11 Mac ARM64 CWANG=0 strict575/32 zero,74 files166 each Source/WBC/native (498 actual),104 source/test and manifest/toolchain/lock unchanged. Known-total PCM16 fixed-block FLAC sequential explicit caller lease, shared old bytes with bounded extra batch scratch, virtual header only; no sink/file/device/general codec. Aggregate `24bbd151a4aa60a8bdb1928b6a2ae69523ca10e1ebb92308458774712fbcc14b`; independent exact tag-installed separate, old0.14 immutable.

- Development after v0.15: `InspectKnownFlac16Header`/`NewFlac16SequentialReader` strict canonical42 known-total PCM16 fixed4096/final short, all-zero unknown MD5 only (known refuses), one complete caller frame≤65536 exact offset/epoch, sole shared CRC/subframe/decorrelation and detached Q31≤32768, commit after full validation, explicit finish/cancel. Old full decoder bounded per-frame extra workspace≤524280 plus128 coeffs and copy, old PCM16/24/MD5 verified unchanged. Actual corrected standalone4×3 and package28×3 strict123/4 and593/32 zero. First oracle-only literal typo retained no tests then. Virtual maximum head only; no stream proof/file/device/seek/full codec. Receipt `scripts/FlacSequentialReaderReceipt.json`.

- v0.16.0 exact aggregate official Wang1.0.11 Mac ARM64 CWANG=0 strict593/32 zero,75 files170 each Source/WBC/native (510 actual),105 source/test and manifest/toolchain/lock unchanged. Known canonical FLAC16 complete-frame reader zero MD5 only, bounded detached output and virtual header, shared old whole-file verification/copy. Initial load cap44 green steps; verified initial88 raw then missing182 only, no duplicate. Aggregate `f44a44688da4356a8a79f051fed184587a765b45ff072698ff3247ff0527522d`; independent tag-installed separate, prior0.15 immutable. No general codec/file/device/stream provenance.

- Development after v0.16: opt-in `EncodeFlac16Rice` aligned Q31 PCM16 batch only ≤262144 frames, fixed4096/final short, output≤4MiB, explicit abstract work bound; exact per-channel constant/verbatim vs fixed0–4 Rice4 partition0 k0..14 strict-smaller selection, no expansion against old baseline, shared predictor/prefix/CRC/MD5, old default/sequential bytes unchanged (small prefix allocation/copy). Independent tiny synthetic wire and old decoder MD5; actual6×3 standalone and34×3 package strict131/4,602/32 zero; initial E_VAR_OWNER retained. No sequential compressed API, full codec/LPC encoder/performance/device claim. `scripts/FlacRiceEncodeReceipt.json`.

- v0.17.0 exact aggregate official Wang1.0.11 Mac ARM64 CWANG=0 strict602/32 zero,76 files176 each Source/WBC/native (528 actual),106 source/test and manifest/toolchain/lock unchanged. Opt-in PCM16 batch fixed0–4 Rice4 partition0 exact cost/non-expansion, shared predictor/wire/CRC/MD5, unchanged old default and sequential. Synthetic wire only; no full encoder/sequential compressed/device/quality promise. Aggregate `4c5b8278569f18d03878b3ca5928ddd5cc858bbcf21b8acf778d7e8d68a7f142`, independent exact tag-installed separate; old0.16 immutable.


Development after v0.17: explicit `NewFlac16RiceSequentialWriter(rate,channels,declaredFrames,epoch,maxWorkPerFrame,maxTotalWork)` on the same existing known-total PCM16 lease owner. Fixed4096/final short, exact aligned Q31, detached header/frame, sole deterministic per-channel fixed0–4/Rice4 planner and frame/CRC authority; no change to old batch/default sequential wires or APIs. Canonical42 unknown zero MD5/frame-byte bounds. Abstract charge per block `300000+192*block*channels`; largest block preflight and cumulative `ceil(total/4096)*300000+192*total*channels`, bounded respectively1872864 and31421443866240. Planned/Accepted/PendingWork zero on default; header work0; pending only after successful frame lease, exact whole epoch/token ACK commits once, cancel clears pending. No attempt/runtime/physical sink/unknown-length/full codec claim. Virtual maximum header only, no ACK/large transfer. Tiny independent prior frame vectors (multi4099, stereo29, fallback, constant); matching reader detached Q31, cap/epoch/token/cancel. Official Wang1.0.11 Mac ARM64 CWANG=0 strict137/4 and 609/32 zero, standalone5×3 and affected39×3 green. Receipt `scripts/FlacRiceStreamReceipt.json`. Prior v0.17 immutable; new stable pending.


## v0.18.0 exact aggregate qualification (source-release candidate)

Explicit known-total compressed sequential PCM16 FLAC on same owner; sole deterministic fixed/Rice4 frame authority, canonical unknown MD5, abstract planned block/cumulative caps and pending→accepted only on exact full ACK. Default/old bytes and APIs unchanged; caller-supplied complete samples and explicit leases, no physical sink, arbitrary/unknown total, full codec or throughput claim. Tiny prior synthetic wire and exact matching reader Q31, virtual maximum header only. Official Wang1.0.11 Mac ARM64 CWANG=0 strict609/32 zero,77 test files181 each Source/WBC/native (543 actual), exact107 source/test with manifest/toolchain/lock unchanged. Aggregate `f16c282ee68990b9dfb5640f24fa26eb19be492231b2ddb0a1faa3d587766ddc`; independent exact tag-installed separate, prior0.17 immutable.


Development after v0.18: explicit `NewImaAdpcmWavWriter(rate,channels,blockAlign,declaredFrames,epoch)`, classic RIFF60 only, known fact count1..u32 and checked 52+dataBytes≤u32. Existing IMA mono/stereo8–192k block geometry and sole step/predictor/nibble/initialIndex; Q31 truncates toward zero to PCM16 exactly as prior lossy algorithm. Full blocks and only logical final shorter; repeat last logical sample for physical final block, fact trims it. Exact detached header/block≤65535B leases and complete caller Q31 block≤524280B; full epoch/token/bytes ACK only then committed frame/offset; cancellation terminal, no implicit replay/sink proof. Shared owned header/block authority introduces bounded extra old batch per-block allocation/copy, no retained block list; exact old wire and decoded Q31. Virtual fact/RIFF boundaries header only (no ACK or huge data). Tiny independent original nonmusical mono/stereo11 and fractional3. Official Wang1.0.11 Mac ARM64 CWANG=0 strict80/2 and 629/32 zero, standalone5×3 and affected12×3 green (prior two IMA encode, two decode, three VoicePublic unchanged). Receipt `scripts/ImaStreamReceipt.json`. No RF64/unknown total/file/device/general codec/quality claim. Prior v0.18 immutable; new stable pending.


## v0.19.0 exact aggregate qualification (source-release candidate)

Known-total classic RIFF IMA ADPCM header and block writer, explicit detached lease/ACK, sole existing deterministic predictor/nibble/step and shared owned header/block authority. Exact original wire and lossy Q31/fact final repeat, bounded additional old per-block allocation/copy. Virtual uint32 fact/RIFF only header, no ACK or real huge. No RF64/unknown-length/file/device/general codec/quality. Official Wang1.0.11 Mac ARM64 CWANG=0 strict629/32 zero,78 files186 each Source/WBC/native (558 actual), exact108 source/test and manifest/toolchain/lock unchanged. Aggregate `97134a874f3b6872b95b08b7bd9685b06aefe67b71ae95d303cc2ebb6e0447fb`, independent exact tag-installed separate; v0.18 immutable.


Development after v0.19: explicit `InspectKnownImaAdpcmWavHeader(raw)` and `NewImaAdpcmWavReader(header,epoch)` only exact canonical60 classic RIFF matching existing writer, full byte reconstruction using shared scalar geometry/header, checked uint32 fact/data/RIFF extents. Caller supplies one exact complete stored block≤65535B per `ReadBlock(epoch,absoluteOffset,data,maxOutputBytes)`, all stored nibbles and channel index/reserved checked including logical final padding; detached Q31≤524280B output only declared logical rows. Exact epoch/offset/remaining/cap before conversion; commit scalar progress only on full success, no reader ACK unlike writer; finish exact count and offset, cancel terminal. Old broader bounded whole RIFF geometry unchanged; shared detached block decode adds bounded per-block scratch≤524280 plus checked copy, no retained block list; old exact lossy Q31 and original writer bytes unchanged. Virtual uint32 fact/RIFF boundary header only; no giant input or progress. Tiny independent prior mono/stereo/fractional exact wire and Q31, old batch and matching writer/reader, malformed header/channel/extent and cap/stale refusal. Official Wang1.0.11 Mac ARM64 CWANG=0 strict96/2 and 647/32 zero, standalone5×3 and affected17×3 green. Receipt `scripts/ImaReaderReceipt.json` (prior exact `scripts/ImaStreamReference.py`). No RF64/unknown length/general reader/seek/file/device/audio quality claim. Prior v0.19 immutable; stable pending.


## v0.20.0 exact aggregate qualification (source-release candidate)

Canonical known-total IMA ADPCM RIFF60 reader matching current writer, complete caller block and exact epoch/offset/cap before detached logical Q31, all stored nibbles including final padding, commit only complete valid conversion, no reader ACK. Sole shared scalar/header and block decoder; old broader bounded whole parser preserved with bounded additional per-block scratch and copy. Original lossy Q31 and writer bytes exact, tiny independent prior vectors, virtual max header only. No RF64/general reader, unknown length, file/device/seek or quality claim. Official Wang1.0.11 Mac ARM64 CWANG=0 strict647/32 zero,79 files191 each Source/WBC/native (573 actual), exact109 source/test with manifest/toolchain/lock unchanged. Aggregate `88b915a2256671f7d50b4f302e5dbd48f5f1182d7cbe8fb2ce619b6935d22243`; independent exact tag-installed separate, prior v0.19 immutable.


Development after v0.20: `InspectAiff(data,maxInputBytes)` and `DecodeAiffQ31(data,firstFrame,frameCount,maxInputBytes,maxOutputBytes)` native bounded Audio IFF 1.3 PCM import; FORM AIFF exact size, COMM18 and SSND exactly once in either order (SSND offset/blockSize zero), ancillary chunks extent-checked/skipped, zero odd pad, no metadata interpretation/loop claim. Signed BE8/16/24/32 mono/stereo → detached interleaved Q31LE exact scalar scaling; positive normalized binary80 integer8–192k only, explicit integer high-bit/divisibility and low32 zero, no float rate rounding. Input/output≤64MiB, ≤4096 chunks, checked frame extent and window including empty; no AIFC/compression/float/encode/noninteger rate/device/seek/physical. Additive `Detect` FORM+AIFF magic only, not validation, AIFC unknown, prior detection unchanged. Apple original specification: https://mmsp.ece.mcgill.ca/Documents/AudioFormats/AIFF/Docs/AIFF-1.3.pdf . Tiny independent Python struct signed integer endpoints, five images and exact rate words/full/window, malformed/duplicate/missing/pad/cap, actual official Wang1.0.11 Mac ARM64 CWANG=0 strict54/2 and 654/33 zero, standalone6×3 and affected9×3 green (old Audio2 unchanged, new magic recognition1). Receipt `scripts/AiffReceipt.json`. Prior v0.20 immutable; stable pending.


## v0.21.0 exact aggregate qualification (source-release candidate)

Bounded native AIFF PCM import, signed BE8/16/24/32 mono/stereo to detached Q31LE, exact positive normalized integer binary80 sample rate8–192k, checked FORM/COMM/SSND and ancillary extent/zero odd pad, complete frame/window and cap. Detect FORM+AIFF is magic recognition only, AIFC unknown, old detection unchanged. No AIFC/compression/float/encode/noninteger rate/physical device/file/general metadata claim. Official Wang1.0.11 Mac ARM64 CWANG=0 strict654/33 zero,80 files198 each Source/WBC/native (594 actual), exact111 source/test and unchanged manifest/toolchain/lock. Aggregate `1c21ceadbb91f4dc37b303975dd9e9e03d6574d5c059e9aeb3c668c1c516c668`; independent exact tag-installed separate, prior v0.20 immutable.


Development after v0.21: opt-in `InspectWavExtensiblePcm(data,maxInputBytes)` / `DecodeWavExtensiblePcmQ31(data,firstFrame,frameCount,maxInputBytes,maxOutputBytes)`. Explicit RIFF/WAVE integer PCM extensible fmt40/cb22/PCM GUID only, fmt before unique data, optional exact fact, exact extents and zero odd pad, bounded ≤4096 chunks and input/output≤64MiB. 1..8 channels, 8–192k, 8/16/24/32-bit container and positive valid bits≤container; nonzero known18-bit speaker mask with popcount exactly channels. `SpeakerAt(index)` returns ascending one-bit speaker flag or 0 out of range; no remap/mix. Valid bits left-aligned, selected window unused low bits must be zero before allocation. Native unsigned8/signed16/24/32 exact interleaved Q31LE uses same old raw PCM/float sample scalar and sole RIFF cursor/window; existing old public interfaces and old acceptance unchanged (new strict checks opt-in only). No floating extensible, zero/reserved/ambiguous speaker masks, downmix, encode, RF64, file/device/physical or generic conformance. Independent original tiny Python struct/UUID signed/unsigned endpoint and 5.1/7.1 mask/valid-bit window controls; 4096 chunk boundary ~32KiB only. Official Wang1.0.11 Mac ARM64 CWANG=0 strict661/33 zero and affected10+4+3 cases each Source/WBC/native (51 actual). Receipt `scripts/WavExtensibleReceipt.json`; primary refs https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/ksmedia/ns-ksmedia-waveformatextensible and https://learn.microsoft.com/en-us/windows-hardware/drivers/audio/channel-mask . Prior v0.21 immutable; stable pending.


## v0.22.0 exact aggregate qualification (source-release candidate)

Explicit native WAV extensible integer PCM import: strict fmt40/cb22 PCM GUID, 1..8 channels and known nonzero exact-count speaker mask, ascending flags/wire order, 8/16/24/32-bit containers with left-aligned valid bits and selected low padding zero preflight. Shared old RIFF cursor and Q31 window scalar; old PCM/float API and acceptance unchanged. No float extensible, remix/downmix, encode, RF64, file/device/physical or generic conformance. Official Wang1.0.11 Mac ARM64 CWANG=0 strict661/33 zero,81 files208 each Source/WBC/native (624 actual), exact112 source/test and unchanged manifest/toolchain/lock. Aggregate `d9a2af88c00a86a50c46bbceb0d14c20ac353829e7ec55a78b2a94b29e03c8b7`; independent exact tag-installed separate, prior v0.21 immutable.


Development after v0.22: explicit `EncodeWavExtensiblePcmQ31(samples,rate,channels,containerBits,validBits,speakerMask,maxOutputBytes)` canonical finite classic RIFF/WAVE fmt40/cb22 integer PCM GUID,68-byte header with no fact/ancillary and exact zero odd pad. Same profile as prior importer:1..8 channels,8–192k, 8/16/24/32-bit container,1..container valid bits and exact known nonzero speaker mask count. No remap/downmix. Explicit lossless policy: caller interleaved signed Q31LE must contain complete frames and every sample exact divisible by 2^(32−validBits), verified before output allocation; selected width shares existing classic PCM scalar output. ≤64MiB input/output cap, checked classic RIFF uint32 size, empty accepted. Existing prior reader/profile validators and GUID, base RIFF/fmt/data header and old classic PCM/float quantization scalar shared; old classic/RF64 APIs/bytes unchanged. No implicit rounding, float-extensible, RF64 extension, stream/file/device/quality/general format. Tiny independent canonical Python struct/UUID wire from prior original nonmusical Q31 endpoints (including 20-in24/24-in32/5.1/7.1, odd pad/empty), exact reader roundtrip and old classic fractional truncation. Actual Wang1.0.11 Mac ARM64 CWANG=0 strict667/33 zero and affected8+10+4+3+3+1+4=33 each Source/WBC/native (99 actual). Receipt `scripts/WavExtensibleEncodeReceipt.json`. Previous v0.22 immutable; stable pending.


## v0.23.0 exact aggregate qualification (source-release candidate)

Explicit canonical WAV extensible integer PCM export, fmt40/cb22 PCM GUID and68-byte header, exact speaker metadata and valid-bit Q31 divisibility before output allocation, no implicit rounding. Shared prior importer format/GUID and sole existing RIFF/fmt/data/scalar authority; old classic PCM/float quantization, RIFF/RF64 and reader wire unchanged. No downmix/float-extensible/RF64 extension/stream/file/device/general claim. Official Wang1.0.11 Mac ARM64 CWANG=0 strict667/33 zero,82 files216 each Source/WBC/native (648 actual), exact113 source/test and unchanged manifest/toolchain/lock. Aggregate `92c4847d3087e82fed7a2affc01c91a6b078f2b138151452d66fc6b2ba697d58`; independent exact tag-installed separate, prior v0.22 immutable.


Development after v0.23: explicit `InspectCafPcm(data,maxInputBytes)` / `DecodeCafPcmQ31(data,firstFrame,frameCount,maxInputBytes,maxOutputBytes)`. Finalized Core Audio Format v1/flags0, exact first desc32, LPCM flags0 signed big endian or2 signed little endian, mono/stereo packed integer8/16/24/32, one frame per packet/exact bytes per frame; positive normalized binary64 exact integer rate8–192k, no rounding. Checked signed64 chunk sizes (high word zero for bounded input), exact unpadded chunk extents, unique data with UInt32 edit count as metadata only, complete frames, ≤4096 chunks and ≤64MiB input/output and checked window incl empty. Ancillary chunks extent-checked/skipped, no channel layout or metadata semantics; pakt refused (no trim interpretation), unknown-length data refused. Shared sole integer scalar read with existing AIFF BE and WAV LE/unsigned8 exact; existing float path, old APIs and acceptance unchanged. Detect deliberately unchanged; use explicit API. No unpacked24/float/compressed/encode/unknown length/file/device/physical or full CAF conformance. Apple primary https://developer.apple.com/library/archive/documentation/MusicAudio/Reference/CAFSpec/CAF_spec/CAF_spec.html . Independent original tiny Python struct BE/LE signed endpoints and rate words, order/no pad/window/empty/edit, malformed/header/cap/49KiB chunk cap only. Actual official Wang1.0.11 Mac ARM64 CWANG=0 strict675/35 zero, new10 + prior31 each Source/WBC/native (123 actual). Receipt `scripts/CafReceipt.json`. Prior v0.23 immutable; stable pending.


## v0.24.0 exact aggregate qualification (source-release candidate)

Bounded finalized CAF v1 packed signed BE/LE PCM import, mono/stereo8/16/24/32 flags0/2, exact binary64 integer8–192k, first desc32, unique known-size data and checked 64-bit chunk sizes/no implicit pad, no pakt trim metadata interpretation. Shared sole old AIFF/WAV integer Q31 scalar with old float path/acceptance and Detect unchanged. No full CAF, compressed/float/unpacked/unknown-size/encode/file/device/general. Official Wang1.0.11 Mac ARM64 CWANG=0 strict675/35 zero,83 files226 each Source/WBC/native (678 actual), exact116 source/test and unchanged manifest/toolchain/lock. Aggregate `247cc651996d4d28a91fe0ba636d0307bfde56077c1408b6514fcb0497ebad2c`; independent exact tag-installed separate, prior v0.23 immutable.
