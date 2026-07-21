# Fix notes — `/api/chat` evidence 422

## Root cause

The request payload from the React client was valid. The backend itself returned HTTP 422 when `retrieve_chunks()` found no searchable chunks for the selected incident. In the original project, evidence ingestion required Gemini embeddings. If `GEMINI_API_KEY` was missing, invalid, or the embedding request failed, `process_evidence()` stored the evidence row with `status="failed"`; the chat route then replaced that useful processing error with the generic message:

```json
{"detail":"No processed evidence is available for this incident"}
```

The old route also saved the user's question before retrieval succeeded, leaving one-sided failed messages in chat history.

## Changes

- Added deterministic 512-dimensional local embeddings as an offline fallback.
- Added automatic fallback when a configured Gemini embedding call fails.
- Added automatic one-time re-indexing when stored vector dimensions differ from the active provider.
- Included asset-level evidence (`incident_id = null`) when investigating an incident for the same asset.
- Re-indexed failed/unindexed evidence automatically before returning an error.
- Changed missing-evidence response to actionable HTTP 409.
- Preserved detailed evidence processing errors for HTTP 422.
- Changed embedding configuration failures to HTTP 503.
- Saved chat messages only after evidence retrieval succeeds.
- Added graceful local retrieval when Gemini answer generation is unavailable.
- Displayed backend `detail` messages in the React UI.
- Displayed evidence `error_message` in the evidence table/uploader.

## Run after replacing the project

```powershell
cd backend
Copy-Item .env.example .env   # only if .env does not exist
python -m app.seed --reset
uvicorn app.main:app --reload --port 8000
```

Gemini is optional for text/PDF/CSV retrieval. Add a valid key for richer synthesis and image/audio understanding.
