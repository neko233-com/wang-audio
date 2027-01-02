# wang-audio

[English](README.md) | 简体中文

纯 Wang 小端 RIFF/WAVE PCM 与 IEEE float32 采样，以及音频格式魔数检测，无外部可执行程序或 C 工具链。

## API

- `Detect` 检测 WAV/MP3/OGG/FLAC/MIDI
- `ParseWav` 解析 fmt/data 块，返回声道、采样率、位深、字节率与时长
- `DurationMs` 快捷函数

## 测试

```bash
CWANG=0 wang test tests/*.test.wang
CWANG=0 wang test --native tests/*.test.wang
```

仅支持完整小端 RIFF PCM（8/16/24/32 位），检查容器、数据块、奇数填充、元数据及数据对齐。DataOffset 为十六进制字符串字符索引，DataBytes 为字节数。Detect 仅检测前缀，区分 ADTS 和 MP3，不代表解码。WavDurationMs 对无效或不可表示输入返回 0。

## 原始字节 PCM（Wang 1.0.11）

- `InspectWav(data,maxInputBytes)` 读取完整 RIFF/WAVE，返回字节偏移、采样帧、格式码（1 PCM，3 IEEE float）、声道、采样率、位宽和对齐。支持单/双声道 8–192 kHz、PCM 8/16/24/32 位及 float32；普通 fmt、可选且一致的 fact、未知数据块及奇数填充均有边界校验。
- `DecodeWavQ31(data,firstFrame,frameCount,maxInputBytes,maxOutputBytes)` 返回独立的交错 Q31 小端有符号 32 位字节。PCM8 为无符号（128 静音），其余 PCM 为有符号。整数位宽转换精确，float NaN/无穷大拒绝，有限值裁剪到 [-1,+1] 后向零量化，+1 对应 2147483647。只解码选择的帧窗口。
- `EncodeWavQ31(samples,rate,channels,bits,formatCode,maxOutputBytes)` 接收交错 Q31 字节并生成完整 RIFF。整数格式向零量化，不加抖动；float32 以 binary32 舍入并携带 fact 帧数。输入/输出硬上限各 64 MiB，支持调用方更低预算。失败返回 `Ok=false` 及空字节，无部分结果或文件副作用。

原 `ParseWav(hex)` 仅用于头部探测，新接口不需要 hex 中转。不宣称 FLAC/MP3/AAC/Ogg/Vorbis/Opus/MIDI 解码、RF64、扩展 WAV、多声道布局、流式文件 IO、硬件播放或实时分配能力。独立 `scripts/WavReference.py` 用 Python 标准库构造五份完整 RIFF；Wang 测试逐字节核验。官方 Wang 1.0.11 Mac ARM64 `CWANG=0` 实测所有权检查通过、Source VM/WBC/Native 各 6/6，仅合成小数据，非硬件或其他平台认证。依赖锁不变。

## FLAC 独立 PCM16 帧子集

- `EncodeFlac16` 接收可精确表示为 PCM16 的 Q31 交错字节；非 PCM16 对齐值拒绝。输出标准 `fLaC`、4096 固定块（末帧可短）、独立单/双声道 constant 或 verbatim 子帧、规范帧编号、STREAMINFO、CRC-8/16 与 PCM16 MD5。constant 可压缩，暂不支持通用预测压缩。
- `DecodeFlac16` 校验完整有界文件、元数据、帧顺序、块几何、两个 CRC 与实际非零 MD5。全零 MD5 表明未知。`Md5Present` 表示非零摘要，`Md5Verified` 仅在解码器真实校验完整采样摘要后为 true；编码器计算摘要但不声称独立反解校验。MD5 是格式损坏检验，不是安全认证。
- `DecodeFlac16Window` 完整校验、解码后返回独立窗口，并受全流及窗口预算约束。输入/解码硬上限各 64 MiB，元数据 1 MiB/64 块。不是无界流式读写或常量内存随机定位。

解码器另支持 fixed predictor 0–4 阶、Rice4/Rice5 分区及 escape 原始残差，精确处理非字节对齐声道。编码器仍为 constant/verbatim。当前开发解码新增 LPC、wasted-bit 和声道去相关；历史v0.5.0范围为PCM16固定块；开发分支另增加可变块及显式PCM24解码。独立 Python 合成参考与 macOS `afconvert` 文件解码采样 17 帧双声道完全一致；外部程序仅开发对照，不进入 Wang 运行时。依 RFC 9639 独立实现，不复制参考实现代码；不宣称完整 FFmpeg 替代或生产性能。

官方 Wang 1.0.11 Mac ARM64 `CWANG=0` 最终 FLAC 所有权检查通过；4 项解码/编码/完整性测试 Source VM/WBC/Native 各 4/4，公共入口适配各 1/1；包含独立完整文件字节核验、两个帧及末短帧、窗口和错误摘要拒绝。非真实硬件、流式或其他平台认证。

独立 `scripts/FlacRiceReference.py` 合成 fixed/Rice 两种方法、所有预测阶数、escape 分区、以及 CRC 合法但残差/填充非法样例。macOS afconvert 文件独立解码六份正例（两种 Rice 方法、0–4 阶预测），每份16帧双声道 PCM 完全一致。官方 Wang1.0.11 Mac ARM64 stock0 所有权严格检查通过，9项 codec 测试 Source VM/WBC/Native 各9/9；v0.3.0 集成全部17项各17/17（WAV6、FLAC9、公共入口2），含 CRC 合法但分区样本数等于预测阶数的规范拒绝。仅合成有界子集；非通用压缩、硬件或性能认证。

## Ogg 容器 / Opus 包封装

`DemuxOgg` 校验有界完整单逻辑流、CRC32、串号/页序、BOS/EOS、lacing 与跨页包。双遍校验后分配精确私有索引与交错包字节，`PacketAt` 返回独立副本与起止页；页末包附有效 granule。输入/载荷64 MiB、页16384、包65536、单包1 MiB 硬上限及调用方预算。拒绝串接、多路流、未完成/损坏页，无部分输出。

`OpusPacketDuration48k` 验证 TOC/CBR/VBR/填充/包长/120ms 上限并返回48k采样帧时长，不是音频解码。`InspectOggOpus` 校验 canonical mapping0 单/双声道 OpusHead v1、UTF8 tags、累计 granule、pre-skip 与末包 trimming，只返回元数据；不支持 PCM DSP、PLC/FEC、多路、硬件或实时能力。

独立已安装开发对照工具对合成1440帧单声道 PCM 生成真实339B Ogg Opus 并解码精确1440帧；另独立构造静音容器解码1488帧。官方 Wang1.0.11 Mac ARM64 stock0 strict 通过，6项容器测试及1项公共入口 Source VM/WBC/Native 各7/7。无外部运行时进程、无商业音乐素材。独立实现 RFC3533/6716/7845/8251 封装，非 Opus 音频算法实现。

`MuxOgg` 接收已编码的包和顺序 granule，构造完整 Ogg 页链（每包独立页链），精确255字节 lacing、末零长度段、续页、BOS/EOS、CRC/页序。单包1 MiB/页16384/包65536/输出64 MiB和调用预算，失败无部分输出或落盘。独立合成 Opus 包 remux 与参考366B完全一致，开发对照解码 PCM 2880B 与原编码流解码逐字节相同。不是 PCM→Opus 编码或流式文件/设备能力。

官方 Wang 1.0.11 Mac ARM64 stock0 严格所有权零诊断；v0.4.0 集成8份测试，各 Source VM、WBC、Native 全28/28通过。含65,025字节终止零段、非法边界拒绝与公共合成 Opus 重封装字节/时间轴验证。无硬件、实时吞吐、流式I/O或通用编解码认证。

开发版 FLAC 解码新增 LPC 1–32阶、wasted-bit、left/side、right/side、mid/side；LPC残差限有符号32位最大绝对值，严格CRC与已知MD5。四份独立合成压缩双声道文件及负数预测/奇数mid-side与合法CRC非法控制，官方 Mac ARM64 Wang1.0.11 stock0 严格零诊断，12项各Source VM/WBC/Native通过（原9+新增3）。FFmpeg仅独立开发对照，不是运行依赖。此扩展进入v0.5.0，不修改不可变v0.4.0；编码仍为PCM16 fixed block constant/verbatim，历史v0.5.0不含变长块及高位宽；开发分支新增解码见下。

公共入口另实测精确mid-side采样及最后一帧窗口，官方严格所有权及公共3项各Source VM/WBC/Native通过。

## 增量 Ogg

`NewOggPageAssembler()` 固定65,307字节单页缓存；`Feed(generation,data,offset,count)` 报告实际消费字节/完整页，`Take(generation)` 返回独立页。`NewOggIncrementalDemux` 的 `FeedPage(generation,page)` 先完整CRC、序号、续页、granule与累计预算验证，再提交状态，仅返回完成包，坏页可原状态重试。`Finish()` 要EOS且无未完成包；`Cancel()` 清除缓存，`Reset()` 显式换代，旧代Feed/Take拒绝。同步单所有者，不承诺设备、网络、并发回调或实时性能。官方Mac ARM64 Wang1.0.11 stock0各3/3独立测试（30B每个切分位置、多页同块、坏页重试、生命周期、65025B续页末零长度段）。非Opus音频解码。

官方 Wang1.0.11 Mac ARM64 stock0 集成 v0.5.0 严格零诊断，10份测试各36/36 Source VM/WBC/Native，含新增LPC、声道去相关、公共增量生命周期。无硬件、并发回调、实时性能或外部进程运行时认证。

开发版 `DecodeFlac24`/`DecodeFlac24Window` 与现有16位入口支持有界固定/可变块（可变块要求STREAMINFO最小最大值不同），规范连续帧/样本编号，短末块，25位side中间值与24位Q31精确×256，已知MD5按3字节有符号小端交错校验。仍要求已知正样本数、单/双声道，不宣称其余位宽或流式随机读取；PCM24编码范围见下。官方独立14项测试各Source VM/WBC/Native通过（原12+两组16/24变块控制）。

公共入口严格所有权零诊断，4项各Source/WBC/Native通过。独立合成变块16/24位文件经开发专用FFmpeg对照解码，652/978字节PCM与数学参考逐字节相同；无外部程序运行时、设备或实时性能承诺。

## Q31 声道与采样率转换

`ConvertQ31Channels` 8–192k单/双声道交错有符号Q31，单声道复制、双声道向零平均、同声道独立拷贝。`ResampleQ31Linear` 仅线性预览（无抗混叠），有理数相位、精确向下取输出帧数、端点延拓。`ResampleQ31Bandlimited` 四个固定配置48→16/24k与44.1↔48k（同采样率精确直通），48-tap Blackman窗sinc、Q30系数和精确单位增益、有符号64位安全累计、最近舍入及饱和。独立数学系数、DC、冲激、12k→16k抗混叠控制；不宣称通用质量或实时性能。

`NewQ31LinearStream` 线性流式预览与完整输入逐字节一致，最多26帧固定历史，显式generation，`Feed` 输出预算不足不消费输入，`Finish` 精确末帧，Cancel/Reset仅同步所有者控制。每块64MiB有界，总逻辑1e12输入帧；无带限流式、并发回调、设备或网络承诺。官方独立7项各Source VM/WBC/Native通过。

公共Q31转换、流式与带限直流增益入口严格零诊断，1项各Source/WBC/Native通过；无设备性能或外部程序运行时。

