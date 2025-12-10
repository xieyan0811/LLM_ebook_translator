# 电子书翻译器

使用大语言模型 (如 GPT-4o-mini) 将 EPUB 电子书翻译成其他语言的命令行工具。

## ✨ 核心特性

- 📚 **完整保留格式** - 保持 EPUB 原有结构、样式和图片
- 💰 **Token 用量统计** - 翻译前预估费用，避免意外开销
- 🔄 **断点续传** - 支持中断后继续，避免重复消费 token
- 🔌 **多模型兼容** - 支持 OpenAI 及兼容接口的各种模型

## ⚠️ 重要提示

由于翻译整本书会消耗大量 token 和时间（可能需要几十分钟到几小时），**强烈建议**：

1. **先测试费用**: 使用 `--test` 查看预估费用
2. **小范围试验**: 中途按 `Ctrl+C` 中断，检查前几章翻译质量
3. **确认后继续**: 再次运行会自动从中断处继续翻译
4. **保存原文件**: 翻译前务必备份原始 EPUB 文件

## 📦 快速开始

### 1. 安装

```bash
git clone https://github.com/yourusername/LLM_ebook_translator.git
cd LLM_ebook_translator
pip install -r requirements.txt
```

### 2. 配置

复制 `.env.example` 为 `.env` 并填入你的 API Key：

```bash
cp .env.example .env
# 编辑 .env 文件，填入你的 API Key
```

`.env` 文件示例：
```bash
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-4o-mini
OPENAI_BASE_URL=https://api.openai.com/v1
```

### 3. 使用

```bash
# 步骤 1: 先测试,查看费用(不实际翻译)
python translate.py -i book.epub --test

# 步骤 2: 开始翻译(翻译几章后可按 Ctrl+C 中断检查质量)
python translate.py -i book.epub -o book_zh.epub

# 步骤 3: 如果质量满意,再次运行会自动继续翻译剩余部分
python translate.py -i book.epub -o book_zh.epub

# 不满意则调整参数重新开始:
python translate.py -i book.epub -o book_zh.epub --no-resume
```

## 📋 命令行参数

### 常用参数

| 参数 | 说明 | 默认值 |
|-----|-----|--------|
| `-i, --input` | 输入 EPUB 文件（必需） | - |
| `-o, --output` | 输出 EPUB 文件 | `{input}_zh.epub` |
| `--test` | 仅测试，计算费用 | - |
| `--block-size` | 每次翻译的 token 块大小 | `1024` |
| `--no-resume` | 从头开始（不使用断点续传） | - |
| `--debug` | 显示详细调试信息 | - |

完整参数列表请运行:`python translate.py --help`

## ⚙️ 配置说明

### 环境变量

| 变量 | 说明 | 必需 |
|-----|------|-----|
| `OPENAI_API_KEY` | OpenAI API Key | ✅ |
| `OPENAI_MODEL` | 模型名称 | ❌ (默认 gpt-4o-mini) |
| `OPENAI_BASE_URL` | API 端点 | ❌ (默认 https://api.openai.com/v1) |
| `HTTP_PROXY` / `HTTPS_PROXY` | 代理设置 | ❌ |

### 支持的模型

支持任何兼容 OpenAI API 的服务：
- OpenAI 官方 (GPT-4, GPT-4o-mini 等)
- Azure OpenAI
- 国内中转服务 (如 ChatAnywhere)
- 本地模型 (如 Ollama, LocalAI)

## 💰 费用参考

以 GPT-4o-mini 为例（2025年12月）：约 $0.15/INPUT, $0.60/OUTPUT

详见：https://platform.openai.com/docs/pricing

| 书籍规模 | Token 数 | 预估费用 |
|---------|---------|---------|
| 小说 (200页) | ~50K | $0.04 |
| 技术书 (400页) | ~150K | $0.11 |
| 长篇 (800页) | ~300K | $0.23 |

� **使用 `--test` 可获得准确的费用预估**

## ❓ 常见问题

**Q: 翻译需要多长时间？**  
A: 取决于书的大小和模型速度。200页小说约需 10-30 分钟。

**Q: 中途中断了怎么办？**  
A: 直接再次运行相同命令，会自动从中断处继续。

**Q: 如何从头重新翻译？**  
A: 使用 `--no-resume` 参数或删除进度文件 `/tmp/epub_trans_progress_*.json`

**Q: 翻译质量不满意？**  
A: 尝试使用更强模型（如 gpt-4）或调整 `--block-size` 参数。

**Q: 支持其他电子书格式吗？**  
A: 目前仅支持 EPUB。其他格式可先用 Calibre 转换为 EPUB。

## 📄 开源协议

MIT License

---

**⭐ 如果这个项目对你有帮助，请给个 Star！**
