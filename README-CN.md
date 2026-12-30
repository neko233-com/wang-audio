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
