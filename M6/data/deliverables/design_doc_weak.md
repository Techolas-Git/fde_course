# Travel Guide Design

## Overview
We will build a state-of-the-art AI travel assistant using Retrieval-Augmented Generation (RAG). It will use a large language model, a vector database and embeddings to give travellers the best possible answers about the city. The system will be scalable, robust and production-ready.

## Technology stack
- Python 3.12, FastAPI, LangChain
- Qdrant vector database (cloud)
- OpenAI embeddings (text-embedding-3-large, 3072 dimensions)
- GPT model for answers
- React front end with Tailwind CSS
- Docker, GitHub Actions, Kubernetes for scaling

## Data
We will scrape all the travel websites we can find about the city, including TripAdvisor reviews, blogs and the tourism site, and store everything in the vector database.

## Retrieval
We use chunk size 512 with overlap 50 because this is the standard best practice. We use vector search with cosine similarity and top_k = 10. We may add reranking later if needed.

## Evaluation
We will test the bot thoroughly and make sure the answers are good. Users will be able to give thumbs up or down.

## Timeline
Week 1: set-up. Week 2: build. Week 3: testing. Week 4: launch.

## Future work
Bookings, payments, a mobile app, voice, image recognition of monuments, personalised recommendations with machine learning, and support for 22 Indian languages.
