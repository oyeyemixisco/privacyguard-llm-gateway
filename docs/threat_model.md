# Threat model

## Assets
- Direct identifiers (names, emails, phone numbers, IP addresses).
- User prompts and generated responses.
- Placeholder-to-original-value mapping.
- Groq API credential.

## Trust assumptions
- The local machine and its environment variables are trusted.
- The external LLM provider is outside the local trust boundary.
- Synthetic examples are used for development and evaluation.

## Threats considered
1. Accidental disclosure of direct identifiers in prompts.
2. Model-generated repetition of sensitive values.
3. Exposure of secrets through application logs.
4. Over-collection of information unnecessary for the task.

## Mitigations
- Detect and replace selected entity types before the provider call.
- Keep the placeholder mapping in request memory only.
- Inspect model output for likely identifiers.
- Do not log prompts, mappings, API keys or responses.
- Keep restoration disabled by default.

## Limitations
- Detection is not complete and does not guarantee privacy.
- The prototype does not prevent inference from quasi-identifiers or contextual clues.
- The output checker is not a formal information-flow control.
- No differential privacy guarantee is provided.
- Provider-side retention and processing are governed by the provider's terms and settings.
- Do not use real patient, customer, employee or confidential network data.
