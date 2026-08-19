import os
from pathlib import Path
from typing import Dict, Any, Callable
from app.core.config import settings

class ToolResult:
    def __init__(self, success: bool, output: str, data: Any = None, error: str = None):
        self.success = success
        self.output = output
        self.data = data
        self.error = error

    def to_dict(self):
        return {
            "success": self.success,
            "output": self.output,
            "data": self.data,
            "error": self.error
        }

def sanitize_and_resolve_path(rel_path: str) -> Path:
    """
    Path Traversal Protection:
    Ensures that any file path accessed by tools remains strictly inside the sandbox directory.
    """
    sandbox = Path(settings.SANDBOX_DIR).resolve()
    target = (sandbox / rel_path).resolve()
    
    if not str(target).startswith(str(sandbox)):
        raise ValueError(f"Security Alert: Path traversal attempt detected outside sandbox directory: '{rel_path}'")
    
    return target
