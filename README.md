# DailyFlow AI

**DailyFlow AI – Your Personal Productivity Assistant**

A conversational productivity assistant built with **LangChain**, **Groq**, and **Streamlit**.

## Features
- Daily and weekly planning
- Task prioritization
- Breaking goals into actionable steps
- Realistic time-block suggestions
- Drafting professional emails and messages
- Short-term conversation history within the current browser session
- Streaming responses

## Tech stack
- Python
- Streamlit (user interface)
- LangChain Core and LangChain-Groq
- Groq API (LLM inference)

## Run locally

1. Create and activate a virtual environment.
2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Create `.streamlit/secrets.toml` and add:

   ```toml
   GROQ_API_KEY = "paste_your_groq_api_key_here"
   # Optional:
   MODEL = "openai/gpt-oss-120b"
   ```

4. Start the app:

   ```bash
   streamlit run app.py
   ```

## Deploy on Streamlit Community Cloud

1. Upload the project files to a GitHub repository.
2. Open https://share.streamlit.io/ and sign in with GitHub.
3. Select **Create app**.
4. Select the repository, branch (`main`), and main file path (`app.py`).
5. Open **Advanced settings** and add the following under **Secrets**:

   ```toml
   GROQ_API_KEY = "paste_your_groq_api_key_here"
   MODEL = "openai/gpt-oss-120b"
   ```

6. Click **Deploy** and wait for the app to build.

Never upload your real API key to GitHub. Keep `.streamlit/secrets.toml` private; it is excluded by `.gitignore`.

## Configuration

- `GROQ_API_KEY` (required): API key from the Groq Console.
- `MODEL` (optional): Groq model identifier. Defaults to `openai/gpt-oss-120b`.

## Notes
- Conversation history is kept in Streamlit session state for the active browser session. It is not permanent memory.
- The app drafts messages but does not send emails, create calendar events, or modify external apps.
