import os
import shutil
from pathlib import Path
from typing import Dict, Any, List
from app.tools.base import ToolResult, sanitize_and_resolve_path
from app.core.config import settings

def list_files(directory: str = "") -> ToolResult:
    try:
        target_dir = sanitize_and_resolve_path(directory)
        if not target_dir.exists() or not target_dir.is_dir():
            return ToolResult(False, f"Directory '{directory}' does not exist.", error="DirectoryNotFound")
        
        items = []
        for item in target_dir.iterdir():
            items.append({
                "name": item.name,
                "is_directory": item.is_dir(),
                "size_bytes": item.stat().st_size if item.is_file() else None,
                "relative_path": str(item.relative_to(Path(settings.SANDBOX_DIR).resolve()))
            })
        
        return ToolResult(True, f"Found {len(items)} items in sandbox directory '{directory or '/'}'", data=items)
    except Exception as e:
        return ToolResult(False, f"Failed to list files: {str(e)}", error=str(e))

def search_files(query: str, directory: str = "") -> ToolResult:
    try:
        target_dir = sanitize_and_resolve_path(directory)
        matches = []
        
        for root, dirs, files in os.walk(target_dir):
            for file in files:
                if query.lower() in file.lower():
                    full_p = Path(root) / file
                    rel_p = str(full_p.relative_to(Path(settings.SANDBOX_DIR).resolve()))
                    matches.append(rel_p)
                    
        return ToolResult(True, f"Search found {len(matches)} matching file(s) for '{query}'", data=matches)
    except Exception as e:
        return ToolResult(False, f"Failed to search files: {str(e)}", error=str(e))

def read_file(filepath: str) -> ToolResult:
    try:
        target_file = sanitize_and_resolve_path(filepath)
        if not target_file.exists() or not target_file.is_file():
            return ToolResult(False, f"File '{filepath}' not found.", error="FileNotFound")
        
        content = target_file.read_text(encoding="utf-8")
        return ToolResult(True, f"Successfully read file '{filepath}'", data={"filepath": filepath, "content": content})
    except Exception as e:
        return ToolResult(False, f"Failed to read file: {str(e)}", error=str(e))

def create_file(filepath: str, content: str = "") -> ToolResult:
    try:
        target_file = sanitize_and_resolve_path(filepath)
        target_file.parent.mkdir(parents=True, exist_ok=True)
        target_file.write_text(content, encoding="utf-8")
        return ToolResult(True, f"Successfully created file '{filepath}'", data={"filepath": filepath, "size": len(content)})
    except Exception as e:
        return ToolResult(False, f"Failed to create file: {str(e)}", error=str(e))

def rename_file(old_path: str, new_path: str) -> ToolResult:
    try:
        source = sanitize_and_resolve_path(old_path)
        dest = sanitize_and_resolve_path(new_path)
        
        if not source.exists():
            return ToolResult(False, f"Source file '{old_path}' does not exist.", error="FileNotFound")
        
        dest.parent.mkdir(parents=True, exist_ok=True)
        source.rename(dest)
        return ToolResult(True, f"Successfully renamed '{old_path}' to '{new_path}'", data={"old": old_path, "new": new_path})
    except Exception as e:
        return ToolResult(False, f"Failed to rename file: {str(e)}", error=str(e))

def delete_file(filepath: str) -> ToolResult:
    """CRITICAL RISK TOOL - Requires explicit confirmation."""
    try:
        target = sanitize_and_resolve_path(filepath)
        if not target.exists():
            return ToolResult(False, f"File or directory '{filepath}' does not exist.", error="NotFound")
        
        if target.is_dir():
            shutil.rmtree(target)
        else:
            target.unlink()
            
        return ToolResult(True, f"Deleted '{filepath}' from sandbox.", data={"filepath": filepath})
    except Exception as e:
        return ToolResult(False, f"Failed to delete file: {str(e)}", error=str(e))
