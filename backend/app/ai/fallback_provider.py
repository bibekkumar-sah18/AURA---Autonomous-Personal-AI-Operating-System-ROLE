import re
from typing import List, Dict, Any, Optional
from app.ai.base import BaseAIProvider

class FallbackAIProvider(BaseAIProvider):
    """
    Offline/Smart Rule-based AI Provider.
    Executes intent parsing, memory extraction, RAG context analysis, multi-step task generation,
    and tool selection autonomously without requiring external paid API keys.
    """

    def generate_chat_response(
        self,
        messages: List[Dict[str, str]],
        context: Optional[str] = None,
        memories: Optional[List[Dict[str, Any]]] = None,
        available_tools: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        user_message = messages[-1]["content"] if messages else ""
        msg_lower = user_message.lower().strip()
        
        # --- 0. Wake Call / Greeting: "Hey Notty" ---
        # When called just by wake name (e.g. "Hey Notty", "Notty", "Hey Naughty"), respond "Yes boss" without opening any files/apps
        if re.match(r"^(hey\s+|hello\s+|hi\s+|yo\s+)?(notty|naughty)[\s!.,?]*$", msg_lower):
            return {
                "reply": "Yes boss",
                "tool_calls": [],
                "intent": "wake_greeting"
            }

        # Strip wake words (Hey Notty, Notty, Hey AURA, AURA) from command
        msg_clean = re.sub(r"^(hey\s+|hello\s+|hi\s+|yo\s+)?(notty|naughty|aura)[\s,:]*", "", msg_lower).strip()
        msg_clean = msg_clean.rstrip(".!?:")

        # If after stripping wake word, nothing remains or just greeting
        if msg_clean in ["", "hello", "hi", "hey"]:
            return {
                "reply": "Yes boss",
                "tool_calls": [],
                "intent": "wake_greeting"
            }

        tool_calls = []
        intent = "chat"
        reply = ""

        # --- 1. High-Risk Destructive Operations (Demo 6) ---
        if any(kw in msg_clean for kw in ["delete file", "delete this file", "remove file"]):
            intent = "tool_exec"
            filename = "important_project.docx"
            match = re.search(r"delete file\s+([\w\.\-_]+)", msg_clean)
            if match:
                filename = match.group(1)
            
            tool_calls.append({
                "tool_name": "delete_file",
                "args": {"filepath": filename}
            })
            reply = f"Requesting security confirmation to delete file '{filename}'."

        # --- 2. Files and Folders Launch (Demo 2 & 3: Project Folder, PyroAlert Report) ---
        elif any(kw in msg_clean for kw in ["open my pyroalert report", "show my pyroalert report", "open pyroalert report", "open my report", "open report", "open presentation", "show presentation"]):
            intent = "tool_exec"
            target_file = "pyroalert_report.txt"
            tool_calls.append({"tool_name": "open_file", "args": {"file_path": target_file}})
            reply = f"Opening {target_file} in default viewer..."

        elif any(kw in msg_clean for kw in ["open my project folder", "open project folder", "open pyroalert folder", "open folder"]):
            intent = "tool_exec"
            folder = "PyroAlert" if "pyroalert" in msg_clean else "project"
            tool_calls.append({"tool_name": "open_folder", "args": {"folder_path": folder}})
            reply = f"Opening {folder} directory in Windows File Explorer..."

        # --- 3. Applications Control (Demo 1 & 8: Chrome, VS Code, Spotify) ---
        elif any(kw in msg_clean for kw in ["open chrome", "launch chrome", "start chrome", "google chrome"]):
            intent = "tool_exec"
            tool_calls.append({"tool_name": "open_application", "args": {"app_name": "Chrome"}})
            reply = "Opening Google Chrome..."

        elif any(kw in msg_clean for kw in ["open vs code", "open vscode", "open visual studio code", "launch vs code", "open code"]):
            intent = "tool_exec"
            tool_calls.append({"tool_name": "open_application", "args": {"app_name": "VS Code"}})
            reply = "Opening Visual Studio Code in current project workspace..."

        elif any(kw in msg_clean for kw in ["open spotify", "launch spotify"]):
            intent = "tool_exec"
            tool_calls.append({"tool_name": "open_application", "args": {"app_name": "Spotify"}})
            reply = "Opening Spotify..."

        elif any(kw in msg_clean for kw in ["open notepad"]):
            intent = "tool_exec"
            tool_calls.append({"tool_name": "open_application", "args": {"app_name": "Notepad"}})
            reply = "Opening Notepad..."

        elif any(kw in msg_clean for kw in ["open calculator", "open calc"]):
            intent = "tool_exec"
            tool_calls.append({"tool_name": "open_application", "args": {"app_name": "Calculator"}})
            reply = "Opening Calculator..."

        # --- 4. Media & Volume Controls (Demos 4, 5, 6, 7 & Media Intelligence) ---
        elif any(kw in msg_clean for kw in ["play my project video", "play project video", "play video", "play my music", "play music", "play believer", "play song", "play "]):
            intent = "tool_exec"
            target_media = "project video" if "video" in msg_clean else ("Believer" if "believer" in msg_clean else "my music")
            m = re.search(r"play\s+(.+)", msg_clean)
            if m:
                target_media = m.group(1).strip()

            tool_calls.append({
                "tool_name": "play_media",
                "args": {"media_target": target_media}
            })
            reply = f"Starting media playback for '{target_media}'..."

        elif msg_clean in ["pause", "pause playback", "pause music", "pause video", "stop music", "pause audio"]:
            intent = "tool_exec"
            tool_calls.append({"tool_name": "media_pause", "args": {}})
            reply = "Pausing media playback."

        elif msg_clean in ["resume", "resume playback", "resume music", "resume video", "continue playing", "unpause", "resume audio"]:
            intent = "tool_exec"
            tool_calls.append({"tool_name": "media_resume", "args": {}})
            reply = "Resuming media playback."

        elif any(kw in msg_clean for kw in ["increase the volume", "volume up", "turn the volume up", "louder", "raise volume"]):
            intent = "tool_exec"
            tool_calls.append({"tool_name": "volume_up", "args": {"steps": 5}})
            reply = "Increasing master system volume."

        elif any(kw in msg_clean for kw in ["decrease the volume", "volume down", "turn the volume down", "lower volume", "softer"]):
            intent = "tool_exec"
            tool_calls.append({"tool_name": "volume_down", "args": {"steps": 5}})
            reply = "Decreasing master system volume."

        elif any(kw in msg_clean for kw in ["mute", "unmute", "toggle mute"]):
            intent = "tool_exec"
            tool_calls.append({"tool_name": "volume_mute", "args": {}})
            reply = "Toggling master audio mute."

        elif any(kw in msg_clean for kw in ["next track", "next song", "skip song"]):
            intent = "tool_exec"
            tool_calls.append({"tool_name": "media_next", "args": {}})
            reply = "Skipping to next track."

        elif any(kw in msg_clean for kw in ["previous track", "previous song", "last song"]):
            intent = "tool_exec"
            tool_calls.append({"tool_name": "media_previous", "args": {}})
            reply = "Returning to previous track."

        # --- 5. Browser & Web Search ---
        elif any(kw in msg_clean for kw in ["open youtube", "go to youtube"]):
            intent = "tool_exec"
            tool_calls.append({"tool_name": "open_browser", "args": {"url": "https://youtube.com"}})
            reply = "Opening YouTube in your web browser."

        elif any(kw in msg_clean for kw in ["search for", "search the web for", "google "]):
            intent = "tool_exec"
            q = re.sub(r"^(search\s+for|search\s+the\s+web\s+for|google)\s*", "", msg_clean).strip()
            tool_calls.append({"tool_name": "search_web", "args": {"query": q or "Transformer architecture"}})
            reply = f"Searching the web for '{q}'..."

        # --- 6. System Controls (Demo 9: Lock Computer) ---
        elif any(kw in msg_clean for kw in ["lock my computer", "lock computer", "lock pc", "lock workstation"]):
            intent = "tool_exec"
            tool_calls.append({"tool_name": "lock_computer", "args": {}})
            reply = "Requesting authorization to lock your computer workstation."

        elif any(kw in msg_clean for kw in ["cpu usage", "ram usage", "battery status", "system metrics", "system health"]):
            intent = "tool_exec"
            tool_calls.append({"tool_name": "get_system_metrics", "args": {}})
            reply = "Retrieving real-time system metrics..."

        # --- 7. Multi-Step Task Planning (Demo 3) ---
        elif any(kw in msg_clean for kw in ["presentation points", "create points", "analyze report", "multi-step", "create task"]):
            intent = "task_plan"
            reply = "I have initiated an autonomous multi-step task to analyze your document and generate five key presentation points."
            tool_calls.append({
                "tool_name": "create_task",
                "args": {
                    "title": "Generate 5 Presentation Points",
                    "description": f"Analyze document context and extract presentation slides: {user_message}"
                }
            })

        # --- 8. Reminders (Demo 4) ---
        elif any(kw in msg_clean for kw in ["remind me", "reminder", "schedule a reminder"]):
            intent = "reminder"
            due = "tomorrow at 9 AM"
            title = re.sub(r"remind\s+me(\s+tomorrow\s+at\s+\d+\s*(am|pm)?)?\s*(to)?", "", msg_clean, flags=re.IGNORECASE).strip() or "Submit project report"
            
            tool_calls.append({
                "tool_name": "create_reminder",
                "args": {
                    "title": title,
                    "due_time": due
                }
            })
            reply = f"I have scheduled a reminder: '{title}' for {due}."

        # --- 9. RAG Document Information Queries (Demo 2) ---
        elif context and any(kw in msg_clean for kw in ["problem statement", "report", "document", "what is", "according to", "summary", "analyze", "explain"]):
            intent = "rag_query"
            reply = f"Based on your uploaded document:\n\n{context}"

        # --- 10. Memory Queries (Demo 1) ---
        elif any(kw in msg_clean for kw in ["current project", "what is my project", "remember", "what is my name", "my preferences"]):
            intent = "memory_query"
            if memories:
                matched_mems = [f"• {m['key'].replace('_', ' ').title()}: {m['value']}" for m in memories]
                reply = f"Here is what I remember about your request:\n\n" + "\n".join(matched_mems)
            else:
                reply = "I checked your personal memory, but no relevant memories have been recorded yet."

        # Default conversational response
        else:
            if context:
                reply = f"I analyzed your request against your document context:\n\n{context}"
            elif memories:
                reply = f"Hello! I am AURA. Based on your memory, your current active project is '{memories[0].get('value', 'AURA System')}'. How can I help you control your computer today?"
            else:
                reply = f"Yes boss, how can I assist you with your computer today?"

        return {
            "reply": reply,
            "tool_calls": tool_calls,
            "intent": intent
        }
