# WhatsApp AI Reply Assistant

## Project overview

WhatsApp AI Reply Assistant is a local Python CLI for drafting WhatsApp replies with Mistral AI and sending an approved draft through Meta Cloud API. It does not receive messages automatically and never sends without explicit confirmation.

## Architecture diagram

```mermaid
flowchart LR
    A[Incoming WhatsApp message] --> B[Local Python CLI]
    B --> C[Mistral AI chat completions]
    C --> D[Reviewed reply draft]
    D --> E{Explicit --confirm flag}
    E --> F[Meta Cloud API]
    E --> G[Keep draft without sending]
```

## Features

- Generate concise reply drafts with general-support guardrails.
- Avoid invented facts and escalate sensitive or off-topic requests.
- Send only the exact reviewed text to the confirmed recipient.
- Require the `--confirm` flag before any Meta Cloud API send.
- Use mocked API tests with no live credentials required.

## Installation instructions

Requirements: Python 3.10 or later.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e .
```

## Configuration

Set the credentials in your local environment. Do not commit their values.

```bash
export MISTRAL_API_KEY="your-mistral-api-key"
export META_ACCESS_TOKEN="your-meta-access-token"
export META_PHONE_NUMBER_ID="your-meta-phone-number-id"
```

Optional settings:

```bash
export MISTRAL_MODEL="mistral-small-latest"
export META_GRAPH_API_BASE_URL="https://graph.facebook.com"
```

`MISTRAL_MODEL` defaults to `mistral-small-latest`. `META_GRAPH_API_BASE_URL` defaults to `https://graph.facebook.com`; set a versioned base URL if your Meta app requires one.

## Usage

Draft a reply:

```bash
whatsapp-ai-reply-assistant draft "Hello, how can I help you?"
```

Send a reviewed draft explicitly:

```bash
whatsapp-ai-reply-assistant send \
  --to 15551234567 \
  --message "Thanks for contacting us. How can we help?" \
  --confirm
```

The recipient must contain digits only, with the country code and no `+` prefix.

## Screenshots

Screenshots of the CLI will be added here.

## Testing instructions

Run the standard-library test suite from the repository root:

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. python -m unittest discover -s tests -v
```

The tests mock Mistral AI and Meta Cloud API calls. They do not send real WhatsApp messages.
