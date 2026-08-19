import time
import threading
import logging
from typing import Optional, Dict, Any, List

from app.notty.state import notty_state, NottyState
from app.notty.config import notty_config
from app.notty.pipeline.wake_word import LocalWakeWordProvider
from app.notty.pipeline.stt import StandardSpeechToTextProvider
from app.notty.pipeline.tts import WindowsSapiTTSProvider
from app.notty.security.action_validator import ActionValidator, AllowedAction
from app.notty.system.mic_tester import MicrophoneTester
from app.services.desktop_agent import desktop_agent
from app.ai.provider_factory import get_ai_provider

logger = logging.getLogger("notty")

class NottyAgentCore:
    """
    Main Background Desktop Agent Orchestrator for NOTTY.
    Manages continuous lifecycle, wake-word triggering, voice conversation,
    security allowlist validation, and desktop action execution.
    """

    def __init__(
        self,
        wake_word_provider: Optional[LocalWakeWordProvider] = None,
        stt_provider: Optional[StandardSpeechToTextProvider] = None,
        tts_provider: Optional[WindowsSapiTTSProvider] = None
    ):
        self.wake_word_provider = wake_word_provider or LocalWakeWordProvider()
        self.stt_provider = stt_provider or StandardSpeechToTextProvider()
        self.tts_provider = tts_provider or WindowsSapiTTSProvider()
        self.state_manager = notty_state
        self._is_running = False
        self._action_lock = threading.Lock()

    def start(self):
        """Starts Notty background desktop assistant loop."""
        if self._is_running:
            return

        self._is_running = True
        self.state_manager.set_state(NottyState.STARTING)
        
        # Test initial microphone status
        mic_info = MicrophoneTester.check_microphone()
        self.state_manager.set_microphone_status(mic_info.get("status", "Ready"))

        self.state_manager.set_state(NottyState.READY)
        
        if self.state_manager.wake_word_enabled:
            self._start_wake_word_listening()

    def stop(self):
        """Stops Notty background agent cleanly."""
        self._is_running = False
        self.wake_word_provider.stop_listening()
        self.tts_provider.stop()
        self.state_manager.set_state(NottyState.STOPPED)

    def set_wake_word_enabled(self, enabled: bool):
        self.state_manager.set_wake_word_enabled(enabled)
        if enabled and self._is_running:
            self._start_wake_word_listening()
        else:
            self.wake_word_provider.stop_listening()

    def _start_wake_word_listening(self):
        """Activates continuous low-CPU wake word listening."""
        if not self._is_running or not self.state_manager.wake_word_enabled:
            return

        self.state_manager.set_state(NottyState.LISTENING_FOR_WAKE_WORD)
        self.wake_word_provider.start_listening(on_wake_detected=self._on_wake_detected)

    def _on_wake_detected(self):
        """Triggered immediately when user says 'Hey Notty'."""
        with self._action_lock:
            # 1. Stop wake word listener temporarily to release microphone
            self.wake_word_provider.stop_listening()
            self.state_manager.set_state(NottyState.WAKE_DETECTED)

            # 2. Immediate Voice Response: "Yes boss."
            self.state_manager.set_state(NottyState.SPEAKING)
            self.tts_provider.speak(notty_config.GREETING_RESPONSE, wait=True)

            # 3. Listen for the user's next command with timeout
            self.state_manager.set_state(NottyState.LISTENING_FOR_COMMAND)
            command_text = self.stt_provider.listen_and_transcribe(
                timeout=notty_config.COMMAND_TIMEOUT_SECONDS,
                phrase_time_limit=8.0
            )

            # 4. Handle timeout (user said nothing)
            if not command_text or not command_text.strip():
                # Return cleanly to wake-word listening mode without staying stuck
                self._start_wake_word_listening()
                return

            # 5. Process user command
            self.execute_command(command_text)

            # 6. Resume wake word listening
            self._start_wake_word_listening()

    def execute_command(self, command_text: str) -> Dict[str, Any]:
        """
        Processes voice command through AI intent parsing, security validation,
        desktop execution, and voice synthesis response.
        """
        self.state_manager.set_state(NottyState.PROCESSING)
        
        # 1. Parse intent with AURA AI Provider
        ai_provider = get_ai_provider()
        ai_response = ai_provider.generate_chat_response(
            messages=[{"role": "user", "content": command_text}]
        )

        reply_text = ai_response.get("reply", "")
        tool_calls = ai_response.get("tool_calls", [])
        executed_actions = []

        # 2. Execute any requested tools with strict security validation
        if tool_calls:
            self.state_manager.set_state(NottyState.EXECUTING)
            for tool_call in tool_calls:
                tool_name = tool_call.get("tool_name", "")
                tool_args = tool_call.get("args", {})

                # Validate against strict security allowlist
                validation = ActionValidator.validate(tool_name, tool_args)
                if not validation.is_valid:
                    error_msg = f"Action denied: {validation.reason}"
                    reply_text = f"Sorry boss, that action is restricted: {validation.reason}"
                    executed_actions.append({"tool_name": tool_name, "status": "denied", "reason": validation.reason})
                    continue

                # Execute authorized action safely on Desktop Agent
                exec_result = self._dispatch_safe_action(validation.action, validation.sanitized_args)
                executed_actions.append(exec_result)

                # Use action output message if more descriptive
                if exec_result.get("message"):
                    reply_text = exec_result.get("message")

        # 3. Voice Output Response
        self.state_manager.set_state(NottyState.SPEAKING)
        spoken_reply = self._format_spoken_text(reply_text)
        self.tts_provider.speak(spoken_reply, wait=True)

        # 4. Record state snapshot & audit
        primary_action = tool_calls[0].get("tool_name") if tool_calls else None
        self.state_manager.record_interaction(
            transcript=command_text,
            response=reply_text,
            action=primary_action
        )

        return {
            "transcript": command_text,
            "reply": reply_text,
            "executed_actions": executed_actions,
            "status": "success"
        }

    def _dispatch_safe_action(self, action: AllowedAction, args: Dict[str, Any]) -> Dict[str, Any]:
        """Dispatches verified action to the desktop agent."""
        try:
            if action == AllowedAction.OPEN_APPLICATION:
                res = desktop_agent.open_application(args.get("app_name", ""))
                return res.to_dict()

            elif action == AllowedAction.CLOSE_APPLICATION:
                res = desktop_agent.close_application(args.get("app_name", ""))
                return res.to_dict()

            elif action == AllowedAction.OPEN_FOLDER:
                res = desktop_agent.open_folder(args.get("folder_path"))
                return res.to_dict()

            elif action == AllowedAction.OPEN_FILE:
                res = desktop_agent.open_file(args.get("file_path", ""))
                return res.to_dict()

            elif action == AllowedAction.PLAY_MEDIA:
                res = desktop_agent.play_media(args.get("media_target"))
                return res.to_dict()

            elif action == AllowedAction.PAUSE_MEDIA:
                res = desktop_agent.media_pause()
                return res.to_dict()

            elif action == AllowedAction.RESUME_MEDIA:
                res = desktop_agent.media_resume()
                return res.to_dict()

            elif action == AllowedAction.MEDIA_STOP:
                res = desktop_agent.media_stop()
                return res.to_dict()

            elif action == AllowedAction.MEDIA_NEXT:
                res = desktop_agent.media_next()
                return res.to_dict()

            elif action == AllowedAction.MEDIA_PREVIOUS:
                res = desktop_agent.media_previous()
                return res.to_dict()

            elif action == AllowedAction.VOLUME_UP:
                res = desktop_agent.volume_up(args.get("steps", 5))
                return res.to_dict()

            elif action == AllowedAction.VOLUME_DOWN:
                res = desktop_agent.volume_down(args.get("steps", 5))
                return res.to_dict()

            elif action == AllowedAction.VOLUME_MUTE:
                res = desktop_agent.volume_mute()
                return res.to_dict()

            elif action == AllowedAction.LOCK_COMPUTER:
                res = desktop_agent.lock_computer()
                return res.to_dict()

            elif action == AllowedAction.GET_SYSTEM_STATUS:
                res = desktop_agent.get_system_metrics()
                return res.to_dict()

            elif action == AllowedAction.SEARCH_WEB:
                res = desktop_agent.search_web(args.get("query", ""))
                return res.to_dict()

            elif action == AllowedAction.OPEN_BROWSER:
                res = desktop_agent.open_browser(args.get("url"))
                return res.to_dict()

            elif action == AllowedAction.CREATE_REMINDER:
                return {"action": "create_reminder", "status": "success", "message": f"Reminder created for {args.get('title')}."}

            return {"action": str(action), "status": "unhandled", "message": "Action not mapped."}
        except Exception as e:
            return {"action": str(action), "status": "failed", "error": str(e), "message": f"Execution error: {str(e)}"}

    def _format_spoken_text(self, text: str) -> str:
        """Cleans up markdown or technical symbols for smooth spoken speech."""
        import re
        clean = re.sub(r"\[.*?\]", "", text)
        clean = re.sub(r"[*_`#]", "", clean)
        clean = re.sub(r"https?://\S+", "website link", clean)
        return clean.strip()

    def test_microphone(self) -> Dict[str, Any]:
        """Runs a diagnostic test on the microphone."""
        info = MicrophoneTester.check_microphone()
        self.state_manager.set_microphone_status(info.get("status", "Unavailable"))
        return info

# Global Core Singleton
notty_core = NottyAgentCore()
