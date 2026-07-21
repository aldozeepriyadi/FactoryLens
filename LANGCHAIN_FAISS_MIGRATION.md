# LangChain + FAISS migration

This release replaces the local hashing retriever with:

- `CharacterTextSplitter` for chunking
- LangChain `Document` objects with preserved source metadata
- `GoogleGenerativeAIEmbeddings` using `gemini-embedding-2`
- `IndexFlatL2` through LangChain's `FAISS` vector store
- `InMemoryDocstore` rebuilt from SQLite chunks for each incident query
- persistent SQLite chat history and memory-aware follow-up retrieval

## Migration

The previous release stored 384-dimensional hashing vectors. This version detects incompatible dimensions and re-indexes evidence automatically on the first investigation request. You can also rebuild explicitly:

```powershell
cd backend
python -m app.seed --reset
```

## Runtime persistence

- SQLite remains the system of record for evidence, chunks, embeddings, metadata, and conversation messages.
- FAISS is the in-memory similarity-search layer constructed from the current incident's SQLite vectors.
- Refreshing the React page reloads chat history from `conversation_messages`.


## Offline fallback added

When `GEMINI_API_KEY` is empty, the application now uses deterministic 512-dimensional local embeddings. This dimension intentionally differs from the legacy 384-dimensional vectors, allowing the chat route to detect and re-index older evidence automatically. Gemini remains the preferred provider when configured.
