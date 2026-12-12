# Architecture

```text
User / client
    |
    v
FastAPI gateway
    |
    v
Sensitive-data detector (Presidio + regex fallback)
    |
    v
Prompt transformer (redaction or typed pseudonyms)
    |
    v
Groq API (only the transformed prompt is sent)
    |
    v
Response inspector
    |
    v
Client
```

## Trust boundaries

- Client to gateway: user-provided prompt enters the trusted application boundary.
- Gateway to Groq: transformed prompt leaves the local application and is processed by the provider.
- Local placeholder map: held only in request memory; never persisted by this prototype.
- Response: inspected for likely PII before it is returned.

## Design choices

The placeholder mapping is not sent to Groq. Restoration is opt-in and disabled by default. The API does not log prompts or model responses. Detection is heuristic and can miss sensitive data or flag ordinary text.
