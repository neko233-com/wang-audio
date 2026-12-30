# wang-audio

[English](README.md) | 简体中文

WAV 头解析与音频格式魔数检测。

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
