# EBook Translator

A command-line tool for translating EPUB e-books to other languages using Large Language Models (e.g., GPT-4o-mini).

[中文文档](README_cn.md) | English

## ✨ Core Features

- 📚 **Complete Format Preservation** - Maintains original EPUB structure, styles, and images
- 💰 **Token Usage Statistics** - Estimate costs before translation to avoid unexpected expenses
- 🔄 **Resume Support** - Continue from interruption to avoid duplicate token consumption
- 🔌 **Multi-Model Compatible** - Supports OpenAI and various compatible API interfaces

## ⚠️ Important Notes

Since translating an entire book consumes significant tokens and time (possibly tens of minutes to hours), **strongly recommend**:

1. **Test costs first**: Use `--test` to view estimated costs
2. **Small-scale trial**: Press `Ctrl+C` to interrupt, check quality of first few chapters
3. **Continue after confirmation**: Run again to automatically continue from interruption
4. **Backup original**: Always backup original EPUB file before translation

## 📦 Quick Start

### 1. Installation

```bash
git clone https://github.com/yourusername/LLM_ebook_translator.git
cd LLM_ebook_translator
pip install -r requirements.txt
```

### 2. Configuration

Copy `.env.example` to `.env` and fill in your API Key:

```bash
cp .env.example .env
# Edit .env file and fill in your API Key
```

`.env` file example:
```bash
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-4o-mini
OPENAI_BASE_URL=https://api.openai.com/v1
```

### 3. Usage

```bash
# Step 1: Test first to check costs (no actual translation)
python translate.py -i book.epub --test

# Step 2: Start translation (can press Ctrl+C after a few chapters to check quality)
python translate.py -i book.epub -o book_translated.epub

# Step 3: If quality is satisfactory, run again to continue translating remaining parts
python translate.py -i book.epub -o book_translated.epub

# If not satisfied, adjust parameters and restart:
python translate.py -i book.epub -o book_translated.epub --no-resume
```

## 📋 Command Line Arguments

### Common Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `-i, --input` | Input EPUB file (required) | - |
| `-o, --output` | Output EPUB file | `{input}_zh.epub` |
| `--test` | Test mode only, calculate costs | - |
| `--block-size` | Token block size per translation | `1024` |
| `--no-resume` | Start from scratch (no resume) | - |
| `--debug` | Display detailed debug information | - |

For complete argument list, run: `python translate.py --help`

## ⚙️ Configuration

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `OPENAI_API_KEY` | OpenAI API Key | ✅ |
| `OPENAI_MODEL` | Model name | ❌ (default: gpt-4o-mini) |
| `OPENAI_BASE_URL` | API base URL | ❌ (default: https://api.openai.com/v1) |
| `HTTP_PROXY` / `HTTPS_PROXY` | Proxy settings | ❌ |

### Supported Models

Supports any OpenAI API-compatible service:
- OpenAI official (GPT-4, GPT-4o-mini, etc.)
- Azure OpenAI
- Third-party services (e.g., ChatAnywhere)
- Local models (e.g., Ollama, LocalAI)

## 💰 Cost Reference

Using GPT-4o-mini as example (December 2025): ~$0.15/INPUT, $0.60/OUTPUT

For details: https://platform.openai.com/docs/pricing

| Book Size | Tokens | Estimated Cost |
|-----------|--------|----------------|
| Novel (200 pages) | ~50K | $0.04 |
| Technical book (400 pages) | ~150K | $0.11 |
| Long book (800 pages) | ~300K | $0.23 |

💡 **Use `--test` for accurate cost estimation**

## ❓ FAQ

**Q: How long does translation take?**  
A: Depends on book size and model speed. A 200-page novel takes approximately 10-30 minutes.

**Q: What if translation is interrupted?**  
A: Simply run the same command again, it will automatically continue from where it stopped.

**Q: How to restart translation from scratch?**  
A: Use `--no-resume` parameter or delete progress file `/tmp/epub_trans_progress_*.json`

**Q: Translation quality not satisfactory?**  
A: Try using a stronger model (e.g., gpt-4) or adjust `--block-size` parameter.

**Q: Does it support other e-book formats?**  
A: Currently only EPUB is supported. Other formats can be converted to EPUB using Calibre first.

## 📄 License

MIT License

---

**⭐ If this project helps you, please give it a Star!**
