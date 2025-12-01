from ninja import Schema

class ChatbotMessageSchema(Schema):
    message: str
    name: str

class ChatbotResponseSchema(Schema):
    response: str