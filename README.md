# College FAQ Chatbot (Streamlit)

A Gen AI-powered chatbot for college FAQs, built with **Python** and **Streamlit**. Students can ask about admissions, tuition, housing, majors, financial aid, and campus life.

## Features

- **RAG-style answers** — Retrieves relevant FAQs before answering
- **Gen AI mode** — Uses [Groq](https://groq.com) (Llama 3.3) when an API key is in `.env`
- **FAQ mode** — Smart keyword matching works without an API key
- **Streamlit UI** — Chat interface with suggested questions and sidebar

## Project structure

```
app.py              # Streamlit app (main entry point)
chat_service.py     # OpenAI + RAG chat logic
faq_search.py       # FAQ search and local answers
data/faqs.py        # College info and FAQ knowledge base
requirements.txt
.streamlit/
```

## Run locally

1. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

2. **Optional: enable Gen AI**

   Add to `.env` (get a key at [console.groq.com](https://console.groq.com)):

   ```
   GROQ_API_KEY=gsk_your_key_here
   ```

   Your existing `groc_api_key` variable in `.env` is also supported.

3. **Start the app**

   ```bash
   streamlit run app.py
   ```

   Open the URL shown in the terminal (usually http://localhost:8501).

## Deploy on Streamlit Cloud

1. Push this repo to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io) and create a new app.
3. Set **Main file path** to `app.py`.
4. In **Settings → Secrets**, add:

   ```toml
   GROQ_API_KEY = "gsk-your-key"
   ```

5. Deploy. The app will install packages from `requirements.txt` automatically.

## Customize FAQs

Edit `data/faqs.py` to change college name, contact info, questions, answers, and suggested starter questions.

## Tech stack

- **UI:** Streamlit  
- **AI:** Groq API (optional)  
- **Language:** Python 3.10+
