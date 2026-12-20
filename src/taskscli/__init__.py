"""taskscli — пакет для фильтрации, анализа и конвейерной обработки задач."""

from .analyzers import TaskBoard
from .pipeline import TaskPipeline

__version__ = "1.0.0"
__all__ = ["TaskBoard", "TaskPipeline", "__version__"]
