# AI Agent with Django, Ollama & Pydantic AI 🤖

A step-by-step project to build a basic AI agent using Django, Django Ninja, Pydantic AI, and Ollama. Follow the series to learn how to create conversational agents with local LLMs.

## 🚀 Features
- Django project with Django Ninja for API development
- Pydantic AI integration for context management
- Ollama backend for local LLM execution
- JWT authentication for secure endpoints
- Example tool integration for AI interactions
- Production-ready environment setup

## 🧰 Technologies
- Python 3.12
- Django 4.x
- Django Ninja
- Pydantic AI
- Ollama (local LLM)
- PostgreSQL (or SQLite for dev)

## 📦 Folder Structure
```
src/
├── chatbot/              # Core AI agent logic
│   ├── models.py         # Database models
│   ├── views.py          # API endpoints
│   ├── schemas.py        # Request/response validation
│   ├── tests.py          # Unit tests
│   └── migrations/       # Database migrations
├── core/                 # Project configuration
│   ├── settings.py       # Django settings
│   ├── urls.py           # URL routing
│   └── wsgi.py           # WSGI configuration
├── .env/                 # Environment variables
├── manage.py             # Django management commands
├── requirements.txt      # Production dependencies
└── requirements_freeze.txt # Frozen dependency list
```

## 🧪 Getting Started

1. **Clone the repository**
```bash
git clone https://github.com/your-username/ai-agent.git
cd ai-agent/backend/src
```

2. **Set up environment**
```bash
# Create virtual environment
python -m venv .env
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

3. **Configure secrets**
- Set environment variables in `.env/` directory
- Ensure `.gitignore` excludes sensitive files

4. **Run migrations**
```bash
python manage.py migrate
```

5. **Create admin user**
```bash
python manage.py createsuperuser
```

6. **Start development server**
```bash
python manage.py runserver
```

7. **Explore API docs**
- Visit `http://localhost:8000/api/docs`

## 📚 Article Series
This project is accompanied by a Medium article series:
1. [Part 1: Project Setup](https://medium.com/@tom.mart/build-self-hosted-ai-agent-with-ollama-pydantic-ai-and-django-ninja-53c6b3f14a1d) - Initial configuration
2. [Part 2: Coming Soon] - Memory management for AI agents

## 📄 License
This project is for educational purposes only. Use it as a foundation for your own AI applications.

## 🚀 Next Steps
Follow the series to learn how to:
- Implement memory systems for conversational agents
- Add custom tools for AI interactions
- Deploy to production with security best practices