from django.contrib import admin

from .models import Agent, Conversation, Message

admin.site.register(Agent)
admin.site.register(Conversation)
admin.site.register(Message)