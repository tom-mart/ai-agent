from ninja import Schema
from typing import Optional

class ChatbotMessageSchema(Schema):
    message: str
    agent_id: int
    conversation_id: Optional[int] = None

class ChatbotResponseSchema(Schema):
    response: str
    agent_id: int
    conversation_id: int

class AgentSchema(Schema):
    id: int
    name: str
    model_name: str
    system_prompt: str