## 录制音频时间轴

`NewCaptureMixer` 所有者同步控制48kHz有符号Q31小端单/双声道输入、双声道输出。单调CaptureUs微秒映射最近采样序号，精确FirstFrame/48000与Frames/48000不累计时间误差。扬声器/系统(1)与麦克风(2)独立授权，generation/epoch、序号、时间戳与Q16增益；换授权清空旧数据，拒旧代/授权前输入。小漂移按调用方容差对齐，大正间隙明确计数并输出缺失静音，重叠/迟到/溢出拒绝；不是自动速率校准。固定环≤65536帧、输入≤64KiB、输出watermark与预算，饱和混音。Cancel清空，Reset换代且不继承授权。官方Mac ARM64 Wang1.0.11 stock0严格零诊断，独立3项各Source/WBC/Native通过。无设备捕获、并发回调、实时性能或编码/网络承诺。

公共入口严格所有权零诊断，1项各Source/WBC/Native通过。

## FLAC PCM24编码

`EncodeFlac24` 与16位共用有界固定块constant/verbatim编码，单/双声道Q31严格256倍数对齐，规范帧头/CRC及有符号3字节交错小端MD5。非预测压缩编码。官方Mac ARM64 Wang1.0.11 stock0严格零诊断，15项编解码、5项公共入口各Source/WBC/Native通过。独立72字节合成FLAC经维护者专用FFmpeg解码精确30字节PCM，无运行时外部依赖或设备。

## G.711与IMA ADPCM WAVE

`DecodeImaAdpcmWavQ31` 有界完整WAVE IMA/DVI 0x11单/双声道分组块，严格RIFF/fmt/fact/块/索引/边界，有符号预测及饱和，fact末块精确裁剪。独立两份完整合成样本与FFmpeg维护者对照逐字节一致，末块裁剪28字节前缀一致（FFmpeg输出36字节完整填充块）。无其他ADPCM族。

`DecodeG711Q31`/`EncodeG711Q31` 原始law1 μ-law/law2 A-law，应用层协商8kHz单声道，Q31向零转PCM16后压扩，不自动重采样。每律256码独立解码全部一致；A-law14边界编码全一致，μ-law13/14，PCM16 −1本实现0x7f负零、FFmpeg 0x7e解码−8；ITU G.711表2b归一化决策0/−1/−3，本16位缩放−1为−0.25，明确近零量化约定，正零/+1为0xff，两个零码均解码0；非通用16位编码字节等同。官方严格零诊断，4项编解码+2项公共各Source/WBC/Native通过，无硬件、RTP/实时或运行时外部程序承诺。

## 增量Ogg封装写入器

`NewOggIncrementalMux` 单所有者同步，完整已编码包预验页段与累计预算后复制，单包≤1MiB，累计64MiB/16384页/65536包。`Offer(generation,data,granule,endOfStream)` 有待取包即拒；`Take(generation,maxPageBytes)` 每次独立完整页、精确CRC/页序/BOS/续页/EOS与末包granule，输出预算不足不推进，65025字节精确零段末页。Cancel清空待输出、Reset换代/serial，已交付页不可撤回；Finish仅代表EOS已返回非磁盘成功或网络ACK。官方严格零诊断，4项增量和4项公共各Source/WBC/Native通过；原合成已编码Opus四包精确366字节独立参考，元数据可播放1440采样。不是PCM→Opus、文件/网络、硬件或实时。

## v0.6.0 源码验收

官方Wang1.0.11 Mac ARM64 CWANG=0 严格零诊断，20份测试各Source VM、WBC、Native全64/64（真实执行192项，无跳过或不支持）。新增PCM24 FLAC固定constant/verbatim编码与变块16/24位解码、Q31转换与线性流式预览、固定带限批量转换、所有者录制采样时钟和独立授权混音、IMA WAVE解码/G.711原始压扩及已编码Ogg增量封装。不覆盖Opus音频编解码、通用外部编解码替代、物理录音播放、网络或实时性能，保留上述独立合成对照及明确差异。v0.5.0不可变。

## 原始PCM16LE ↔ Q31LE（开发阶段）

`ConvertQ31ToPcm16LE(samples,channels,rate,maxOutputBytes)` 有符号Q31交错单/双声道，向零除65536精确沿用PCM16 WAVE量化，输出独立拥有的原始PCM16小端、帧数/声道/约定采样率。`ConvertPcm16LEToQ31` 有符号16位精确×65536。完整帧对齐及预算检查，无容器、隐式采样率/声道变换、增益或抖动。官方Mac Wang1.0.11 CWANG=0严格零诊断，2项直接+2项公共各Source/WBC/Native通过，含合成录制混音转PCM16及反向和容量拒绝。无录音设备。

## Opus熵解码基础（开发阶段，非PCM解码器）

`NewOpusEntropyReader` 依据RFC6716 §4.1有界独立帧range解码：精确整数归一化及tell/八分之一位精度、PDF零概率、字节iCDF精度1–8（首符号正概率）、logp≤15、uint32总概率上限均匀整数及末端raw位≤25/次。帧1275字节，调用预算，前端规范虚拟零和读前/末端raw重叠，raw不越实际帧；非法上下文终止拒绝。非CELT/SILK/PVQ/MDCT或PCM音频编/解码，不宣称完整Opus。独立合成整数轨迹与官方Mac Wang1.0.11严格零诊断，3项直接+1项公共各Source/WBC/Native通过。无设备和外部运行时。

## IMA ADPCM WAVE 编码（开发版本）

`EncodeImaAdpcmWavQ31` 接收有界完整单/双声道 Q31LE，向零截断为 PCM16，采用确定性贪心 IMA 半字节与独立块预测器。末块重复最后采样用于填充，fact 保留准确逻辑帧数。76字节单声道和92字节双声道 WAVE 与独立整数参考逐字节一致，维护者用 FFmpeg 对比完整填充PCM一致。不声称听感优化、其他ADPCM族、物理采集、外部运行时或实时性能。

实际 Wang 1.0.11 严格所有权零诊断；4编解码器和3公开测试各通过 Source/WBC/native（每模式7项，含旧控制）。

## v0.7.0 源码验收

官方 Wang1.0.11 Mac ARM64 stock CWANG=0：严格所有权零诊断（315函数/13模块），24测试文件各模式 Source VM/WBC/native 74/74，共222实际执行。相较不可变 v0.6.0，新增直接 PCM16LE↔Q31LE、IMA ADPCM WAVE 编码、RFC6716 熵读取基础；不声称 Opus PCM 解码、物理采集、实时性能或外部运行时。独立安装标签消费者为单独发布验收。

## CELT 脉冲向量索引（开发版本）

RFC6716 有界整数脉冲码本计数、排名/反排名与调用方熵读取器均匀索引；有符号32位LE向量，维数1–256、脉冲0–256，表字节和32位无符号码本大小预检，非法码本不消耗熵。独立闭式计数与20小形状穷举，N=3/K=2全部18向量。官方Wang1.0.11 Mac ARM64 strict0，独立3和公开1测试各Source/WBC/native通过。不声称归一化、扩散、比特分配、MDCT、SILK、Opus PCM/编码、实时或设备。v0.7.0不可变。

## CELT 数学参考（开发版本）

`NormalizeOpusPulseQ30` 接收有界32位LE整数脉冲向量（维数1–256，总L1≤256），输出Q30，零向量保留零；`OpusOverlapWindowQ30` 返回48k的120采样上升窗；`InverseOpusMdctReferenceQ30` 是N120/240/480/960直接未加窗2/N逆MDCT，输入Q30限制±1，精确2N²工作预算与输出边界，独立2N结果。最近舍入、平局远离零与饱和，独立Decimal65三角参考误差≤2个Q30单位。实际独立3及公开1各Source/WBC/native，严格零诊断。不声称重叠相加、分配/增益、SILK、包到PCM解码、实时或设备。v0.7.0不可变。

## Q31 带限流式重采样（开发版本）

`NewQ31BandlimitedStream` 与批处理共用准确48抽头 Q30 系数，支持48→16k、48→24k、44.1→48k、48→44.1k或相同合法采样率；固定48帧历史与暂存，未来24帧延迟，首末钳位与批处理逐字节一致。Feed输出独立完整帧，预算不足不消费；Finish准确尾部；Feed/Finish/Cancel/Reset均先检查代次。四配置27帧所有切分、独立Python字节参考、双声道67帧历史、短/空/恒等、过时代次和预算检查。实际独立3+原PcmConvert7+新公开1各Source/WBC/native，严格零。无无界积累、实时/设备或泛化质量声明；v0.7.0不可变。

## CELT 混合基逆变换（开发版本）

`InverseOpusMdctFftQ30` 与直接参考使用相同显式2/N未加窗数学结果，采用2N=15×2^k正FFT、15点DFT与radix2、DCT-IV相位旋转/符号对称。N120/240/480/960，输入Q30限制±1，调用方输出/标量工作区/工作量预检（最大71168字节标量载荷，非实际RSS；35520项/蝶形）。独立直接非FFT参考全部7200个稠密/稀疏结果误差≤2个Q30单位；实际新2+旧数学3+公开1各Source/WBC/native，严格零。单个N480合成系数块原生微测暖机、交错3轮，直接中位17345µs，FFT393µs（该机器/该小用例44.1倍），不声称通用吞吐、实时、内存、其他平台或包到PCM。无外部运行时，v0.7.0不可变。

## SILK 速率与壳脉冲计数（开发版本）

RFC6716 表44–46，调用方已解析信号类型0/1/2与8/12/16k内层10/20ms；5–20块、先解所有计数，脉冲0–16与附加LSB0–10，保留MB10ms填充8个系数。非法元数据不消费熵，读预算失败无部分结果。独立全FF十次逃逸及混合向量精确字节/状态。仅计数元数据，非PCM。 实际官方Wang1.0.11 Mac ARM64严格零，独立3+公开1各Source/WBC/native。v0.7.0不可变。

## SILK 壳位置（开发版本）

RFC6716 表47–50，608字节逆累计概率表、最多5项栈先序分割，零脉冲分支不消费熵；先完成所有壳位置，保留MB填充系数，逐块计数及输出预算预检。独立递归PDF期望向量及范围状态精确。仅位置原始整数，非低位、符号、PCM。 实际官方Wang1.0.11 Mac ARM64严格零，独立2+公开1各Source/WBC/native。v0.7.0不可变。

## SILK 原始有符号激励系数（开发版本）

RFC6716 表51–52，按每系数从高至低读取全部附加LSB（含MB填充），再仅读取非零符号；信号/偏移类型和原块脉冲数上限6选PDF。计数/位置/幅度商和及输出容量预检，最大原始幅度17407，有符号32位LE独立完整填充结果。独立Python全零/混合/十LSB符号向量和熵状态精确。不声称量化偏移/LCG激励合成、LTP/LPC、PCM解码、实时或设备，无外部运行时。 实际官方Wang1.0.11 Mac ARM64严格零，独立2+公开1各Source/WBC/native。v0.7.0不可变。

## v0.8.0 源码验证

