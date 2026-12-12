import requests
import streamlit as st
import html
import re


st.set_page_config(
    page_title="PrivacyGuard",
    page_icon="🛡️",
    layout="wide"
)

# CUSTOM STYLING
st.markdown("""
<style>
.protected-code {
    background-color: #262730;
    color: #FAFAFA;
    padding: 16px;
    border-radius: 8px;
    border: 1px solid #444654;
    font-family: monospace;
    font-size: 0.875rem;
    line-height: 1.8;
    white-space: pre-wrap;
    overflow-wrap: anywhere;
    word-break: break-word;
    width: 100%;
    box-sizing: border-box;
}

.protected-token {
    color: #60A5FA;
    background-color: #1E3A5F;
    padding: 2px 4px;
    border-radius: 4px;
    font-weight: bold;
}

.redacted-token {
    color: #FCA5A5;
    background-color: #5F1D1D;
    padding: 2px 4px;
    border-radius: 4px;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)

def format_protected_prompt(prompt):

    pattern = (
        r'\[(?:PERSON|LOCATION|EMAIL_ADDRESS|PHONE_NUMBER|'
        r'IP_ADDRESS|CREDIT_CARD|IBAN_CODE|US_SSN|URL|DATE_TIME|SERVER_NAME)'
        r'_\d+\]|\[REDACTED\]'
    )

    parts = []
    last_end = 0

    for match in re.finditer(pattern, prompt):

        # Preserve ordinary text before the placeholder.
        parts.append(
            html.escape(prompt[last_end:match.start()])
        )

        token = match.group()

        if token == "[REDACTED]":
            parts.append(
                f'<span class="redacted-token">'
                f'{html.escape(token)}</span>'
            )
        else:
            parts.append(
                f'<span class="protected-token">'
                f'{html.escape(token)}</span>'
            )

        last_end = match.end()

    # Preserve the remaining prompt text.
    parts.append(html.escape(prompt[last_end:]))

    return "".join(parts)

st.caption(
    "Demonstration Prototype Only: use synthetic personal data only. "
    "The protected prompt is sent to Groq for inference."
)

st.title("🛡️ PrivacyGuard")

st.caption(
    "Privacy-preserving gateway prototype for LLM applications"
)

api_url = st.sidebar.text_input(
    "API URL",
    "http://localhost:8000"
)

prompt = st.text_area(
    "Enter a prompt to inspect and protect",
    height=180,
    placeholder=(
        "Example: Contact Jane Doe at jane@example.com "
        "about server 192.168.1.25"
    )
)

mode = st.radio(
    "Protection method",
    ["replace", "redact"],
    horizontal=True
)

call_llm = st.checkbox(
    "Send protected prompt to Groq",
    value=True
)

restore = st.checkbox(
    "Restore placeholders in the final answer (not recommended)",
    value=False
)

if st.button("Protect and process", type="primary"):

    if not prompt.strip():

        st.warning("Enter a prompt first.")

    else:

        try:

            response = requests.post(
                f"{api_url.rstrip('/')}/protect",
                json={
                    "prompt": prompt,
                    "protection": mode,
                    "call_llm": call_llm,
                    "restore_placeholders": restore
                },
                timeout=90,
            )

            if response.ok:

                data = response.json()

                left, right = st.columns([60, 40])

                with left:

                    st.subheader("Protected prompt")

                    formatted_prompt = format_protected_prompt(
                        data["protected_prompt"]
                    )

                    st.markdown(
                        f'<div class="protected-code">'
                        f'<pre style="margin:0; white-space:pre-wrap; '
                        f'overflow-wrap:anywhere; word-break:break-word;">'
                        f'{formatted_prompt}</pre></div>',
                        unsafe_allow_html=True
                    )

                    st.metric(
                        "Detected entities",
                        data["entity_count"]
                    )

                    # LLM RESPONSE
                    if data["llm_response"] is not None:

                        st.subheader("LLM response")

                        st.write(data["llm_response"])

                        if data["response_warnings"]:

                            st.warning(
                                "Potential sensitive information was "
                                "detected in the response."
                            )

                            for warning in data["response_warnings"]:

                                st.write(f"- {warning}")

                with right:

                    st.subheader("Detection report")

                    st.json(data["detected_entities"])

                    st.metric(
                        "Processing latency",
                        f'{data["latency_ms"]} ms'
                    )

                st.caption(data["note"])

            else:

                try:
                    error_detail = response.json().get(
                        "detail",
                        response.text
                    )
                except ValueError:
                    error_detail = response.text

                st.error(error_detail)

        except requests.RequestException as exc:

            st.error(f"Could not reach the API: {exc}")
