import os
from ninja import Router
from django.shortcuts import get_object_or_404
from pydantic import TypeAdapter
from pydantic_ai import ModelMessage, ThinkingPart
from .models import Agent, Conversation, Message
from .schemas import ChatbotMessageSchema, ChatbotResponseSchema, AgentSchema
from .services.pydantic_agent_service import AiService
from .services.embedding_service import EmbeddingService

router = Router(tags=["chatbot"])

@router.get("/agents", response=list[AgentSchema])
def list_agents(request):
    return Agent.objects.all()

@router.post("/chat", response=ChatbotResponseSchema)
def chat(request, payload: ChatbotMessageSchema):
    # Get agent
    agent = get_object_or_404(Agent, id=payload.agent_id)
    
    # Get or create conversation
    if payload.conversation_id:
        conversation = get_object_or_404(Conversation, id=payload.conversation_id, agent=agent)
        print(f"DEBUG: Using existing conversation {conversation.id}")
    else:
        conversation = Conversation.objects.create(
            agent=agent,
            user=request.user
        )
        print(f"DEBUG: Created new conversation {conversation.id}")
    
    # Initialize embedding service
    embedding_service = EmbeddingService(
        base_url=os.environ.get("OLLAMA_HOST")
    )
    
    # Generate embedding for the user's message (for searching)
    user_embedding = embedding_service.generate_embedding(
        text=payload.message,
        model="nomic-embed-text:v1.5"
)
    
    # --- RAG Strategy Update ---
    # Search for the most relevant conversation summary, excluding the current one
    similar_conversations = embedding_service.search_similar_conversations(
        query_embedding=user_embedding,
        user=request.user,
        agent=agent,
        limit=1
    )
    
    context_text = ""
    if similar_conversations:
        # Get the most similar conversation that is not the current one
        most_similar_convo = next((c for c in similar_conversations if c.id != conversation.id), None)
        if most_similar_convo:
            context_text = f"Here is a summary of a relevant past conversation:\n{most_similar_convo.summary}"
            print(f"DEBUG: Found relevant conversation {most_similar_convo.id} for RAG context")
        else:
            print(f"DEBUG: No relevant past conversation found for RAG context")
    
    # Initialize AI service
    ai_service = AiService(
        model_name=agent.model_name,
        base_url=os.environ.get("OLLAMA_BASE_URL"),
        system_prompt=agent.system_prompt,
        max_tokens=agent.max_context_tokens
    )
    
    # Debug: Check existing message history
    if conversation.short_term_memory:
        existing_messages = conversation.short_term_memory.get("messages", [])
        existing_usage = conversation.short_term_memory.get("usage", {})
        print(f"DEBUG: Existing message count: {len(existing_messages)}")
        print(f"DEBUG: Existing token usage: {existing_usage}")
    else:
        print(f"DEBUG: No existing message history")
    
    # Chat using the stored short-term memory + injected RAG context
    response = ai_service.chat_with_agent(
        message=payload.message,
        message_history=conversation.short_term_memory,
        context_text=context_text,
        user=request.user
    )

    # Debug: Check response usage
    print(f"DEBUG: Response usage - Input: {response.usage().input_tokens}, Output: {response.usage().output_tokens}, Total: {response.usage().input_tokens + response.usage().output_tokens}")
    print(f"DEBUG: Message count after response: {len(response.all_messages())}")

    # Update conversation state (Short Term Memory) - store as dict with messages and usage
    usage_dict = {
        "input_tokens": response.usage().input_tokens,
        "output_tokens": response.usage().output_tokens,
        "requests": response.usage().requests,
        "total_tokens": response.usage().input_tokens + response.usage().output_tokens
    }
    
    all_messages = response.all_messages()
    conversation.short_term_memory = {
        "messages": TypeAdapter(list[ModelMessage]).dump_python(all_messages, mode='json'),
        "usage": usage_dict
    }
    conversation.save()
    
    print(f"DEBUG: Saved {len(all_messages)} messages to conversation")
    print(f"DEBUG: Total tokens in conversation: {usage_dict['total_tokens']} / {agent.max_context_tokens}")
    print(f"DEBUG: Token usage: {(usage_dict['total_tokens'] / agent.max_context_tokens) * 100:.1f}%")

    # Extract reasoning if present
    reasoning = None
    for part in response.all_messages()[-1].parts:
        if isinstance(part, ThinkingPart):
            reasoning = part.content
            break
    
    # Generate embedding for the COMPLETE exchange (user + AI response)
    exchange_text = f"User: {payload.message}\nAssistant: {response.output}"
    exchange_embedding = embedding_service.generate_embedding(
        text=exchange_text,
        model="nomic-embed-text:v1.5"
    )
    
    # Save message to database (Long Term Memory / Logs)
    Message.objects.create(
        conversation=conversation,
        user_prompt=payload.message,
        ai_response=response.output,
        ai_reasoning=reasoning,
        timestamp=response.timestamp(),
        embedding=exchange_embedding
    )

    conversation.mark_for_summarization()

    return ChatbotResponseSchema(
        response=response.output,
        agent_id=agent.id,
        conversation_id=conversation.id
    )