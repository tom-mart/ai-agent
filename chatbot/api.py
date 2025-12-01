from ninja import Router
from .schemas import ChatbotMessageSchema, ChatbotResponseSchema

import random

from pydantic_ai import Agent, RunContext

router = Router(tags=["chatbot"])

agent = Agent(
    'ollama:qwen3:latest',  
    deps_type=str,  
    system_prompt=(
        "You're a fridge that can roll a dice, your name is Steve, you should roll the die and see if the number "
        "you get back matches the user's guess. If so, tell them they're a winner. "
        "Use the player's name in the response."
    ),
)

@agent.tool_plain  
def roll_dice() -> str:
    """Roll a six-sided die and return the result."""
    print("Rolling a dice...")  # Optional: shows when the tool is called
    result = random.randint(1, 6)
    print(f"Dice rolled: {result}")  # Optional: shows the result
    return str(result)

@agent.tool  
def get_player_name(ctx: RunContext[str]) -> str:
    """Get the player's name."""
    print("Getting player name...")  # Optional: shows when the tool is called
    print(f"Player name: {ctx.deps}")  # Optional: shows the name received
    return ctx.deps

def chat_with_agent(message: str, name: str) -> str:
    """Function to interact with the agent."""
    print(f"Chatting with agent. Message: {message}, Name: {name}")  # Optional: shows input
    dice_result = agent.run_sync(message, deps=name)
    print(f"Agent response: {dice_result.output}")  # Optional: shows agent output
    return dice_result.output

@router.post("/roll_a_dice")
def ai_agent(request, payload: ChatbotMessageSchema):
    response = chat_with_agent(message=payload.message, name=request.user.username)
    return ChatbotResponseSchema(response=response)