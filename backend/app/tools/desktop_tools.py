from app.tools.base import ToolResult
from app.services.desktop_agent import desktop_agent
from typing import Optional

def open_application_tool(app_name: str) -> ToolResult:
    res = desktop_agent.open_application(app_name)
    return ToolResult(res.status == "success", res.message, data=res.data, error=res.error)

def close_application_tool(app_name: str) -> ToolResult:
    res = desktop_agent.close_application(app_name)
    return ToolResult(res.status == "success", res.message, data=res.data, error=res.error)

def open_folder_tool(folder_path: Optional[str] = None) -> ToolResult:
    res = desktop_agent.open_folder(folder_path)
    return ToolResult(res.status == "success", res.message, data=res.data, error=res.error)

def open_file_tool(file_path: str) -> ToolResult:
    res = desktop_agent.open_file(file_path)
    return ToolResult(res.status == "success", res.message, data=res.data, error=res.error)

def play_media_tool(media_target: Optional[str] = None) -> ToolResult:
    res = desktop_agent.play_media(media_target)
    return ToolResult(res.status == "success", res.message, data=res.data, error=res.error)

def media_pause_tool() -> ToolResult:
    res = desktop_agent.media_pause()
    return ToolResult(res.status == "success", res.message, data=res.data, error=res.error)

def media_resume_tool() -> ToolResult:
    res = desktop_agent.media_resume()
    return ToolResult(res.status == "success", res.message, data=res.data, error=res.error)

def media_stop_tool() -> ToolResult:
    res = desktop_agent.media_stop()
    return ToolResult(res.status == "success", res.message, data=res.data, error=res.error)

def media_next_tool() -> ToolResult:
    res = desktop_agent.media_next()
    return ToolResult(res.status == "success", res.message, data=res.data, error=res.error)

def media_previous_tool() -> ToolResult:
    res = desktop_agent.media_previous()
    return ToolResult(res.status == "success", res.message, data=res.data, error=res.error)

def volume_up_tool(steps: int = 5) -> ToolResult:
    res = desktop_agent.volume_up(steps)
    return ToolResult(res.status == "success", res.message, data=res.data, error=res.error)

def volume_down_tool(steps: int = 5) -> ToolResult:
    res = desktop_agent.volume_down(steps)
    return ToolResult(res.status == "success", res.message, data=res.data, error=res.error)

def volume_mute_tool() -> ToolResult:
    res = desktop_agent.volume_mute()
    return ToolResult(res.status == "success", res.message, data=res.data, error=res.error)

def open_browser_tool(url: Optional[str] = None) -> ToolResult:
    res = desktop_agent.open_browser(url)
    return ToolResult(res.status == "success", res.message, data=res.data, error=res.error)

def search_web_tool(query: str) -> ToolResult:
    res = desktop_agent.search_web(query)
    return ToolResult(res.status == "success", res.message, data=res.data, error=res.error)

def lock_computer_tool() -> ToolResult:
    res = desktop_agent.lock_computer()
    return ToolResult(res.status == "success", res.message, data=res.data, error=res.error)

def get_system_metrics_tool() -> ToolResult:
    res = desktop_agent.get_system_metrics()
    return ToolResult(res.status == "success", res.message, data=res.data, error=res.error)
