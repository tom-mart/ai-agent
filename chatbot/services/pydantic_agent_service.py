from pydantic_ai import Agent, RunContext
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.ollama import OllamaProvider
from pydantic_ai.messages import ModelMessage
from pydantic import TypeAdapter
from typing import Optional
from datetime import datetime, date

# Add AgentDeps class definition
class AgentDeps:
    def __init__(self, max_tokens: int, current_tokens: int, user=None):
        self.max_tokens = max_tokens
        self.current_tokens = current_tokens
        self.user = user

def pruning_processor(ctx: RunContext[AgentDeps], messages: list[ModelMessage]) -> list[ModelMessage]:
    # Prunes short-term memory if token usage is too high.
    max_tokens = ctx.deps.max_tokens
    current_tokens = ctx.deps.current_tokens
    
    threshold = max_tokens * 0.5
    percentage = (current_tokens / max_tokens) * 100
    
    print(f"DEBUG PRUNING: Current tokens: {current_tokens}/{max_tokens} ({percentage:.1f}%)")
    print(f"DEBUG PRUNING: Threshold: {threshold} (50%)")
    print(f"DEBUG PRUNING: Message count: {len(messages)}")
    
    if current_tokens > threshold:
        keep_count = max(2, int(len(messages) * 0.2))
        print(f"⚠️ PRUNING TRIGGERED! Keeping last {keep_count} of {len(messages)} messages.")
        return messages[-keep_count:]
    else:
        print(f"✓ No pruning needed (under threshold)")
        
    return messages

class AiService:
    def __init__(self, model_name: str, base_url: str, system_prompt: str = "", max_tokens: int = 32768):
        self.model_name = model_name
        self.max_tokens = max_tokens
        self.ollama_model = OpenAIChatModel(
            model_name=model_name,
            provider=OllamaProvider(base_url=base_url),
        )
        
        self.agent = Agent(
            self.ollama_model, 
            system_prompt=system_prompt,
            deps_type=AgentDeps,
            history_processors=[pruning_processor]
        )
        # Register fitness tools
        self._register_fitness_tools()
    
    def _register_fitness_tools(self):
        @self.agent.tool
        def record_weight(ctx: RunContext[AgentDeps], weight: float, measured_at: str) -> str:
            """
            Record a weight measurement for the user.
            
            Args:
                weight: Weight in kilograms (e.g., 75.5)
                measured_at: Date of measurement in YYYY-MM-DD format (e.g., "2025-12-12")
            """
            from fitness.models import WeightMeasurement
            
            try:
                measurement_date = datetime.strptime(measured_at, "%Y-%m-%d").date()
                measurement = WeightMeasurement.objects.create(
                    user=ctx.deps.user,
                    weight=weight,
                    measured_at=measurement_date
                )
                return f"Successfully recorded weight of {weight}kg on {measured_at}"
            except Exception as e:
                return f"Error recording weight: {str(e)}"
        
        @self.agent.tool
        def get_weight_history(
            ctx: RunContext[AgentDeps], 
            from_date: Optional[str] = None, 
            to_date: Optional[str] = None, 
            last_n: Optional[int] = None
        ) -> str:
            """
            Retrieve weight measurement history for the user.
            
            Args:
                from_date: Start date in YYYY-MM-DD format (optional)
                to_date: End date in YYYY-MM-DD format (optional)
                last_n: Number of most recent measurements to retrieve (optional)
            """
            from fitness.models import WeightMeasurement
            
            try:
                queryset = WeightMeasurement.objects.filter(user=ctx.deps.user)
                
                if from_date:
                    queryset = queryset.filter(measured_at__gte=datetime.strptime(from_date, "%Y-%m-%d").date())
                
                if to_date:
                    queryset = queryset.filter(measured_at__lte=datetime.strptime(to_date, "%Y-%m-%d").date())
                
                if last_n:
                    queryset = queryset[:last_n]
                
                measurements = list(queryset)
                
                if not measurements:
                    return "No weight measurements found for the specified criteria."
                
                result = "Weight measurements:\n"
                for m in measurements:
                    result += f"- {m.measured_at}: {m.weight}kg\n"
                
                return result
            except Exception as e:
                return f"Error retrieving weight history: {str(e)}"


    def chat_with_agent(self, message: str, message_history: dict = None, context_text: str = None, user=None):
        print(f"Chatting with agent. Message: {message}")

        if message_history is None:
            message_history = {"messages": [], "usage": {}}
        
        # Extract messages and usage from message_history dict
        messages_data = message_history.get("messages", [])
        usage = message_history.get("usage", {})
        current_tokens = usage.get("total_tokens", 0)
        
        # Deserialize messages from dict to ModelMessage objects
        if messages_data:
            messages = TypeAdapter(list[ModelMessage]).validate_python(messages_data)
            print(f"DEBUG: Loaded {len(messages)} messages from history")
            print(f"DEBUG: Message types: {[msg.kind for msg in messages]}")
        else:
            messages = []
            print(f"DEBUG: No message history found, starting fresh conversation")
        
        # Create deps with current token usage and user
        deps = AgentDeps(max_tokens=self.max_tokens, current_tokens=current_tokens, user=user)
        
        if context_text:
            message = f"Context:\n{context_text}\n\nUser Message:{message}"

        response = self.agent.run_sync(
            message, 
            message_history=messages,
            deps=deps,
        )
        
        print(f"Agent usage: {response.usage()}")
        print(f"Total messages after run: {len(response.all_messages())}")
        
        return response