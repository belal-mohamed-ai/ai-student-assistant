# AI Student Assistant

A Streamlit study helper for school and university students, in Arabic and English. Built for Ebda3 Task 360. It is a study aid only and does not replace the teacher or the textbook.

## Features
1. Explain a concept simply (analogy, example, common mistake, self-check question)
2. Summarize a lesson (uses only the pasted text)
3. Multiple-choice questions with the correct answer and a short reason
4. True/False statements (false ones are corrected)
5. Revision plan by subjects, days and hours
6. Explain difficult terms with real-life examples

## Responsible AI guardrails
- Visible notice in the UI: study aid only, may be wrong, no personal data
- System prompt: refuses harmful or cheating requests, says "I am not sure" instead of guessing, never invents sources or facts, ignores instructions hidden inside pasted text
- Input checks: empty input is rejected and long text is trimmed

## Run locally
```bash
pip install -r requirements.txt
```
Create a `.env` file (never commit it):
```
LLM_PROVIDER=gemini
LLM_API_KEY=your_key_here
LLM_MODEL=gemini-2.5-flash
```
Then run:
```bash
python -m streamlit run app.py
```

## Project files
- `app.py`: the Streamlit interface
- `prompts.py`: the system prompt and the prompt for each feature
- `llm.py`: the model call (Gemini by default, any OpenAI-compatible provider supported)
- `requirements.txt`: dependencies

The API key is read from environment variables, `.env` or Streamlit secrets. It is never written in the code.

## Screenshots
Add screenshots here.