增加有界CELT脉冲索引及归一化、重叠窗和直接/混合基逆MDCT数学参考；Q31带限流式与批处理字节一致；SILK速率/计数、壳位置及原始低位/符号系数。独立验证的数学和范围解码原语，不是完整Opus包到PCM编解码器。已有格式与录音音频范围不变。官方Wang1.0.11 Mac ARM64 CWANG=0严格374函数/16模块零诊断，38个测试文件，Source/WBC/native各99项（297次执行），无跳过/失败/不支持。原始汇总凭据SHA256 `41aade017f5b4f1bf66d8109c5a1cffc5052ffc5ac2f72957cef22cf367d7901`。无外部运行时、物理设备、实时或其他目标平台声明；发布前另行独立安装源码消费者验证。

## SILK 有符号 Q23 激励数值重建（开发版本）

RFC6716 表53量化偏移、精确32位LCG回绕/符号反转及种子混合，输入已分别解析的原始有符号整数系数。完整填充壳元数据/幅度商和/字节长度预检，仅实际未填充样本推进LCG；输出严格有符号23位范围，超范围拒绝、不裁剪，独立32位LE Q23输出及最终uint32种子。独立Python位掩码向量覆盖6种信号/偏移及4种种子，MB填充经过验证后忽略，23位边界及拒绝。实际官方Wang1.0.11 Mac ARM64 CWANG=0独立严格93/3零2×3，公开严格380/16零1×3。不声称LPC/LTP合成、完整包到PCM、设备/实时或外部运行时；v0.8.0不可变。

## SILK 有声基频时滞参数（开发版本）
RFC6716表29–36主时滞高低位/相对差值及零差值绝对回退，全部4种帧长/带宽轮廓表。调用者明确传入已解析有声帧类型/通道内0..2区间及前帧未裁剪主时滞；无效上下文不消费熵。仅最终子帧时滞限制在2..18ms，主时滞保留未裁剪状态。独立范围编码状态精确，主309→288及9→16。实际官方Wang1.0.11 Mac ARM64严格80/3独立2×3、388/17公开1×3零诊断。不声称LTP/LPC合成、PCM、完整包解析、实时或外部运行时；v0.8.0不可变。

## SILK 有声LTP滤波及尺度/种子参数（开发版本）
RFC6716表37–41每有声帧共用周期性码簿、每子帧准确索引及5个有符号Q7抽头（int8补码），2/4子帧。表42–43按明确通道/类型区间、LBRR前帧编码标志条件读取Q14尺度（默认15565、12288/8192）及总是读取2位种子。无效上下文不消费熵，失败不返回部分结果。独立精确范围状态覆盖三种码簿、尺度、普通后续帧与缺失LBRR前帧及种子。实际官方Wang1.0.11 Mac ARM64严格30/2独立3×3、396/18公开1×3零诊断。仅参数，不声称预测应用、LPC合成、完整包解析/PCM、设备/实时或外部运行时；v0.8.0不可变。

## SILK 子帧增益参数（开发版本）
RFC6716 §4.2.7.4 表11–13及精确定点Q16增益数值。调用者提供信号、10/20ms帧长、通道内帧索引0..2及此前编码/对数增益上下文。首子帧独立编码高低位并限制前值差，随后差值限制；独立对数索引和正值32位LE Q16增益。无效上下文不消费熵，终止失败不返回部分结果。独立Python移位参考覆盖全部64个增益和6种精确范围状态。实际官方Wang1.0.11 Mac ARM64 CWANG=0独立严格78/3零3×3，公开严格403/19零1×3。仅增益参数，不声称预测应用、合成、完整包到PCM、设备/实时或外部运行时；v0.8.0不可变。

## SILK 线谱频率熵编码索引（开发版本）
RFC6716表14–19窄/中/宽带及信号类别首级概率、精确逐位置第二级选择/概率与扩展。调用者提供信号类别及内部采样率8/12/16kHz，两级在一次调用中消费，不接受外部伪造首级选择。独立首级0..31、10/16阶及有符号8位残差索引−10..10，含两侧扩展。无效元数据不消费熵，终止失败不返回部分向量。独立8个精确向量/范围状态覆盖所有4种首级类别。实际官方Wang1.0.11 Mac ARM64 CWANG=0独立严格29/2零2×3，公开严格409/20零1×3。仅熵索引，不含残差反量化、粗重建、LPC/PCM、完整包解码、设备/实时或外部运行时；v0.8.0不可变。

## SILK 逆向LSF残差反量化（开发版本）
RFC6716表20–22精确反向标量残差预测、量化调整及有符号向下移位。输入已解码首级0..31及10/16阶有符号8位第二级残差索引−10..10；分配前完整预检载体与范围。窄中/宽带量化步长11796/9830、有界反向递推幅值≤8192，独立有符号32位LE Q10残差。独立原始Python覆盖全部64预测选择行、3328字节合计精确SHA256、正负极值、错误载体，以及公开索引到残差且不再消费熵的用例。实际Wang1.0.11 Mac ARM64 CWANG=0独立严格84/4零2×3，公开416/21零1×3。仅残差反量化，不含粗LSF加权/稳定化、LPC/预测/PCM、完整包解码、设备/实时或外部运行时；v0.8.0不可变。

## SILK 稳定化归一线谱频率和 LPC 系数参数（开发版本）
RFC6716 §§4.2.7.5.3–4、.6–8 表23–25/27–28及RFC8251 §§6/7减法和前向间距饱和防回绕。10/16阶粗Q8码簿、整数IHMW Q9权重、已解码有符号Q10残差载体，Q15最小间距（最多20次局部校正再排序及前/后向回退），余弦重排/插值及完整多项式，Q17范围限制和逆预测增益限制，输出独立有符号16位LE Q12系数。载体、间距和整数限值预检，与规范定点稳定条件一致，不承诺数学普适稳定；最多10次范围扩展及16次增益扩展，必要时最终归零，不应用滤波。独立原始Python半多项式/位移参考涵盖64粗行×3合成向量，10560字节SHA256 `eb995922614556bb1121815148d840bad9b32655b569738726b6feb3833b3393`，8个极端例涵盖20次回退、10次范围及14次增益扩展。实际官方Wang1.0.11 Mac ARM64 CWANG=0独立严格103/5零3×3、公开438/22零1×3，公开索引到系数精确且不另消费熵，稳定化幂等。无LSF插值、动态子帧预测、PCM合成、完整Opus包解码、设备/实时或外部运行时；v0.8.0不可变。

## v0.9.0 源码资格

新增有界SILK Q23激励数值（表53/LCG）、有声主/子帧时滞、周期性/LTP抽头及尺度/种子、子帧对数/Q16增益、两级LSF熵索引与残差反量化、归一LSF Q15重建/稳定化及Q12 LPC系数转换（有界范围/逆增益限制和RFC8251饱和安全）。仅参数、熵及数学系数原语，不是完整Opus包到PCM编解码、预测样本应用、LSF插值、设备或实时。保留v0.8.0全部已验证格式/录音音频及CELT范围。官方Wang1.0.11 Mac ARM64 CWANG=0、仅Git PATH且禁传输、严格438函数/22模块零诊断，52测试文件各Source/WBC/native 123项（369次实际执行），无失败/跳过/不支持；72源/测试读集及锁/版本实际前后一致。原始汇总凭据SHA256 `372ef280b1128d37fe51e179bdb8f8ef153634c8f0614c28220de72552f1d8cf`。各阶段独立合成数值参考，发布另需独立安装不可变tag源码消费者验证。无外部程序运行时、其他目标、设备/实时或完整Opus声明；v0.8.0不可变。

## SILK 归一LSF显式插值（开发版本）
RFC6716 §4.2.7.5.5/表26，20ms帧读取一次Q2 0..4权重（重置/未编码侧通道仍读取但有效4），10ms帧不读取（编码−1/有效4）。调用者明确提供准确稳定化当前和同通道前帧向量/可用性；需要前帧时预检同阶实际Q15间距，无效载体不消费熵。有符号向下取整凸组合保持最小整数间距，再次检查后返回独立首半帧/当前两载体，可直接复用已有Q12 LPC转换，不重复系数实现或隐式预测。独立Python全部5权重/10及16阶正负差、精确范围/值/状态及重置10ms、错误和预算。实际官方Wang1.0.11 Mac ARM64 CWANG=0独立严格106/5零3×3、公开442/22零1×3含独立首半帧Q12及熵位置不变。不声称PCM合成、立体声/LTP应用/完整包解析、设备/实时或外部运行时；v0.9.0不可变。

## SILK 显式无声 Q24→Q31 样本递推参考（开发版本）

`NewSilkUnvoicedSynthesizer` 为RFC6716 §§4.2.7.9.1–2无声/非活动帧递推的显式Q24定点参考，并非任意Opus的逐位一致解码器。单所有者8/12/16kHz单声道，10/20ms调用者提供激励、增益、LSF插值载体；预检有符号23位激励、确切对数→Q16增益及稳定化LSF并复用既有Q12 LPC转换。正epoch、顺序帧序号、10/16个有符号64位候选历史样本，每调用最多320样本；Q39合并累加后精确向下取整至Q24，内部幅值≤2^40−1，拒绝不修改历史或序列。仅裁剪独立Q31LE输出，`ClippedSamples`只统计超出[-1,+1]的值（+1映射到有符号Q31最大值）；未裁剪历史跨子帧、跨帧，重置/取消显式清零。独立原始Python复用已验证数值系数/增益参考，合成脉冲/混合/零输入，三种采样率×三帧完整输出SHA256准确，故意裁剪历史的反例三者均不一致。实际官方Wang1.0.11 Mac ARM64 CWANG=0独立严格141/8零诊断、Source/WBC/native各2项；公开严格453/23零诊断，Source/WBC/native各1项。独立原始凭据SHA256 `6df7e6c4039c0297245379338488023b374fe754943d0c458293539a005ce642`、公开 `1f36c98a16eee94ba446435f0a73753b245c412e668b4c2e9cd616aa12891ece`。无隐式包解析、有声LTP/再白化、立体声、重采样、物理设备、实时、外部编解码器运行时或完整包到PCM一致性；v0.9.0不可变。

## SILK 单声道帧头与帧类型元数据（开发版本）

`DecodeSilkMonoHeader` 接收调用者声明的8/12/16kHz单声道SILK内部10/20ms帧几何，复用唯一范围解码器按RFC6716 §4.2.3依次读取等概率VAD、LBRR两位；非法几何在熵效果前拒绝，LBRR为真仅表示元数据而不授权跳帧。`DecodeSilkFrameType` 在调用者确定实际帧位置后读取§4.2.7.3表9–10精确非活动/活动概率，返回类型0..5、信号类型0..2、量化偏移0..1；普通帧活动状态由VAD提供，首个实际LBRR即使普通VAD为假仍为活动。无隐含TOC/包解析、LBRR负载跳过、有声样本重建、立体声、完整Opus/PCM、实时、设备或外部运行时。独立原始Python范围参考遍历256重复字节前缀，选取14见证（普通六类型及两种VAD状态各四种LBRR类型），准确范围/值/前部/原始位/位置及操作预算。实际官方Wang1.0.11 Mac ARM64 CWANG=0独立严格28/2零、Source/WBC/native各2项。公开严格459/24零、Source/WBC/native各1项；独立原始凭据SHA256 `d81860fcc9ba0770a892521af2c878c9cbed3b67b299b4abbc5a7ed4f9ce6879`、公开 `e5a906942d1781243dc0ff5eaa622735786fc0b59bdadfb59aeb881f105c39cc`。v0.9.0不可变。

## 受限单包单声道 SILK Q24 参考（开发版本）

