# AI Copilot Microservice
# Provides intelligent chat, vector RAG, semantic search, and suggestion capabilities

__version__ = "1.0.0"

default_app_config = 'ai_copilot.apps.AiCopilotConfig'

# Import views for easy access
from .views_simple import SimpleCopilotView, SimpleCopilotExportView, SimpleCopilotHealthView

__all__ = [
    'SimpleCopilotView',
    'SimpleCopilotExportView', 
    'SimpleCopilotHealthView'
]
