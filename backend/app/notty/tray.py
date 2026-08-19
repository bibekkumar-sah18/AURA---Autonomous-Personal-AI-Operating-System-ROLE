import os
import sys
import webbrowser
import threading
from typing import Optional, Any
from PIL import Image, ImageDraw

# pyrefly: ignore [missing-import]
import pystray  # type: ignore[import-untyped,import-not-found]

# pyrefly: ignore [missing-import]
from pystray import MenuItem as item, Menu  # type: ignore[import-untyped,import-not-found]

from app.notty.state import notty_state, NottyState
from app.notty.core import notty_core
from app.notty.system.startup_manager import WindowsStartupManager

class NottySystemTrayApp:
    """
    Native Windows System Tray Icon and Controller for NOTTY.
    Provides instant status visibility and controls even when all windows are closed.
    """

    def __init__(self):
        self.icon: Any = None
        self._is_running = False
        notty_state.add_listener(self._on_state_changed)

    def _create_icon_image(self, state: NottyState = NottyState.READY) -> Image.Image:
        """Generates dynamic tray icon with color-coded status aura."""
        size = (64, 64)
        image = Image.new("RGBA", size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)

        # Base color based on current agent state
        if state in [NottyState.LISTENING_FOR_WAKE_WORD, NottyState.READY]:
            primary_color = (99, 102, 241, 255) # Indigo / Neon Purple
            core_color = (168, 85, 247, 255)
        elif state in [NottyState.WAKE_DETECTED, NottyState.LISTENING_FOR_COMMAND]:
            primary_color = (16, 185, 129, 255) # Emerald Green (Active Listening)
            core_color = (52, 211, 153, 255)
        elif state in [NottyState.PROCESSING, NottyState.EXECUTING, NottyState.SPEAKING]:
            primary_color = (59, 130, 246, 255) # Electric Blue (Executing / Speaking)
            core_color = (96, 165, 250, 255)
        elif state == NottyState.ERROR:
            primary_color = (239, 68, 68, 255) # Red (Error)
            core_color = (248, 113, 113, 255)
        else:
            primary_color = (100, 116, 139, 255) # Slate Gray (Stopped / Paused)
            core_color = (148, 163, 184, 255)

        # Outer glowing ring
        draw.ellipse((4, 4, 60, 60), outline=primary_color, width=4)
        # Inner sphere
        draw.ellipse((14, 14, 50, 50), fill=core_color)
        # Center glow
        draw.ellipse((22, 22, 42, 42), fill=(255, 255, 255, 220))

        return image

    def _build_menu(self) -> Any:
        snapshot = notty_state.get_snapshot()
        state_str = snapshot["state"]
        wake_str = "ON" if snapshot["wake_word_enabled"] else "OFF"
        mic_str = snapshot["microphone_status"]
        ai_str = snapshot["ai_status"]
        startup_enabled = WindowsStartupManager.is_startup_enabled()

        return Menu(
            # Header Title
            item("NOTTY", lambda: None, enabled=False),
            Menu.SEPARATOR,
            # Telemetry Status Items
            item(f"Status: {state_str}", lambda: None, enabled=False),
            item(f"Wake Word: {wake_str}", lambda: None, enabled=False),
            item(f"Microphone: {mic_str}", lambda: None, enabled=False),
            item(f"AI: {ai_str}", lambda: None, enabled=False),
            Menu.SEPARATOR,
            # Control Actions
            item("Enable Wake Word", self._enable_wake_word, checked=lambda item: notty_state.wake_word_enabled),
            item("Disable Wake Word", self._disable_wake_word, checked=lambda item: not notty_state.wake_word_enabled),
            item("Test Microphone", self._test_mic_action),
            item("Open AURA", self._open_aura_dashboard),
            item(
                "Auto-Start on Windows Login",
                self._toggle_startup_action,
                checked=lambda item: WindowsStartupManager.is_startup_enabled()
            ),
            Menu.SEPARATOR,
            item("Exit", self._exit_action)
        )

    def _enable_wake_word(self, icon, item):
        notty_core.set_wake_word_enabled(True)
        self.refresh_tray()

    def _disable_wake_word(self, icon, item):
        notty_core.set_wake_word_enabled(False)
        self.refresh_tray()

    def _test_mic_action(self, icon, item):
        def _test():
            res = notty_core.test_microphone()
            status = res.get("status", "Unavailable")
            msg = res.get("message", "Microphone test finished.")
            if self.icon:
                self.icon.notify(f"Microphone Status: {status}\n{msg}", title="NOTTY Voice Diagnostics")
            self.refresh_tray()

        threading.Thread(target=_test, daemon=True).start()

    def _open_aura_dashboard(self, icon, item):
        # Open local frontend or documentation
        webbrowser.open("http://localhost:5173")

    def _toggle_startup_action(self, icon, item):
        is_enabled = WindowsStartupManager.toggle_startup()
        if self.icon:
            msg = "Notty will now launch automatically on Windows login." if is_enabled else "Auto-start on login disabled."
            self.icon.notify(msg, title="NOTTY Windows Startup")
        self.refresh_tray()

    def _exit_action(self, icon, item):
        notty_core.stop()
        if self.icon:
            self.icon.stop()
        os._exit(0)

    def _on_state_changed(self, new_state: NottyState, data: dict):
        if self.icon and self._is_running:
            try:
                self.icon.icon = self._create_icon_image(new_state)
                self.icon.menu = self._build_menu()
                self.icon.title = f"NOTTY — {new_state.value}"
            except Exception:
                pass

    def refresh_tray(self):
        if self.icon:
            try:
                self.icon.menu = self._build_menu()
                self.icon.icon = self._create_icon_image(notty_state.current_state)
            except Exception:
                pass

    def run(self):
        """Runs the tray icon event loop (blocking for main thread)."""
        self._is_running = True
        self.icon = pystray.Icon(
            name="NOTTY",
            icon=self._create_icon_image(notty_state.current_state),
            title="NOTTY Desktop Assistant",
            menu=self._build_menu()
        )
        self.icon.run()
