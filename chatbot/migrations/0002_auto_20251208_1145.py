from django.db import migrations

def create_default_agents(apps, schema_editor):
    Agent = apps.get_model('chatbot', 'Agent')
    
    # Agent 1: General Assistant
    Agent.objects.create(
        name="General Assistant",
        model_name="gemma3-32k",
        system_prompt="You are a helpful AI assistant. Answer questions clearly and concisely.",
        max_context_tokens=32768
    )

def remove_default_agents(apps, schema_editor):
    # Optional: Logic to reverse the migration
    Agent = apps.get_model('chatbot', 'Agent')
    Agent.objects.filter(name__in=["General Assistant", "Code Helper"]).delete()

class Migration(migrations.Migration):

    dependencies = [
        ('chatbot', '0001_initial'), # Ensure this matches your previous migration file name
    ]

    operations = [
        migrations.RunPython(create_default_agents, remove_default_agents),
    ]