# 🤖 RAG DevOps Assistant

![RAG](https://img.shields.io/badge/RAG-DevOps-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Ready-green)
![Kubernetes](https://img.shields.io/badge/Kubernetes-Ready-blue)

## Overview
AI-powered DevOps assistant that uses Retrieval-Augmented Generation (RAG) to answer questions from runbooks, Kubernetes documentation, incident records, and Git repositories.

## Architecture

Engineer -> FastAPI -> LangChain
                       -> Vector Store
                       -> Runbooks
                       -> Kubernetes Docs
                       -> GitHub Repositories

## Features
- Runbook search
- Incident resolution assistant
- Kubernetes troubleshooting assistant
- GitHub repository knowledge search
- CI/CD deployment
- Kubernetes deployment

## Run

```bash
docker build -t rag-devops-assistant .
docker run -p 8000:8000 rag-devops-assistant
```
