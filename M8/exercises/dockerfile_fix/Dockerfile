FROM python:latest
WORKDIR /app
COPY . .
ENV OPENAI_API_KEY=sk-proj-9f8e7d6c5b4a39281706f5e4d3c2b1a0
RUN apt-get update && apt-get install -y gcc curl vim
RUN pip install -r requirements.txt
EXPOSE 8000
CMD uvicorn hr_assistant.app:app --host 0.0.0.0