`NewSilkMonoPacketReference(rate)` 是单所有者、明确局部的Opus包参考。仅单个完整单声道code0 SILK-only包配置0/1、4/5、8/9（8/12/16kHz内部采样率及10/20ms），负载1–1275字节，仅非活动/无声且无LBRR；拒绝其他模式、变采样率、立体声、有声、LBRR、丢包/DTX空负载、40/60ms、多帧code1–3、Hybrid及CELT。显式正epoch、正确包序号、操作预算1–16384及充足输出预算。唯一私有范围解码器依次复用既有帧头/类型/增益/LSF/残差/重建/插值/种子/脉冲数/位置/LSB/符号/Q23，再调用唯一无声样本递推。最终实际负载位预算、无原始位读取在历史提交前检查；只有成功后才提交前帧对数增益及固定稳定化LSF，拒绝无输出、无序号或历史变化，不隐式PLC/重置。取消/新epoch显式清空。原生SILK内部采样率Q31LE是确定性Q24参考，不承诺libopus逐位一致、常规Opus输出重采样、有声LTP或完整包到PCM一致性。

独立原始Python组合规范参考覆盖三内部采样率×三连续非活动/无声10/20ms合成压缩向量，包元数据、最终范围/位位置、Q24推导Q31LE完整SHA256及重置。仅维护者使用已固定FFmpeg/libopus产生原始800样本全零合成流并成功独立解码；初次CBR真实拒绝（首TOC11 code3/长度15），VBR首两包为真正NB20 code0，`080be63b23ab60`、`0808acb30ec6`，独立Q24输出摘要确切，不声称与libopus逐位/音质一致。独立V2凭据SHA256 `3821f69336b020e3abe07e8ca1dbfee7cf5fb3698b51a8aae963f17a782d1bc4`。首次官方Source在位置API错误传递1280上限失败，改为单字节位置正确320，后续int32上限及测试断言不变；原始错误摘要 `faaa8b006ffdff5af6bd2e1c4c1e5d0fa2218a3d43235ff23bdc3d46673f83cb`。实际官方Wang1.0.11 Mac ARM64 CWANG=0修正独立严格160/11零诊断，各Source/WBC/native2项含确切拒绝/恢复。公开严格469/25零、Source/WBC/native各1项；独立原始凭据SHA256 `b26d7fdbf06853d4d0186da0522a8adc3d8892c6b70ea742e0e00dd736eb3ad9`、公开 `ff8c590a8911c8926d9a7e1f1e98392a82f1839e2cfd3024204e0ee04371ced9`。v0.9.0不可变；无运行时FFmpeg/libopus、物理设备、受保护媒体、实时或其他目标声明。

## v0.10.0 源码资格

相对v0.9.0新增SILK受限能力：显式前/当前LSF插值（20ms读取因子，10ms无）；确定性无声/非活动Q24 LPC样本递推、未裁剪有界历史及独立原生采样率Q31LE；单声道10/20ms帧头VAD/LBRR与类型/偏移元数据；受限完整单声道code0 SILK-only非活动/无声包组合，唯一范围游标、实际位范围检查、前帧增益/LSF/历史事务式提交。仅配置0/1、4/5、8/9内部8/12/16kHz，拒绝有声/LBRR/立体声/Hybrid/CELT、code1–3多帧、40/60ms、变采样率、DTX空负载/丢包及其他未实现模式。并非完整Opus PCM、不保证libopus逐位一致、标准输出重采样/48k转换、音质或实时。独立维护者libopus产生两真实NB20 code0原始合成包，独立Q24数学组合参考输出精确；保留初始CBR code3拒绝及位置上限首次真实失败凭据。全部此前v0.9.0已验证范围保留，无物理设备或外部程序运行时依赖。官方Wang1.0.11 Mac ARM64 CWANG=0、仅Git PATH且禁传输、严格469函数/25模块零诊断，60测试文件各Source/WBC/native 136项（408次实际执行），无失败/跳过/不支持；精确83源/测试闭集和锁/版本前后一致。原始汇总凭据SHA256 `72179dc92dbc67eb65370e62a8e67e8e12ad1934914add908ac4f66d37d2a413`。源码稳定发布另需独立不可变tag安装消费者；v0.9.0不变。

## 显式 SILK 浊音重白化与五抽头残差参考（开发源码）

`ReconstructSilkVoicedResidualQ24` 只处理调用方明确提供的单个 5ms 子帧及 8/12/16kHz、10/20ms 帧上下文、稳定 LSF、Q23 激励、增益与 LTP 参数；分别使用经限幅的旧输出历史和未限幅的当前 LPC 历史，重叠样本须一致。所有中间整数运算有界，残差越界直接拒绝，不隐式限幅；返回独立拥有的 signed64LE Q24 历史与残差，不合成 PCM，不解析浊音数据包。不宣称完整或位精确 Opus 解码。独立 Fraction 六组精确合成数值向量及边界拒绝；官方 Wang1.0.11 Mac ARM64 CWANG=0 standalone strict123/8、2×3，public strict476/26、1×3，均实际通过。独立参考与两份实际记录见英文说明；无物理设备、实时性能或外部运行时依赖。既有 v0.10.0 稳定标签不变。

## 显式 SILK 帧数值采样参考 owner（开发源码）

`NewSilkFrameReference(rate)` 接收明确提供的 Q23 激励、增益、稳定 LSF 插值及浊音的最终限幅 lag、periodicity/filter 索引、LTP scale；支持 8/12/16kHz 及 10/20ms，不解析任何编码数据包。共享 LPC Q24 逐样本表达式用商余数拆分确保有符号64位运算，清楚拒绝超出内部边界；旧非浊音 reference 与既有受限数据包 reference 保持原 API 与数值结果。最多306个限幅 Q24 输出历史及16个未限幅内部历史，最多320个新样本私有候选，每帧全部成功才更新 owner generation/sequence 和历史，失败可原序号重试，取消/新 epoch 清空。Q31LE 限幅只影响发布，不改内部历史。独立 Fraction 三种采样率共12次混合转换、3次恢复以及晚期 sample bound 拒绝；官方 standalone 6×3、public 3×3 实测通过，包含既有非浊音和受限数据包未改断言。见英文精确记录。不是浊音 packet 解码、完整或位精确 Opus、标准输出重采样、音质、设备或实时性能保证。稳定 v0.10.0 不变。

## 显式浊音 opt-in 单声道 SILK 数据包数值参考（开发源码）

新增 `NewSilkMonoVoicedPacketReference(rate)`，仅在原单声道 code0 SILK-only 六种配置、固定 8/12/16kHz 内部采样率、10/20ms、无 LBRR 容许 type2 浊音；原构造器仍拒绝浊音，原有 inactive/unvoiced 数据包数值及元数据不变。复用唯一解析器及帧 owner：LSF 插值后解绝对 pitch、LTP filter、scale，再 seed 与已有 pulse Q23；最终位界检查后才提交完整数值采样状态及上一帧增益/LSF。定量 Q24 数值参考输出内部采样率 Q31LE，非标准 Opus 输出率、非完整或位精确解码，不支持立体声、混合/CELT、多帧、LBRR、空 DTX/丢包、重采样。独立原始15组混合压缩数值向量、开发者 libopus 原始非音乐周期诊断1600样本/11个数据包，前四个连续满足限制含两个真正浊音 NB20，仅作为独立编码接受与数学输出验证，不作位精确对比。两个所有权 strict 初始拒绝原始记录保留，未改断言；官方 standalone4×3 和 public2×3 实际通过，包括旧构造器回归。详见英文精确记录。稳定 v0.10.0 不变，无外部运行时、设备或实时性能保证。

## v0.11.0 源码验证

新增明确限制的浊音重白化/五抽头残差 Q24 数值参考，事务式帧 owner（分离限幅输出及未限幅 LPC 历史，共享精确有符号 floor），和单独明确 opt-in 的单声道 code0 SILK-only 浊音 type2 数据包数值参考。旧构造器仍拒绝浊音、保留既有断言与数值。仅 8/12/16kHz 内部采样率、10/20ms、无 LBRR；不支持完整或位精确 Opus、标准输出重采样、立体声、多帧、混合/CELT、空 DTX、PLC、设备或实时性能保证。开发者原始非音乐周期诊断及独立数学数值 oracle 见前述证据。官方 Wang1.0.11 Mac ARM64 CWANG=0 strict494/28，66 个测试文件各 Source/WBC/native 145 个用例（435 次实际执行）全通过，92 个源码/测试文件、manifest/toolchain/lock 前后不变。实际汇总 SHA `e4816fcc9dececee5f1df37bccb71de8e5cf93b814146dbbfdf40b096b3aa96a`；稳定发布须另实际通过独立 immutable tag 安装 consumer；v0.10.0 标签不变。

## 新增内部采样率 FIR 升采样配置（开发中）

原有显式 `ResampleQ31Bandlimited` 与 `NewQ31BandlimitedStream` 新增 8→48k、12→48k、16→48k 三种固定配置，原四种及同采样率直通保留。共用48抽头 Blackman 窗 sinc、Q30 单位和系数（6/4/3 相位）、有符号64位累加舍入钳位、固定48帧历史/24输入帧前视；批处理与分段流逐字节一致，输出严格6/4/3倍，容量不足不消费，代次/尾部规则不变。15组独立数值冲激、符号极限、短帧/DC/空向量及分段容量/代次控制。旧拒绝用例仅把现已支持的8→48k改为仍不支持的8→44.1k，原拒绝/代次断言及其它向量保留。官方Wang1.0.11 Mac ARM64 CWANG=0，独立新2+原3+原7每模式12（共36），严格88/2零诊断；公开现有门面新1+原3每模式4（共12），严格497/28零诊断。无标准Opus重采样、包级集成、比特精确、物理设备、实时或泛化音质声明。稳定v0.11.0不可变。

## 显式内部采样率 SILK 参考播放桥（开发中）

`NewSilkPlayback48k(rate,maxTotalInputFrames)` 为调用者提供的 `SilkMonoPacketResult` 单声道8/12/16kHz、10/20ms数值帧提供独立有界流。先检查成功标识、代次/顺序、采样率/帧长/字节数、帧类型/信号/偏移、增益/种子/Range/比特/钳位计数，再调用唯一既有Q31 FIR流；不认证数据来源，不调用或推进独立包解码器，容量失败可重试同一结果。固定24输入帧前视（3/2/1.5ms），48kHz累计起始帧与严格有理数计数；完整Finish后10/20ms各贡献480/960输出帧，尾部源序号0，显式取消/新代次，调用者修改不会影响已输出数据或历史。13个原数值诊断包（9个混合采样率/帧长合成输入+4个真实开发用NB20非音乐诊断输入），独立数值包参考接批处理FIR精确核对每段/尾部哈希。官方Wang1.0.11 Mac ARM64 CWANG=0独立5每模式严格231/16、公开1+原3每模式严格510/29均零诊断（共27次）。无解码器联合事务、标准Opus重采样、完整/比特精确编解码、任意PCM、立体声、设备、音质或实时声明；稳定v0.11.0不可变。

## v0.12.0 源码资格验证

