# 🔬 ResearchMind

A multi-agent AI research assistant that searches the web, scrapes content, writes structured reports, and critically reviews them — all in one pipeline.

Built with **LangChain**, **Mistral AI**, and **Streamlit**.

---

## 🤖 How It Works

```
Search Agent → Reader Agent → Writer Chain → Critic Chain
```

1. **Search Agent** — finds recent web information using Tavily
2. **Reader Agent** — scrapes the most relevant URL for deeper content
3. **Writer Chain** — generates a structured research report
4. **Critic Chain** — scores the report and gives actionable feedback

---

## 🚀 Getting Started

```bash
git clone https://github.com/your-username/researchmind.git
cd researchmind
pip install -r requirements.txt
```

Create a `.env` file:

```env
MISTRAL_API_KEY=your_key_here
TAVILY_API_KEY=your_key_here
```

Run the app:

```bash
streamlit run app.py
```

---

## 🛠️ Tech Stack

- [LangChain](https://langchain.com) — agent orchestration
- [Mistral AI](https://mistral.ai) — language model
- [Tavily](https://tavily.com) — web search
- [Streamlit](https://streamlit.io) — UI
- [BeautifulSoup4](https://pypi.org/project/beautifulsoup4/) — web scraping

---

## 📁 Project Structure

```
├── app.py          # UI and pipeline
├── agents.py       # Agent and chain definitions
├── tools.py        # Search and scrape tools
├── pipeline.py     # Pipeline orchestration logic
└── .env            # API keys (not committed)
```

---

> Built with LangChain + Tavily + BeautifulSoup4 + Mistral AI + Streamlit
