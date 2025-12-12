# AI Agent with Django, Ollama & Pydantic AI 🤖

A step-by-step project to build a sophisticated AI agent using Django, Django Ninja, Pydantic AI, and Ollama. This project demonstrates advanced concepts like long-term and short-term memory, Retrieval-Augmented Generation (RAG), and tool usage.

## 🚀 Features
- **Django & Django Ninja**: Solid backend foundation with fast, type-hinted APIs.
- **Pydantic AI & Ollama**: Integration with local Large Language Models (LLMs) for full data privacy and control.
- **Advanced Memory System**:
    - **Short-Term Memory**: Manages conversation history within the context window, with automatic pruning.
    - **Long-Term Memory**:
        - **Semantic Search**: Stores and retrieves individual messages using `pgvector` for contextual lookups.
        - **Conversation Summarization**: Asynchronous jobs summarize conversations, creating a compressed long-term memory.
- **Retrieval-Augmented Generation (RAG)**: Injects relevant summaries from past conversations into the agent's context, providing it with long-term recall.
- **Tool Integration**: The agent can use tools to interact with other parts of the application (e.g., the `fitness` app to record and retrieve user data).
- **JWT Authentication**: Secure API endpoints using JSON Web Tokens.
- **Asynchronous Tasks**: Management commands for testing the agent and summarizing conversations.

## 🧰 Technologies
- Python 3.12
- Django 5.x
- Django Ninja & Ninja-Extra
- Pydantic AI
- Ollama (local LLM)
- PostgreSQL with `pgvector` extension

## 📦 Folder Structure
```
src/
├── chatbot/              # Core AI agent logic
│   ├── api.py            # Chat API endpoints
│   ├── models.py         # Agent, Conversation, Message models
│   ├── services/         # AI, embedding, and other services
│   ├── management/       # Custom Django commands (summarize, test)
│   └── schemas.py        # Request/response validation
├── fitness/              # Example app for tool integration
│   └── models.py         # WeightMeasurement model
├── core/                 # Project configuration
│   ├── settings.py       # Django settings
│   └── urls.py           # URL routing
├── .env/                 # Virtual environment
├── manage.py             # Django management commands
└── requirements.txt      # Project dependencies
```

## 🧪 Getting Started

1.  **Clone the repository**
    ```bash
    git clone https://github.com/your-username/ai-agent.git
    cd ai-agent/backend/src
    ```

2.  **Set up environment**
    ```bash
    # Create virtual environment
    python -m venv .env
    source .env/bin/activate

    # Install dependencies
    pip install -r requirements.txt
    ```

3.  **Configure PostgreSQL**
    - Ensure you have PostgreSQL installed with the `pgvector` extension.
    - Create a database and user.
    - Enable the extension: `CREATE EXTENSION IF NOT EXISTS vector;`

4.  **Configure secrets**
    - Create a `.env` file in the `src/` directory or set environment variables for your database connection and `OLLAMA_HOST`. See `vault/activate` for required variables.

5.  **Run migrations**
    ```bash
    python manage.py migrate
    ```

6.  **Create admin user**
    ```bash
    python manage.py createsuperuser
    ```

7.  **Start development server**
    ```bash
    python manage.py runserver
    ```

8.  **Explore API docs**
    - Visit `http://localhost:8000/api/docs` to see the available endpoints.

## 📚 Article Series
This project is accompanied by a Medium article series:
1.  [Part 1: Project Setup](https://medium.com/@tom.mart/build-self-hosted-ai-agent-with-ollama-pydantic-ai-and-django-ninja-53c6b3f14a1d) - Initial configuration
2. [Part 2: Memory](https://medium.com/@tom.mart/build-self-hosted-ai-agent-with-ollama-pydantic-ai-and-django-ninja-65214a3afb35) - Memory Layer
3.  [Part 3: Coming Soon]

## 📄 License
This project is for educational purposes only. Use it as a foundation for your own AI applications.