新增显式8/12/16k→48k FIR配置及独立的调用者提供单声道内部采样率 SILK 数值参考播放桥；共用Q30系数选择及批处理/流回归，固定48输入帧历史与24前视，严格有理数累计48k输出起始/计数/尾部，元数据/代次/序号/容量先检查，失败可重试。解码器独立，不验证数据来源、不承诺联合事务。稳定v0.11.0与原非浊音入口拒绝边界保留；仅数值Q24/Q31参考，不宣称标准Opus重采样、完整或比特精确Opus、任意PCM、立体声/hybrid/CELT包解码、LBRR/PLC、设备、音质、实时或外部运行时。官方Wang1.0.11 Mac ARM64 CWANG=0、Git-only PATH禁传输，严格510/29零诊断，70文件154用例Source/WBC/native各154（462次），无失败/跳过/不支持。97源码/测试及manifest/toolchain/lock前后不变，凭证 `abb939b73cbdc8249aac5f1ee16778df9d154b5477a6dfc6c6126fa64f642ed0`；独立不可变tag安装验证另行。

## 已知最终帧数的顺序 PCM16 RIFF/RF64 写入器（开发中）

`NewWavPcm16Writer(rate,channels,frames,rf64,epoch)` 单/双声道8–192kHz，仅预先确定最终帧数；显式RIFF或RF64，不自动切换。与既有整缓冲WAV编码共用经典格式/头部权威，旧PCM8/16/24/32及IEEE float32字节、64MiB容量和量化保持。RF64 依据 [EBU Tech3306 v1.1](https://tech.ebu.ch/docs/tech/tech3306v1_1.pdf) 第一块ds64、RIFF/data哨兵、检查64位逻辑尺寸/数据/样本帧数、零尺寸表；逻辑PCM载荷上限1TiB，不分配声明大小。经典RIFF超过准确尺寸字段拒绝。不提供RF64读取或未知长度/seek/回填。头部44/80字节，完整确认后，`PrepareQ31` 共用既有Q31→PCM16LE向零转换，完整非空块≤1MiB、输出≤512KiB。一次一个独立租约，调用者自行持有并在其sink完整接受后用epoch/token/字节数准确Ack才累计；无隐式重发、sink验证或物理回滚，Finish仅最终帧精确确认后完成，Cancel终止。Python struct/wave完整微小单/双声道RIFF/RF64分段字节，经典RIFF极限/4GiB RF64/1TiB只验证头部，不分配大数据或虚假ACK。官方Wang1.0.11 Mac ARM64 CWANG=0，独立3每模式严格112/4，公开新1+原8每模式严格535/31，均零诊断，共36次。无设备、真实文件写入、巨大实际传输、实时或音质声明；稳定v0.12.0不可变。

## v0.13.0 源码资格验证

已知最终帧数的显式 RIFF/RF64 顺序PCM16单/双声道写入器，共用经典格式/头部权威，原整缓冲PCM8/16/24/32及float32字节/容量不变；RF64 ds64/哨兵/逻辑载荷≤1TiB，极大尺寸仅头部验证。唯一既有Q31→PCM16转换，输入≤1MiB输出≤512KiB，单个独立头部或数据租约及调用者准确epoch/token/完整计数Ack后累计；最终帧全部确认才Finish，Cancel终止。不提供直接sink、证明或回滚、未知长度/seek/回填、RF64解码、巨大实际分配/传输、设备或实时声明。v0.12.0 FIR/数值参考播放及原编解码范围保留。官方Wang1.0.11 Mac ARM64 CWANG=0、Git-only PATH禁传输，严格535/31零诊断，72文件158用例Source/WBC/native各158（474次实际）无失败/跳过/不支持；101源码/测试、manifest/toolchain/lock前后不变。凭证 `22fcc967fe18cf0645d528698a8ddfc100cafe776279532c692825f86ea1f3b0`，独立不可变tag安装另行验证。

## 严格匹配已知最终帧数 PCM16 RIFF/RF64 顺序读取器（v0.13 后开发）

`InspectKnownPcm16Header(raw)` 仅接受现有写入器的规范44字节RIFF / 80字节RF64头部，PCM16 单/双声道 8–192kHz，RF64 ds64首块、size28、table0、双32位sentinel，检查高位和64位计数，逻辑PCM容量≤1TiB。共用现有唯一规范头部生成权威并逐字节验证；拒绝额外块、未知最终长度、非规范/通用RF64。`NewWavPcm16Reader(header,epoch)` 仅保存验证标量，调用方按准确epoch/绝对offset提供完整交错PCM16帧（≤512KiB），`ReadPcm16`预检剩余帧和输出cap后调用现有唯一PCM16→Q31转换，返回≤1MiB脱离数据后提交计数；错误不推进，可重试。Finish要求声明的完整帧/字节数，Cancel终止。无隐式碎片缓存、重同步、来源认证、文件/设备/seek/真实大数据传输或通用RF64声明。虚拟RIFF/4GiB/1TiB仅头部不伪造数据进度。旧v0.13写入器版本不变。

独立Python struct/wave参考与小型完整往返、虚拟边界、拒绝/分段/脱离实际验证：官方Wang1.0.11 Mac ARM64 CWANG=0，独立严格114/4零诊断+4用例各Source/WBC/native；根包严格556/32零+新增4与不变的旧12各三种模式（48次实际）。回执 `scripts/WavPcm16ReaderReceipt.json`。旧解码器和PCM算术未变。

## v0.14.0 全量实际验证（源码发行候选）

严格规范PCM16 RIFF44/RF6480头部与有限顺序完整帧读取器，共用原头部与PCM16转换权威，原写入器/批量PCM不变。1TiB仅虚拟头部，无伪造传输、通用RF64、来源认证、文件/设备/实时声明。官方Wang1.0.11 Mac ARM64 CWANG=0，73测试文件162用例每种Source/WBC/native各通过（486实际），零诊断、失败/跳过/不支持。103源/测试、manifest/toolchain/lock前后不变。全量回执 `88675da1f88035f921c0d3c97025fcc9f755b54629f225e59fc2037ed8acceba`，独立不可变tag安装另外验证，旧v0.13不变。

## 开发：已知总帧数的顺序 PCM16 FLAC 写入器

`NewFlac16SequentialWriter` 使用已有采样率的单/双声道对齐 Q31 PCM16，已知总帧数1..2^36−1，固定4096帧块、尾块可短；STREAMINFO帧字节界及MD5零表示未知，保留CRC8/16。头42字节、帧≤16400字节独立租约，调用方确认 epoch/token/完整字节数才推进，精确结束或取消。仅虚拟最大头，不伪造ACK，不含文件、设备、真实大数据、任意FLAC编码、未知长度、重放/回滚。旧批量PCM16/24共享唯一帧头/帧编码逻辑，每块新增≤24592字节临时分配和复制（头42），不保留帧列表，旧精确字节/MD5不变。官方Wang1.0.11 Mac ARM64 CWANG=0 strict107/4及575/32零诊断，独立4×3及修正公开入口4+旧20各三模式共72次；保留两次所有权拒绝及错误WAV测试清单（该次FLAC计0）。[凭证](scripts/FlacSequentialReceipt.json)。旧v0.14.0不变。

## v0.15.0 全量实际验证（源码发行候选）

已知总帧数对齐PCM16顺序FLAC写入，4096固定块/短尾块，共用唯一帧头/帧逻辑、调用方租约完整ACK，MD5及帧字节界未知，CRC8/16保留，虚拟最大头。旧PCM16/24批量帧与MD5字节保留，每帧仅额外有限临时分配和复制。无通用FLAC、文件/设备/接收方或真实大数据声明。官方Wang1.0.11 Mac ARM64 CWANG=0 strict575/32零诊断，74测试文件166用例各Source/WBC/native通过（498实际），104源/测试和清单/工具链/锁前后一致。回执 `24bbd151a4aa60a8bdb1928b6a2ae69523ca10e1ebb92308458774712fbcc14b`；独立不可变tag安装另验，旧v0.14不变。

## 开发：已知总帧数顺序PCM16 FLAC读取器

`InspectKnownFlac16Header` / `NewFlac16SequentialReader` 仅接收与前一写入器对应的规范42字节STREAMINFO，现有采样率单/双声道PCM16、4096固定块/短尾块、已知非零总数≤2^36−1、帧字节界零、MD5全零未知。非零MD5在输出前拒绝（原整流解码仍验证MD5）。调用方提交完整单帧≤65536字节，精确epoch/绝对偏移，共享原解码帧/CRC/预测/声道还原，独立Q31≤32768字节；仅全有效才推进，精确结束/取消。旧整流批量每帧额外≤524280字节工作区+128字节系数并复制，无帧列表；旧PCM16/24、MD5、预测等原测试保留。官方Wang1.0.11 Mac ARM64 CWANG=0 strict123/4及593/32零诊断，独立4×3、公开新4+旧24各三模式84次。先前独立向量字面量81→84字符修正，初次未执行编译/测试。虚拟头部仅；无任意分块、重同步、整流来源认证、文件/设备/seek/大数据或通用FLAC声明。[凭证](scripts/FlacSequentialReaderReceipt.json)。旧v0.15不变。

## v0.16.0 全量实际验证（源码发行候选）

规范42字节已知总数PCM16顺序FLAC读取，MD5全零未知、完整调用方帧、CRC及偏移/epoch精确校验、独立Q31，共用唯一解码权威与旧批量有限帧工作区复制。旧非零MD5仍整流验证；仅虚拟最大头，无任意分块、来源证明、文件/设备/seek/通用FLAC。官方Wang1.0.11 Mac ARM64 CWANG=0 strict593/32零诊断，75文件170用例各Source/WBC/native通过（510实际），105源/测试及清单/工具链/锁不变。初始CPU负载阈值停在44成功步骤，核验88原始日志后仅执行余下182，无重复模式或产品失败。回执 `f44a44688da4356a8a79f051fed184587a765b45ff072698ff3247ff0527522d`；独立tag安装另验，旧v0.15不变。

## 开发：显式PCM16固定预测/Rice4 FLAC编码

`EncodeFlac16Rice` 仅对齐Q31 PCM16批量，现有采样率单/双声道、≤262144帧，4096固定块/短尾，输出≤4MiB，抽象工作预算300000+192*帧*声道且≤101000000，不代表速度。每声道常量/裸值基线与固定预测0–4、Rice method0 partition0 k0..14精确比较、仅严格更小、确定性同价、残差/折叠/一元边界检查，最终补零及CRC。单帧≤16400且不超过旧选定基线，共享预测和帧头CRC8/CRC16/STREAMINFO/MD5；旧批量/顺序默认字节不变（小型帧头分配复制），无顺序压缩、LPC/声道去相关编码、通用FLAC或压缩率保证。独立原始合成整数向量帧20/81/73/528+15/13字节，官方Wang1.0.11 Mac ARM64 CWANG=0 strict131/4及602/32零，独立6×3、公开新6+旧28各三模式102次，首轮E_VAR_OWNER保留且仅所有权修正。无音频内容、质量、速度、设备或真实大型测试声明。[凭证](scripts/FlacRiceEncodeReceipt.json)。旧v0.16不变。

## v0.17.0 全量实际验证（源码发行候选）

显式对齐PCM16批量固定预测0–4/Rice4 partition0精确成本、确定性选择、不超过旧每声道基线，共享预测/帧头/CRC/MD5。旧默认批量和顺序线字节不变，无顺序压缩、LPC编码、通用编码器、压缩率/质量/速度/设备声明。微小合成整数向量及原解码校验。官方Wang1.0.11 Mac ARM64 CWANG=0 strict602/32零诊断，76文件176各Source/WBC/native通过（528实际），106源/测试及清单/工具链/锁不变。回执 `4c5b8278569f18d03878b3ca5928ddd5cc858bbcf21b8acf778d7e8d68a7f142`；独立tag安装另验，旧v0.16不变。


v0.17 后开发：显式 `NewFlac16RiceSequentialWriter(rate,channels,declaredFrames,epoch,maxWorkPerFrame,maxTotalWork)` 复用现有已知总数 PCM16 租约所有者和唯一 Rice 规划、帧/CRC 权威；默认顺序与批量旧字节不变。固定4096/末块短，精确对齐 Q31、独立头/帧、完整 epoch/token/字节 ACK 才提交抽象工作量。每块300000+192×帧数×声道，帧上限1872864、累计上限31421443866240；默认与头工作量为零，取消清除待提交工作量。仅虚拟最大头，不 ACK、不传大数据。独立微型非音乐既有帧向量、多帧/双声道/回退/常数、读回精确和拒绝测试；官方 Wang1.0.11 Mac ARM64 CWANG=0 standalone5×3/affected39×3 实测通过。无物理 sink、设备、未知长度、通用 FLAC 或性能承诺。收据 `scripts/FlacRiceStreamReceipt.json`，v0.17 不变。


## v0.18.0 精确聚合验收（源代码发布候选）

已知总数 PCM16 FLAC 显式压缩顺序 writer，复用同一所有者、唯一 fixed/Rice4 帧权威；未知 MD5、抽象按块及累计预算、完整 ACK 才提交。默认与旧字节/API 不变，虚拟最大头不 ACK、不传输。官方 Wang1.0.11 Mac ARM64 CWANG=0 strict609/32 零诊断，77 文件181×3=543 实测，原107源/测试及 manifest/toolchain/lock 不变。聚合 `f16c282ee68990b9dfb5640f24fa26eb19be492231b2ddb0a1faa3d587766ddc`，独立精确 tag 安装另验；v0.17 不变，无物理 sink、设备、未知总数、通用 codec 或吞吐承诺。


v0.18 后开发：显式 `NewImaAdpcmWavWriter(rate,channels,blockAlign,declaredFrames,epoch)` 已知总帧数的经典 RIFF60，fact 和 RIFF 长度 uint32 预检；复用唯一 IMA 步长、预测器、量化及块编码，Q31 向零截断、末块复制最后逻辑样本再由 fact 裁剪，旧字节与有损 Q31 样本结果不变。独立头/块租约，仅完整 epoch/token/字节 ACK 后提交；旧批量每块新增有界分配与复制。虚拟 RIFF/fact 边界只生成头，不 ACK 或传输。非音乐整数微型 mono/stereo11 和 fractional3，官方 Wang1.0.11 Mac ARM64 CWANG=0 standalone5×3 与 affected12×3 实测通过。无 RF64、未知总数、物理 sink、文件、设备、画质/音质或通用 codec 声明；v0.18 不变。收据 `scripts/ImaStreamReceipt.json`。


## v0.19.0 精确聚合验收（源代码发布候选）

已知总帧数经典 RIFF IMA ADPCM，显式头/块租约与完整 ACK，复用唯一旧预测器/步长/量化/块编码，末块复制及 fact 裁剪、旧字节与有损 Q31 样本结果不变；旧批量每块增加有界分配复制。虚拟 uint32 fact/RIFF 边界仅头，不 ACK 或大数据传输。官方 Wang1.0.11 Mac ARM64 CWANG=0 strict629/32 零诊断，78 文件186×3=558，108源/测试及 manifest/toolchain/lock 不变。聚合 `97134a874f3b6872b95b08b7bd9685b06aefe67b71ae95d303cc2ebb6e0447fb`，独立精确 tag 安装另验；v0.18 不变。无 RF64、未知总数、文件/设备、通用 codec 或质量承诺。


v0.19 后开发：显式 `InspectKnownImaAdpcmWavHeader` 与 `NewImaAdpcmWavReader`，仅接受匹配既有 writer 的精确 canonical60 RIFF；共享几何/头重建、检查 uint32 fact/data/RIFF。调用者每次提供完整存储块≤65535B，校验每个声道 index/reserved 和全部 nibble（含末块逻辑裁剪），独立 Q31≤524280B，仅声明逻辑帧。精确 epoch/offset/余量/cap 预检，完整成功后提交进度（reader 不 ACK）；结束精确帧数/偏移，取消终止。旧 whole RIFF 解析保持，复用唯一块解码增加有界单块工作区与复制，旧有损 Q31 与 writer 字节不变。虚拟最大头无读入/进度；微型非音乐 mono/stereo/fractional、坏头及边界拒绝，官方 Wang1.0.11 Mac ARM64 CWANG=0 standalone5×3/affected17×3 实测通过。无 RF64、未知长度、通用解码/seek、文件设备、音质/性能声明。收据 `scripts/ImaReaderReceipt.json`，v0.19 不变。


## v0.20.0 精确聚合验收（源代码发布候选）

匹配既有 writer 的 canonical60 IMA ADPCM RIFF 已知总帧数 reader 完整块、精确 epoch/offset/cap、独立逻辑 Q31，含末块填充全部 nibble；完整有效转换后提交，无 reader ACK。唯一共享头/块解码，旧较宽 whole RIFF 解析保持并新增每块有界工作区与复制；旧有损 Q31 与 writer 字节精确。虚拟边界只验头，不做大数据或进度。官方 Wang1.0.11 Mac ARM64 CWANG=0 strict647/32 零诊断、79 文件191×3=573、109源/测试及 manifest/toolchain/lock 不变。聚合 `88b915a2256671f7d50b4f302e5dbd48f5f1182d7cbe8fb2ce619b6935d22243`，独立 tag 安装另验；v0.19 不变。无 RF64、未知长度、通用 reader、文件/设备/seek/质量声明。


v0.20 后开发：原生 `InspectAiff` 与 `DecodeAiffQ31` 支持明确的 AIFF1.3 无压缩 PCM：FORM 长度精确，唯一 COMM18/SSND 任意顺序，offset/blockSize=0，奇数 chunk 零填充；附属 chunk 仅检查长度跳过，不解释 loop/metadata。signed BE8/16/24/32 mono/stereo 精确转换独立 Q31LE，binary80 正规格化整数 sample rate8–192k 高位整除、低32为零，无浮点近似。输入/输出≤64MiB，≤4096 chunks，完整帧与 window 精确检查（含空）。Detect 只识别 FORM+AIFF magic，不等于有效文件，AIFC 仍 unknown，旧探测不变。独立 Python struct 非音乐微型整数向量，官方 Wang1.0.11 Mac ARM64 CWANG=0 standalone6×3/affected9×3 实测通过。无 AIFC、压缩、float、编码、非整数 rate、文件/设备/通用媒体声明。收据 `scripts/AiffReceipt.json`，v0.20 不变。


## v0.21.0 精确聚合验证（源码发布候选）

有界 AIFF 原生 PCM 导入：大端有符号8/16/24/32位单/双声道转独立 Q31LE，规范化 binary80 仅接受8–192k整数采样率；精确 FORM/COMM/SSND、附属块 extent、奇数零 padding、完整帧/window 和 cap。Detect FORM+AIFF 仅 magic 识别不等于有效格式，AIFC unknown，旧探测不变。无 AIFC/压缩/float/编码/非整数采样率/文件/设备/通用元数据声明。官方 Wang1.0.11 Mac ARM64 CWANG=0 strict654/33 零诊断，80 文件198 各 Source/WBC/native（594 实测），111 source/test 与 manifest/toolchain/lock 精确未变。聚合 `1c21ceadbb91f4dc37b303975dd9e9e03d6574d5c059e9aeb3c668c1c516c668`；独立精确 tag 安装另验，v0.20 保持不变。


v0.21 后开发：显式 `InspectWavExtensiblePcm` 与 `DecodeWavExtensiblePcmQ31`，仅 RIFF/WAVE 整数 PCM extensible fmt40/cb22/PCM GUID；fmt 在唯一 data 前、可选 fact 精确，完整长度/奇数零 pad。输入输出≤64MiB、≤4096 chunks，1..8 声道、8–192k、8/16/24/32位容器和正 valid bits≤container；非零已知18位 speaker mask、popcount 精确等于声道数。SpeakerAt 按 bit 升序返回单一 flag，越界0，无 remap/downmix。valid bits 左对齐且所选 window 的低 padding bits 必须为零，输出分配前校验。共享旧 RIFF cursor/window 和原 unsigned8/signed16/24/32 Q31LE 标量；旧 PCM/float API 与接受条件不变。无浮点 extensible、编码、RF64、文件/设备/通用格式声明。原始非音乐 Python struct/UUID 微型向量、5.1/7.1、valid bits/window、约32KiB chunk 边界；官方 Wang1.0.11 Mac ARM64 CWANG=0 strict661/33，affected17×3 实测通过。收据 `scripts/WavExtensibleReceipt.json`，v0.21 保持不变。


## v0.22.0 精确聚合验证（源码发布候选）

显式原生 WAV extensible 整数 PCM 导入：fmt40/cb22 PCM GUID，1..8声道，非零已知 speaker mask 与精确计数、升序 flags/wire order，8/16/24/32位容器 valid bits 左对齐且所选低 padding 零预校验。共享旧 RIFF cursor 和 Q31 window 标量，旧 PCM/float API 与接受条件不变。无浮点 extensible/重混/downmix/编码/RF64/文件/设备/通用声明。官方 Wang1.0.11 Mac ARM64 CWANG=0 strict661/33 零诊断，81 文件208 各 Source/WBC/native（624 实测），112 source/test 与 manifest/toolchain/lock 精确未变。聚合 `d9a2af88c00a86a50c46bbceb0d14c20ac353829e7ec55a78b2a94b29e03c8b7`；独立精确 tag 安装另验，v0.21 保持不变。


v0.22 后开发：显式 `EncodeWavExtensiblePcmQ31`，经典 RIFF/WAVE fmt40/cb22 整数 PCM GUID，68 字节 header、无 fact/附属块、奇数零填充。共有1..8声道、8–192k、8/16/24/32位容器与1..container valid bits，非零已知 speaker mask 严格计数，不重混。显式无损输入规则：调用者完整交错 Q31LE，每个样本必须可被 2^(32−validBits) 整除，在分配输出前验证。共享原 RIFF/fmt/data、GUID/格式及 PCM 标量，旧经典 PCM/float 截断行为和 RIFF/RF64 API/字节保持不变。输入输出≤64MiB、经典 RIFF uint32 检查，允许空数据；无隐式量化/浮点 extensible/RF64 新扩展/stream/file/device/通用声明。独立非音乐 Python struct/UUID 小向量，20-in24/24-in32/5.1/7.1、奇数 pad/空、精确读回及旧截断。官方 Wang1.0.11 Mac ARM64 CWANG=0 strict667/33，affected33×3 实测通过。收据 `scripts/WavExtensibleEncodeReceipt.json`。v0.22 不变。


## v0.23.0 精确聚合验证（源码发布候选）

显式 canonical WAV extensible 整数 PCM 导出，fmt40/cb22 PCM GUID 与68字节 header，speaker metadata 精确，输出分配前 Q31 valid-bit 整除检查，无隐式量化。共享已有 importer 格式/GUID、唯一 RIFF/fmt/data 与 PCM 标量；旧 PCM/float 截断、RIFF/RF64 与 reader wire 不变。无 downmix/浮点 extensible/RF64 新扩展/stream/file/device/通用声明。官方 Wang1.0.11 Mac ARM64 CWANG=0 strict667/33 零诊断，82 文件216 各 Source/WBC/native（648 实测），113 source/test 与 manifest/toolchain/lock 精确未变。聚合 `92c4847d3087e82fed7a2affc01c91a6b078f2b138151452d66fc6b2ba697d58`；独立精确 tag 安装另验，v0.22 保持不变。


v0.23 后开发：显式 `InspectCafPcm` / `DecodeCafPcmQ31`，仅已完成 CAF v1/flags0，首块 desc32；LPCM flags0 有符号大端/2 有符号小端，单/双声道 packed 整数8/16/24/32、每包一帧且 bytes/frame 精确；binary64 正规格化仅8–192k整数 rate，无舍入。检查 signed64 chunk 长度（高32零）、严格不隐式 pad，唯一 data 和 UInt32 editCount 元数据、完整帧与 window 含空，≤4096 chunks/输入输出≤64MiB。附属块仅检查长度跳过，无布局/元数据语义；pakt、未知长度拒绝。共享 AIFF/WAV 整数 Q31 标量原行为不变，旧浮点/API 不变，Detect 保持不变、显式调用。无 unpacked24/float/压缩/编码/未知长度/文件/设备/通用 CAF。独立原始非音乐 Python struct 微型向量和约49KiB chunk 边界；官方 Wang1.0.11 Mac ARM64 CWANG=0 strict675/35，affected41×3 实测通过。收据 `scripts/CafReceipt.json`，v0.23 不变。


## v0.24.0 精确聚合验证（源码发布候选）

有界已完成 CAF v1 packed 有符号大小端 PCM 导入，mono/stereo8/16/24/32 flags0/2，binary64 整数8–192k，首 desc32、唯一已知长度 data 与检查64位 chunk 长度/无隐式 pad，pakt 拒绝。共享旧 AIFF/WAV 整数 Q31 标量，旧 float/接受条件与 Detect 不变。无完整 CAF/压缩/float/unpacked/未知长度/编码/文件/设备声明。官方 Wang1.0.11 Mac ARM64 CWANG=0 strict675/35 零诊断，83 文件226 各 Source/WBC/native（678 实测），116 source/test 与 manifest/toolchain/lock 精确未变。聚合 `247cc651996d4d28a91fe0ba636d0307bfde56077c1408b6514fcb0497ebad2c`；独立精确 tag 安装另验，v0.23 保持不变。


v0.24 后开发：显式 `DecodeMsAdpcmWavQ31` 仅标准 Microsoft ADPCM WAVE tag2（不同于 IMA0x11），4-bit residual、fmt50/cb32、标准七组 Q8 系数，单/双声道8–192k，完整块与精确 fact，末块逻辑范围允许缩短但仍检查所有存储 nibble。共享既有 IMA RIFF 安全范围规则，旧 IMA 行为不变，avgBytes 只作元数据。初始 delta16..32767/predictor0..6，带符号除法朝零、PCM16 饱和后 Q31×65536，delta 超有符号32位拒绝，无静默绕回；高 nibble 优先。输入/输出≤64MiB、≤4096 chunks、先检查块头和逻辑范围、每块独立有界工作区与复制，无部分输出。旧 PCM/IMA/Detect 不变，无不完整物理块/自定义系数/Xbox 特有变体/编码/通用 codec/文件/设备/音质承诺。独立原始非音乐 struct 和整数 oracle，开发验证 FFmpeg mono112/stereo64 PCM 字节完全一致，短 fact 外部64存储64 vs Wang 逻辑52，明确记录长度差异；无外部运行依赖。官方 Wang1.0.11 Mac ARM64 CWANG=0 strict681/35 零诊断、新6+旧20×3实测78。`scripts/MsAdpcmReceipt.json` 与向量，v0.24 保持不变。


## v0.25.0 精确聚合验证（源码发布候选）

显式有界标准七系数 Microsoft ADPCM WAVE tag2 解码，共享旧 IMA RIFF 范围、单/双声道完整块与精确 fact 末块逻辑帧、checked predictor/delta，带符号 Q31。独立原始非音乐向量，外部 PCM16 mono112/stereo64 存储字节精确，短 fact 存储64 vs Wang 逻辑52；无通用相等/自定义系数/编码/文件/设备/Detect变更。官方 Wang1.0.11 Mac ARM64 CWANG=0 strict681/35 零诊断，84 文件232 各 Source/WBC/native（696实测），117 source/test 与 manifest/toolchain/lock 精确未变。聚合 `d85dd0619d2f37d2dbf19f5d2bedc097b305258fc18936965afa2f5402026dcc`；独立精确 tag 安装另验，v0.24 不变。


v0.25 后开发：显式 `DecodeFlacMultichannelQ31(data,bits,maxInputBytes,maxDecodedBytes)` 仅3–8编码声道 PCM16/24，沿用有界完整原生 FLAC、8–192k、旧固定/可变 block 与 STREAMINFO 规则、已知正帧数。frame assignment 必须为 channels−1；3–8声道不做 stereo decorrelation。复用旧唯一 frame/header/CRC8/16/subframe（constant/verbatim/fixed0–4、LPC1–32 非负 shift、Rice4/5 partition/escape、wasted bits），已知 MD5 全量验证、全零明确未知。保留原始交错编码声道顺序，不解读 Vorbis comment speaker/channel mask、不 remix/downmix、不承诺当前 mixer 或设备。输出≤64MiB 与调用方 cap，单帧私有工作区≤2,097,120 字节额外一次有界复制，无部分暴露；旧 mono/stereo whole/window/sequential 与拒绝不变，不增加 encoder/stream/window/通用 FLAC。独立原始非音乐 mixed 压缩向量，开发 FFmpeg 四组 PCM126/864/336/504 字节逐一精确。无外部运行依赖；官方 Wang1.0.11 Mac ARM64 CWANG=0 strict683/35 零诊断，新8+旧42 各 Source/WBC/native 共150实测。收据与独立向量 `scripts/FlacMultichannelReceipt.json`，v0.25 不变。


## v0.26.0 精确聚合验证（源码发布候选）

显式有界原生 FLAC 3–8 编码声道 PCM16/24 解码至独立交错 Q31，共享原帧/子帧/预测/Rice/CRC/MD5，四组独立微型原始非音乐外部 PCM 精确一致，已知总帧数且零 MD5 表示未知。既有单/双声道/窗口/顺序 API 不变，无音箱映射/混音/新增编码/设备/通用 FLAC 声称。官方 Wang1.0.11 Mac ARM64 CWANG=0 strict683/35 零诊断，85 文件240各 Source/WBC/native（720实测），118 source/test 与候选 manifest/toolchain/lock 精确未变。聚合 `facc2e4b604c519580175c617eb0546e0b3bb813b4c529d868d87d2ce83f9659`；独立精确 tag 安装另验，v0.25 不变。


v0.26 后开发：显式 `EncodeFlac24Rice(samples,rate,channels,maxOutputBytes,maxWork)`，精确交错有符号 Q31 PCM24（低8位必须零）、单/双声道、既有 FLAC 常用采样率含96/192k、固定4096与短末块、1..262144帧、输出≤4MiB。复用原 PCM16 唯一 Rice 规划/预测/帧写入/CRC8/16/STREAMINFO MD5，constant/verbatim 或 fixed0–4/partition0 Rice4 k0..14、Rice5 k15..30，严格更小代价、相较原 PCM24 不扩张。分配前检查抽象工作上界 `300000+384*frames*channels`（最大201626592），不代表耗时。共享优化的下界/饱和代价保持确定性平局规则与旧 PCM16 工作及字节契约。原 PCM24 默认和 PCM16 批量/顺序 API 保持。无 LPC 编码、任意 FLAC、PCM24 流式、物理设备、吞吐或音质承诺。独立原始非音乐位流/CRC/MD5 与仅开发验证 FFmpeg 精确 PCM24，96/192k Rice4/5、立体声混合、fallback、constant、短末块。保留初次非恒定4099 Source超时、修正运行旧16 Source超时；不可变0.26旧16基线45s亦超时且可能有并发，不归因回归。优化后原非恒定4099与旧16 Source6同一45s上限均通过；最终七例改为恒定4096+短3斜坡。最终优化 Linux x64 官方 Wang1.0.11 CWANG=0 strict686/35零诊断，受影响13文件各57 Source/WBC/native（171实测）；旧v0.26完整Mac聚合720独立。尚无v0.27全量聚合；旧稳定tag不变。收据与向量 `scripts/FlacRice24Receipt.json`、`scripts/FlacRice24Vectors.json`。


## v0.27.0 精确受影响验证（源码发布候选）

显式低位对齐 Q31 PCM24 原生 FLAC Rice4/5 批量编码、单/双声道、96/192k 原始非音乐精确向量、固定0–4 严格确定性选择及 constant/verbatim fallback 与抽象工作上界。共享优化 PCM16/24 规划保持旧字节/平局/工作契约；无吞吐/设备/LPC/PCM24流式/通用 codec 声明。官方 Wang1.0.11 Linux x64 CWANG=0 strict686/35零诊断，受影响13文件各57 Source/WBC/native（171实测），旧50与新7。收据 `92289ebaf3468156cb639b82f62ce7024f0d078f54e6ddafc152f49ed237939b`。旧v0.26完整Mac ARM64聚合240×3（720实测）独立，旧118 source/test中116精确不变加一新测试，非受影响73文件190例只作未变清单、未重跑或计入新聚合。依赖lock/toolchain相同，v0.27清单86文件247例非全通过计数。不可变tag独立Linux marker另验，v0.26 refs保留；早期超时及优化聚焦证据保留。

## 可复用 PCM 位宽桥接（开发候选）

`NewPcmWidthConverter(channels, rate, maxFrames)` 创建串行使用的同采样率、同声道 Q31LE ↔ PCM16LE 转换实例。支持单/双声道、8–192 kHz 元数据、1..8192 帧容量。无效配置拒绝；`ConvertQ31ToPcm16LEInto` 和 `ConvertPcm16LEToQ31Into` 对源/目标完整帧字节窗口先检查偏移、对齐、数量与空间后转换，允许同一缓冲区重叠；无效请求不写入目标。只修改目标指定区域，不隐式改变采样率、声道、增益或抖动。调用者必须独占缓冲区。

创建有效实例时预分配唯一私有 scratch（最多 65,536 字节）；先复制源到 scratch，缩窄正向或扩宽反向就地处理，再通过已有 Binary.copy 写目标。每次不新建独立输出 bytes，但不声称零分配、实时吞吐、真实音频设备或硬件时钟。旧批量 API 保持原语义，复用相同的有符号向零除法及精确乘法。Q31 转 PCM16 可能损失精度，Hi-Res 不自动降级。实际定向验收：官方 Wang 1.1.0 Mac ARM64、CWANG=0、空 PATH、单 worker，公开 Audio.wang 入口严格所有权检查 697 函数/35 模块/0 诊断，新增 4 个小样本 Source/WBC/native 各 4/4，共 12 次，无失败/跳过/不支持；四个 stderr 为空。精确 37 文件本地闭包（428,191 字节），ByteCodec 使用锁定提交的临时路径。旧测试未执行、临时目录已清理；不代表独立 Git 安装消费者、其他平台或真实设备。既有 v0.27 标签、工具链及锁不改变。

## 有界 Q31 播放帧队列（开发候选）

`NewQ31PlayoutQueue` 独立纯数据暂存，单/双声道 Q31LE、8–192 kHz 元数据，1..65,536 帧加调用方字节预算，最大 524,288 字节，先检查再分配。Offer 只接受当前 generation、连续绝对逻辑帧号和完整对齐窗口，每次 1..8192 帧；满队列或非法输入不消耗进度。ReadInto 只写实际已缓存帧，正数为实际帧数，0 暂时空，不自动补静音或推进时钟，-1 拒绝，-2 EOS 排空。FinishInput 必须匹配已接受帧总数，排空仅代表本地队列不是设备确认。Cancel 清空私有缓存并结束旧数据路径，Reset 清空并增加 generation，保留调用者已复制数据的所有权。不承诺设备、权限、时钟漂移校正、自动重采样、真实并发/实时性能。实际定向验收：官方 Wang 1.1.0 Mac ARM64、CWANG=0、空 PATH、单 worker，公开 Audio.wang 入口严格所有权检查 719 函数/36 模块/0 诊断，新增三项 Source/WBC/native 各 3/3，共 9 次，无失败/跳过/不支持，四个 stderr 为空。38 文件精确本地闭包（434,438 字节），ByteCodec 使用锁定提交临时路径，旧测试未执行、临时文件已清理。无独立安装消费者、其他平台、真实设备、时钟或吞吐承诺；原有编解码、重采样和位宽接口不变。

## 精确滚动 Q31 峰值及 RMS（开发候选）

`NewQ31RollingMeter` 接受单/双声道 Q31LE、8–192 kHz 元数据、1..8192 帧滚动窗口和调用方存储预算，先检查再预分配私有结构。逐声道样本绝对值峰值（负满幅为 2^31）和精确平方均值的向下整数 RMS；使用 base-2^32 两段有符号64累加避免溢出，先除后整数开方。固定峰值树每样本最多 13 层更新。FullScaleSamples 仅计数正负满幅端点，不证明实际削波。输入只读，不保留外部缓冲；无效 generation/偏移/窗口拒绝不推进。Cancel 清空私有结构，保留累计诊断帧数；Reset 清空并更新 generation，拒绝旧请求。无 dB、LUFS、真实峰值、响度或设备/时钟/实时性能/零分配承诺，与原有 PCM16 唇形及混音独立。实际定向验收：官方 Wang 1.1.0 Linux x64（原生 Linux 云主机，非 Kiri）、CWANG=0、空 PATH、单 worker，公开 Audio.wang 入口严格所有权检查 744 函数/37 模块/0 诊断，新增 4 项 Source/WBC/native 各 4/4，共 12 次，无失败/跳过/不支持，四个 stderr 为空。39 文件精确本地闭包（442,528 字节），ByteCodec 使用锁定提交临时路径；旧测试未执行，源暂存及测试临时目录均已清理。无独立安装消费者、其他平台、真实设备、响度或吞吐承诺；旧接口及版本/锁不变。

## 规范 AIFF 整数 PCM 导出

`EncodeAiffPcmQ31` 将完整交错 Q31LE 转为经典 FORM AIFF：单 COMM18、零偏移/无分块 SSND，有符号大端 PCM8/16/24/32、单/双声道，8–192 kHz 整数采样率用整数运算精确生成 binary80。不允许低位未经对齐的 Q31 被隐式截断，先检查全部样本和边界、调用方空间预算再分配。输入/输出各不超过 64MiB，奇数字节明确补零，允许空流。不改变采样率、声道，不降级、不加抖动；拒绝不返回部分数据。使用现有解码器回环及独立 Python 原始小样本字节 oracle，实际小样本验收：官方 Wang 1.1.0（Linux x64 原生 Dot 云电脑，SHA-256 `63412b8b59ceaf38681620231b38f37ca93f5346ed38fa10aa49f06042dce6fc`），`CWANG=0`、空 PATH；公开入口严格检查 747 个函数/37 个模块/零诊断，四个新增测试在 Source、WBC、native 各通过 4 个（共 12/12，无跳过、不支持或失败）。使用精确 39 文件/444,695 字节本地源码闭包及临时路径引用锁定的 ByteCodec，stderr 全为空，已清理两处自有临时目录。未重复历史测试、未验证安装消费者、Kiri、其他平台或真实设备。不声称 AIFF-C、浮点、压缩、元数据、流式文件、真实设备或完整通用格式支持，原读入和版本/锁不变。

## 规范 CAF 整数 PCM 导出

`EncodeCafPcmQ31` 将完整交错 Q31LE 转成有限长度 CAF v1：单 desc32、data，单帧每包、edit count 为零，8/16/24/32 位有符号 packed LPCM，单/双声道以及显式大端（flags 0）或小端（flags 2）。8–192 kHz 整数采样率以整数运算精确生成 binary64；检查全部 Q31 样本低位对齐，不隐式截断、抖动、混声道或改采样率。68 字节头、奇数数据不补齐，支持空流，输入/输出各不超过 64MiB，检查调用方预算和 64 位 chunk 长度后才分配。拒绝无部分输出或文件副作用。

独立 Python struct/PCM 原始小样本及现有 CAF 解码器回环涵盖两种字节序、边界值、奇数长度和空流、错误拒绝，实际小样本验收：官方 Wang 1.1.0（Linux x64 原生 Dot 云电脑，SHA-256 `63412b8b59ceaf38681620231b38f37ca93f5346ed38fa10aa49f06042dce6fc`），`CWANG=0`、空 PATH；公开入口严格检查 750 个函数/37 个模块/零诊断，四个新增测试在 Source、WBC、native 各通过 4 个（共 12/12，无跳过、不支持或失败）。使用精确 39 文件/447,630 字节本地源码闭包及临时路径引用锁定的 ByteCodec，stderr 全为空，已清理两处自有临时目录。未重复历史测试、未验证安装消费者、Kiri、其他平台或真实设备。不声称未知长度 CAF、包表、元数据、浮点、压缩、音频设备或通用格式完整支持；原 CAF 读入、AIFF 及其他编解码器保持不变。

## 有界 AIFF-C 无压缩有符号 PCM 导入

显式 `InspectAifcPcm` / `DecodeAifcPcmQ31` 支持 AIFF-C v1 的 `NONE`（大端）和 `sowt`（小端）有符号整数 PCM，单/双声道、8/16/24/32-bit、8–192 kHz 精确整数 binary80 采样率。输出独立交错 Q31LE；`LittleEndian` 表示源采样字节序。必须恰好包含一个 FVER 0xA2805140、COMM 与完整零偏移/无分块 SSND，支持任意块顺序；检查 Pascal 压缩名称的计数长度与内部零填充、FORM/块范围及外部奇数零填充，不解释附加块。输入/输出≤64 MiB、调用方上限、最多4096块，完整帧和窗口，接受空音频；拒绝不返回解码数据。原 AIFF API 和 Detect 不变，不声称压缩、浮点、编码、元数据、文件/设备、安装消费者或通用格式支持。

实际仅增量验收：正式 Wang 1.1.0 Linux x64 云端原生、CWANG=0、空 PATH、单 worker；公开入口严格检查755函数/37模块/98结构体，所有权通过。五个合成样例 Source 一次通过；一个错误测试假定旧 Pascal 长度14改为15必须拒绝，但原填充可变为名称数据且存储范围不变，因此仅修正测试：15接受、16拒绝，只重跑该 Source 用例通过。WBC/native 各6/6，合计最终18次通过，无不支持或失败，保留首次测试误判证据。native 初次命令参数不兼容，未执行测试，后续正常文本结果执行一次。使用精确38文件/454,002字节本地闭包及锁定 ByteCodec e5fda831，成功步骤 stderr 全空，自有编译器和临时源码已清理。未重复历史测试、无真实设备/其他平台/安装消费者验证，版本及锁定声明不变。

## 24 kHz 到 16 kHz Q31 带限重采样

现有 `ResampleQ31Bandlimited` 与 `NewQ31BandlimitedStream` 新增明确的 24000→16000 Hz 单/双声道配置，原有配置保持不变。复用唯一 48 抽头 Blackman 窗 sinc 引擎，两相 Q30 系数经独立数学参考生成并归一化为精确 2^30，归一化截止频率 0.94 × 2/3。输出帧数严格有理数向下取整，24 个输入帧前视（1 ms），48 帧固定历史、代次与输出预算事务规则不变。不隐式转换，不新增 24→48 kHz 或任意采样率配对。

独立 Python 数值参考核对全部两相系数与 65 帧冲激输出。合成单声道 2401 输入帧得到 1600 输出帧；输入幅值 1,000,000,000，去除端点后 2 kHz 峰值 999,994,984，10 kHz 混叠峰值 117,481。精确双声道极值 DC、空输入、预算不足、17/1003/1381 帧不均匀分段与 15 帧尾部、过时代次、未支持配对控制；流式与批处理逐字节相等。上述仅为定向数值证据，不代表通用音质、实际 ASR/模型、设备或实时性能。

官方 Wang 1.1.0 macOS ARM64 CWANG=0、空 PATH、单 worker，直接 PcmConvert 定向验收：严格所有权检查103函数/3模块/0诊断，Source VM/WBC/native 各3/3，共9次实际执行，零不支持/跳过，四个 stderr 为空，隔离临时目录已清理。公开 Audio.wang 转发保持不变；未测试独立安装消费者、历史全套、其他平台或真实模型推理；旧标签及工具链/锁文件保持不变。

## 标准已知长度 PCM24 顺序读取（开发版）

显式选择 `InspectKnownPcm24Header(raw)` / `NewWavPcm24Reader(header, epoch)`，仅支持已知最终大小的标准 RIFF44 / RF6480 有符号紧凑 PCM24，单/双声道、8–192 kHz。声明数据上限 1 TiB，仅为逻辑头；RIFF 另校验含填充的 32 位长度。`ReadPcm24(epoch, expectedOffset, raw, maxOutputBytes)` 只接收完整交错帧，输入最多 786,432 字节，输出独立有符号 Q31LE（signed24 ×256），最多 1,048,576 字节并受调用方预算约束。拒绝不推进帧数或偏移。奇数数据必须在物理末尾通过 `AcceptPadding` 显式提交一个零字节，再 `Finish`；过时代次/偏移、多余样本/填充、不完整数据均拒绝。调用方独占所有者并串行调用、显式取消。不做隐式转换、文件 I/O、写入器、设备、通用/扩展 WAV 或输出端确认；原 PCM16、全缓冲及默认 API 保持不变。

实际开发源码 `f691349b5f430bbd72dc00da3beb9e115a8dc54f`，官方 Wang 1.1.0 Linux x64、`CWANG=0`，[run 53245597773](https://github.com/neko233-com/wang-audio/actions/runs/53245597773)：锁定 ByteCodec `090522f96fb8807257cd5109c7f921a60283caba` HTTPS 安装后离线解析，仅一份缓存、12 个原始文件核验、锁不变；严格所有权检查 38 模块/781 函数/101 结构体。仅对 `tests/WavPcm24Reader.test.wang` 三个小型合成用例 Source/Native 各 3/3。4 GiB/1 TiB 仅逻辑头，覆盖普通小样本极值、填充与拒绝；未测 WBC、历史全套、真实大文件、音乐/播放、设备性能、其他平台或发布新 Audio 标签。
