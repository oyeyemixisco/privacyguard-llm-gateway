# PrivacyGuard: Privacy-Preserving LLM Gateway

PrivacyGuard is a Python research prototype that detects selected sensitive entities in prompts, transforms them before an LLM request, and checks generated responses for possible sensitive-data disclosure.

It is designed as a portfolio/research project around the privacy–utility trade-off in LLM applications.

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

The project does **not** implement differential privacy. Redaction and pseudonymisation are different techniques and do not provide differential privacy's mathematical guarantee.

## 1. Requirements

- Python 3.10–3.12 recommended.
- A Groq API key for live LLM requests (optional).
- Internet connection to install dependencies and call Groq.

## 2. Installation

```bash
git clone https://github.com/YOUR_USERNAME/PrivacyGuard.git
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

## 3. Configure Groq

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama-3.3-70b-versatile
```

Keep `.env` private. It is excluded from Git by `.gitignore`. Never paste your API key into source code, README files, screenshots, commits or public issues.

You can copy `.env.example` to `.env` and add your key locally.

## 4. Run the API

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

## 6. Example API request

```bash
curl -X POST http://localhost:8000/protect \\
  -H "Content-Type: application/json" \\
  -d '{
    "prompt": "Contact Alex at alex@example.com about host 192.168.1.25",
    "protection": "replace",
    "call_llm": true,
    "restore_placeholders": false
  }'
```

For a local test without calling Groq, set `"call_llm": false`.

## 7. Run tests and evaluation

```bash
pytest -q
python -m experiments.evaluate_detection
```

The included evaluation is intentionally small and synthetic. For a credible research evaluation, expand the labelled dataset, report per-entity precision/recall/F1, document false positives and false negatives, and compare the unprotected and protected task outputs.

## 8. Suggested research experiments

1. Baseline: send the original prompt (only with synthetic test data).
2. Redaction: replace detected entities with `[REDACTED]`.
3. Pseudonymisation: replace entities with typed placeholders.
4. Compare detection quality, residual PII leakage, task utility and latency.
5. Test adversarial prompts that ask the model to reveal or reconstruct placeholders.
6. Evaluate multiple entity categories and language settings.

Suggested metrics:
- Entity-level precision, recall and F1.
- Residual sensitive-entity rate in transformed prompts.
- Response leakage rate.
- Task success / answer quality using a defined rubric.
- End-to-end latency and overhead.

Do not claim privacy protection based only on the number of entities detected. Define the threat model and evaluate what information remains exposed.

## 9. Project structure

```text
PrivacyGuard/
├── app/
│   ├── anonymizer.py
│   ├── config.py
│   ├── detector.py
│   ├── llm_gateway.py
│   ├── main.py
│   ├── response_validator.py
│   └── schemas.py
├── docs/
│   ├── architecture.md
│   └── threat_model.md
├── experiments/
│   ├── evaluate_detection.py
│   └── sample_prompts.json
├── tests/
│   └── test_privacy.py
├── .env.example
├── .gitignore
├── Dockerfile
├── README.md
├── requirements.txt
└── streamlit_app.py
```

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
My name is John Smith. My email is john.smith@gmail.com and my phone number
is +1 415 555 0134. I manage a server with IP address 192.168.1.25.
Please help me investigate why the server cannot connect to the network.
```

The exact entities detected depend on the recognisers and confidence thresholds.
Use synthetic examples only. This prototype is not a guarantee of anonymisation,
formal differential privacy, or protection against every form of information
leakage. The protected prompt is sent to Groq for inference, so review the
provider's data-handling terms before using any non-public information.

