# Smart LLM Router

A cost-optimized and performance-aware AI model routing system.

## Features
- **Dynamic Classification**: Automatically determines query complexity.
- **Intelligent Routing**: Selects the best model (local via Ollama) based on complexity.
- **Cost & Latency Tracking**: Real-time monitoring of performance and estimated costs.
- **Premium Dashboard**: Glassmorphic UI for live monitoring and testing.

## Tech Stack
- **Backend**: FastAPI, SQLModel, Ollama
- **Frontend**: React (Vite), Recharts, Framer Motion, Lucide Icons

## Prerequisites
1. **Ollama**: Install from [ollama.com](https://ollama.com)
2. **Models**: Pull the following models:
   ```bash
   ollama pull tinyllama
   ollama pull phi3
   ollama pull llama3
   ```

## Setup & Running

### 1. Backend
```bash
cd backend
pip install -r requirements.txt
python main.py
```

### 2. Frontend
```bash
cd frontend
npm install
npm run dev
```

The dashboard will be available at `http://localhost:5173` and the API at `http://localhost:8000`.
