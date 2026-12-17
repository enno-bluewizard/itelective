"""Pop-up (toast) + sound helpers. The sounds are played by `window.rfxPlay`, defined in the app head."""

import reflex as rx


def play(sound: str = "chime") -> rx.event.EventSpec:
    return rx.call_script(f"window.rfxPlay && window.rfxPlay('{sound}')")


def popup(kind: str, title: str, description: str = "", sound: str | None = "chime") -> list:
    """Return the events for a pop-up notification with an audio cue."""
    show = {"success": rx.toast.success, "error": rx.toast.error, "warning": rx.toast.warning}.get(kind, rx.toast.info)
    events: list = [
        show(title, description=description or None, position="bottom-right", duration=5000, close_button=True)
    ]
    if sound:
        events.append(play(sound))
    return events
