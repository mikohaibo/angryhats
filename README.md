# Six Thinking Hats AI Discussion

This project implements the Six Thinking Hats methodology using AI agents. Each agent represents one of the six thinking hats and contributes to a dynamic discussion from their unique perspective. The script supports both local LLMs (via [Ollama](https://ollama.ai/)) and OpenAI's API.

---

## Features

- **Dynamic AI-driven discussion** based on the Six Thinking Hats framework
- **Supports local LLMs** (Ollama) and OpenAI API
- **Web content extraction** for discussions about URLs
- **Export discussion history** to JSON

---

## Requirements

- Python 3.8+
- [Ollama](https://ollama.ai/) (for local LLMs, recommended)
- Or an OpenAI API key (for OpenAI LLMs)

---

## Setup Instructions

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/six-hats-discussion.git
cd six-hats-discussion
```

### 2. Create and Activate a Python Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Python Dependencies

```bash
pip install -r requirements.txt
```

If `requirements.txt` is missing, install manually:

```bash
pip install requests beautifulsoup4 python-dotenv
```

### 4. Set Up Your `.env` File

Create a `.env` file in the project root with the following content:

```env
# LLM provider: 'ollama' (default) or 'openai'
LLM_PROVIDER=ollama

# Ollama settings (if using local LLM)
OLLAMA_URL=http://localhost:11434
LLM_MODEL=llama3.2:1b

# OpenAI settings (if using OpenAI)
OPENAI_API_KEY=your-openai-api-key-here
```

- If using Ollama, make sure the model you specify in `LLM_MODEL` is downloaded (see below).
- If using OpenAI, set `LLM_PROVIDER=openai` and provide your API key.

---

## Running the Script

```bash
python six_hats_discussion.py
```

You will be prompted to enter a topic (or a URL), choose whether to use a moderator, and set the number of exchanges.

---

## Using Ollama (Local LLM)

1. [Install Ollama](https://ollama.ai/download).
2. Download a model, e.g.:

   ```bash
   ollama pull llama3.2:1b
   ```

3. Ensure Ollama is running (it usually runs as a background service).

---

## Using OpenAI

1. Set `LLM_PROVIDER=openai` in your `.env`.
2. Add your `OPENAI_API_KEY` to the `.env` file.

---

## Exporting Discussions

After the discussion, you will be prompted to export the conversation to a JSON file.

---

## Notes

- Make sure your `.env` file is **not** tracked by git (add `.env` to `.gitignore`).
- You can customize agent behavior in `agents.py` and discussion settings in `agent_config.py`.

---

## License

MIT License

---

## Acknowledgments

- Edward de Bono's Six Thinking Hats methodology
-
