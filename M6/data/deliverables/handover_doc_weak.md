# Handover Document

## Architecture
The application is a RAG pipeline built on FastAPI with a hybrid retriever (BM25 + dense embeddings, fused with reciprocal rank fusion, k=60) and a cross-encoder reranker (bge-reranker-v2-m3). Chunks are stored in pgvector with an HNSW index (m=16, ef_construction=64). The LLM is called through an abstraction layer supporting multiple providers with exponential backoff retry logic. Async ingestion uses a worker queue.

## Setup
Clone the repo, create a virtualenv, install requirements, set the environment variables (see .env.example), run the migrations with alembic, start the worker, then start uvicorn with 4 workers behind nginx. Configure the systemd units and certbot.

## Evaluation
We used DeepEval with faithfulness, answer relevancy, contextual precision and contextual recall. Average score 0.87.

## Notes
Everything works well. Contact me if there are problems.
