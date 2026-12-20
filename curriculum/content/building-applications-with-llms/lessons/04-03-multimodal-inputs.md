---
title: Multimodal inputs
module: 4
position: 3
minutes: 25
objectives:
  - Send images and documents to models
  - Extract structured data from documents
  - Work with speech input and output
skills: [llm-application-building]
sources:
  - title: "Anthropic: Vision"
    url: https://docs.claude.com/en/docs/build-with-claude/vision
  - title: "Anthropic: PDF support"
    url: https://docs.claude.com/en/docs/build-with-claude/pdf-support
  - title: "OpenAI: Speech to text"
    url: https://platform.openai.com/docs/guides/speech-to-text
---

## Why this matters

Business data isn't only text: scanned invoices, screenshots of errors, photos of damaged deliveries, charts in reports, voice messages. Modern models read images and PDFs and work with speech, which opens up features like "photograph your receipt" or "describe the problem by voice". These inputs bring their own costs, limits and risks.

## Images

Most current models accept images (JPEG, PNG, GIF, WebP) alongside text in a user message, as base64 data or a URL:

```text
message = {"role": "user", "content": [
    {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": b64_photo}},
    {"type": "text", "text": "This photo shows a delivered bike. List any visible damage as JSON: "
                             "[{part, damage, severity: low|medium|high}]. If none, return []."},
]}
```

Uses: reading screenshots and charts, checking product photos, describing images for accessibility, extracting text (OCR) from photos, comparing images.

Tips and limits:

- Images cost tokens roughly in proportion to their size; resize to what's needed (often around 1–1.5 megapixels).
- Put the image **before** the question, say exactly what to look for, and ask for structured output.
- Models can misread small text, count objects inaccurately and misjudge spatial positions; verify important results.
- Don't use models to identify people from photos; it raises legal and ethical issues (biometric data).

## Documents and PDFs

APIs increasingly accept PDFs directly, processing both text and page images (tables, charts, scans). For extraction:

1. Send the document (or relevant pages) with a schema (lesson 2.1).
2. Ask for evidence (page number, quote) for each field.
3. Validate (totals add up, dates plausible) and send low-confidence cases to human review.

For large document collections, combine with RAG: extract text per page, chunk and index, and send page images only for the pages that matter.

## Speech

- **Speech-to-text** (transcription): Whisper-family and provider models turn audio into text, often with timestamps and language detection; then process the text with an LLM (summarise a call, extract action items).
- **Text-to-speech**: generate natural voice for answers, notifications or accessibility.
- **Realtime voice** APIs handle low-latency spoken conversations directly (voice assistants, phone agents).
- Consider consent for recording, privacy of voice data (it's personal data and can be biometric) and disclosure when users talk to an AI.

## Cost and latency

Multimodal inputs are larger than text; batch offline document jobs, cache repeated documents (lesson 6.1), downscale images and process only needed pages.

## Common mistakes

- **Sending full-resolution photos** when a smaller image works.
- **Trusting OCR and counts** in critical documents without validation.
- **No human review path** for unclear scans.
- **Ignoring consent and privacy** for voice and faces.

## Try it

Design an "upload your receipt" feature for an expense app: input handling, the prompt and schema, validation rules and what happens when the model isn't sure.

Possible answer: accept JPEG/PNG/PDF, resize images to about 1,500 pixels on the long side; prompt with a schema (merchant, date, total, currency, VAT, line items, plus page/quote evidence and a confidence field); validate (date not in the future, total equals sum of items ± rounding, currency known); low confidence or failed validation → show the extracted fields for the user to correct before saving.

## Summary

- Models read images and PDFs; describe exactly what to extract and ask for structured, evidenced output.
- Speech-to-text, text-to-speech and realtime voice enable voice features, with consent and privacy care.
- Downscale and batch for cost; validate results and keep human review for unclear inputs.

## Key terms

- **Multimodal model:** A model that handles several input types.
- **OCR:** Optical character recognition.
- **Base64:** Text encoding of binary data for APIs.
- **Speech-to-text:** Transcribing audio.
- **Text-to-speech:** Generating spoken audio from text.
