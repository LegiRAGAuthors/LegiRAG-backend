from .login import router as user_router
from .chats import router as chat_router
from .reminder import router as reminder_router
from .suggestReport import router as suggestReport_router
from .knowledge import router as knowledge_router
from .upload import router as upload_router
# from .RagApi import router as rag_router
__all__ = ["user_router","chat_router","reminder_router","suggestReport_router","knowledge_router","upload_router"]