# PrivacyGuard: Privacy-Preserving LLM Gateway

PrivacyGuard is a Python research prototype that detects selected sensitive entities in prompts, transforms them before an LLM request, and checks generated responses for possible sensitive-data disclosure. 

It is designed as a research project around the privacy–utility trade-off in LLM applications.

Protected output sample
<img width="1656" height="985" alt="Screenshot 2026-12-12 at 12 32 58" src="https://github.com/user-attachments/assets/65a5f787-1b48-44ab-aaa7-ad434f059b32" />

Redacted Output Sample
<img width="1654" height="984" alt="Screenshot 2026-12-12 at 12 34 51" src="https://github.com/user-attachments/assets/bad09af6-d55e-4151-bc75-ab29a6442705" />


## Features

- Sensitive-entity detection with Microsoft Presidio and spaCy.
- Regex fallback for email addresses, IPv4 addresses and phone-like strings.
- Two prompt transformations: redaction and typed pseudonymisation.
- Optional Groq LLM integration.
- Response inspection for likely sensitive entities.
- FastAPI backend and Streamlit interface.
- Synthetic evaluation examples and pytest tests.
- No prompt or response logging by the application.

## Important security notice

This is an experimental prototype, not a privacy guarantee or production security product. Detection can miss sensitive information. Do not submit real confidential, medical, financial, personal or restricted network data. Sending a transformed prompt to Groq still sends data to an external provider. Review the provider's current privacy and data-retention terms before use.


## Requirements

- Python 3.10–3.12 recommended.
- A Groq API key for live LLM requests (optional).
- Internet connection to install dependencies and call Groq.

## Installation

```bash
git clone https://github.com/oyeyemixisco/PrivacyGuard.git
cd PrivacyGuard

python -m venv .venv
# macOS/Linux:
source .venv/bin/activate
# Windows:
# .venv\\Scripts\\activate

pip install -r requirements.txt
python -m spacy download en_core_web_lg
```

Presidio uses spaCy for recognisers. If the language model is unavailable, the application falls back to regex detection for a limited set of entities.

## Configure Groq

Open a Groq account and set up api_key
Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
# feel free to change model if you encounter error
GROQ_MODEL=openai/gpt-oss-120
```

## Run the API

```bash
uvicorn app.main:app --reload --port 8000
```

API documentation: http://localhost:8000/docs

Health check: http://localhost:8000/health

## 5. Run the interface

In a second terminal:

```bash
streamlit run streamlit_app.py
```

Open the local Streamlit URL shown in the terminal (usually http://localhost:8501).

## Example API request

```bash
curl -X POST http://localhost:8000/protect \\
  -H "Content-Type: application/json" \\
  -d '{
    "prompt": "CMy name Xisco, I live in Paris",
    "protection": "replace",
    "call_llm": true,
    "restore_placeholders": false
  }'
```

For a local test without calling Groq, set `"call_llm": false`.

## Run tests and evaluation

```bash
pytest -q
python -m experiments.evaluate_detection
```

The included evaluation is intentionally small and synthetic. For a credible research evaluation, expand the labelled dataset, report per-entity precision/recall/F1, document false positives and false negatives, and compare the unprotected and protected task outputs.



## Research positioning

**Title:** PrivacyGuard: A Privacy-Preserving Gateway for Sensitive Information Minimisation in LLM Applications

**Research question:** To what extent can prompt-level detection and transformation reduce direct-identifier exposure to an external LLM while preserving downstream task utility?

**Contribution:** An extensible prototype and reproducible evaluation comparing redaction and typed pseudonymisation under a clearly stated threat model.

## License

MIT. Review and adapt the license if you add third-party datasets, models or code with different terms.


## Run a local demonstration

1. Create and activate a virtual environment:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

2. Install the dependencies and the Presidio English language model:

   ```bash
   pip install -r requirements.txt
   python -m spacy download en_core_web_lg
   ```

3. Copy `.env.example` to `.env` and add your Groq API key locally:

   ```bash
   cp .env.example .env
   ```

   Set `GROQ_API_KEY` in `.env`. Do not commit `.env` or share your API key.

4. Start the API:

   ```bash
   uvicorn app.main:app --reload --port 8000
   ```

5. In a second terminal, activate the same virtual environment and start the interface:

   ```bash
   streamlit run streamlit_app.py
   ```

6. Open the Streamlit URL shown in the terminal (normally `http://localhost:8501`).
   The API health check and interactive API documentation are available at
   `http://localhost:8000/health` and `http://localhost:8000/docs`.

### Suggested synthetic demo prompt

```text
My name is Oyeyemi Dare. My email is jblackandwhite@gmail.com and my phone number
is +1 234 567 9. I live in Paris.
```

The exact entities detected depend on the recognisers and confidence thresholds.
Use synthetic examples only. This prototype is not a guarantee of anonymisation,
formal differential privacy, or protection against every form of information
leakage. The protected prompt is sent to Groq for inference, so review the
provider's data-handling terms before using any non-public information. (use with caution and double-check results)

