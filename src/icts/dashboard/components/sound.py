"""
Sound Effects — Global audio injection for Streamlit with auto-attached click listeners.

Uses st.components.v1.html for reliable script injection, and MutationObserver
to automatically attach click sounds to ALL interactive Streamlit elements.
"""

from __future__ import annotations

import base64
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

# Sound file paths
def _find_sounds_dir() -> Path:
    """Find the sounds directory robustly."""
    candidate = Path(__file__).resolve().parent.parent.parent.parent.parent / "sounds"
    if candidate.exists():
        return candidate
    candidate = Path.cwd() / "sounds"
    if candidate.exists():
        return candidate
    return candidate

SOUNDS_DIR = _find_sounds_dir()


def _get_audio_base64(filename: str) -> str:
    """Convert a WAV file to base64 string."""
    filepath = SOUNDS_DIR / filename
    if not filepath.exists():
        return ""
    with open(filepath, "rb") as f:
        data = f.read()
    return base64.b64encode(data).decode("utf-8")


def inject_sound_players() -> None:
    """Inject audio players + global MutationObserver for auto click sounds."""
    click_b64 = _get_audio_base64("click.wav")
    send_b64 = _get_audio_base64("send.wav")
    received_b64 = _get_audio_base64("received.wav")

    if not click_b64:
        return

    # Use components.html for reliable script execution (not st.markdown)
    components.html(
        f"""
        <audio id="icts_click_sound" preload="auto">
            <source src="data:audio/wav;base64,{click_b64}" type="audio/wav">
        </audio>
        <audio id="icts_send_sound" preload="auto">
            <source src="data:audio/wav;base64,{send_b64}" type="audio/wav">
        </audio>
        <audio id="icts_received_sound" preload="auto">
            <source src="data:audio/wav;base64,{received_b64}" type="audio/wav">
        </audio>
        <script>
        (function() {{
            // Move audio elements to parent document for accessibility
            var parentDoc = window.parent.document;

            // Check if already injected
            if (parentDoc.getElementById('icts_click_sound_main')) return;

            // Clone audio elements to parent
            ['click', 'send', 'received'].forEach(function(name) {{
                var audio = document.getElementById('icts_' + name + '_sound');
                if (audio) {{
                    var clone = audio.cloneNode(true);
                    clone.id = 'icts_' + name + '_sound_main';
                    parentDoc.body.appendChild(clone);
                }}
            }});

            // Debounced click sound
            var lastPlayTime = 0;
            var DEBOUNCE_MS = 100;

            function playSend() {{
                var now = Date.now();
                if (now - lastPlayTime < DEBOUNCE_MS) return;
                lastPlayTime = now;
                var audio = parentDoc.getElementById('icts_send_sound_main');
                if (audio) {{
                    audio.currentTime = 0;
                    audio.volume = 0.3;
                    audio.play().catch(function(){{}});
                }}
            }}

            function playClick() {{
                var now = Date.now();
                if (now - lastPlayTime < DEBOUNCE_MS) return;
                lastPlayTime = now;
                var audio = parentDoc.getElementById('icts_click_sound_main');
                if (audio) {{
                    audio.currentTime = 0;
                    audio.volume = 0.3;
                    audio.play().catch(function(){{}});
                }}
            }}

            function attachSounds(root) {{
                // Buttons play send.wav
                root.querySelectorAll('button:not([data-icts-sound])').forEach(function(el) {{
                    el.setAttribute('data-icts-sound', '1');
                    el.addEventListener('mousedown', playSend);
                }});
                // Radio labels (sidebar navigation)
                root.querySelectorAll('.stRadio label:not([data-icts-sound])').forEach(function(el) {{
                    el.setAttribute('data-icts-sound', '1');
                    el.addEventListener('mousedown', playClick);
                }});
                // Sidebar nav items
                root.querySelectorAll('[data-testid="stSidebar"] label:not([data-icts-sound])').forEach(function(el) {{
                    el.setAttribute('data-icts-sound', '1');
                    el.addEventListener('mousedown', playClick);
                }});
                // Selectbox
                root.querySelectorAll('[data-baseweb="select"]:not([data-icts-sound])').forEach(function(el) {{
                    el.setAttribute('data-icts-sound', '1');
                    el.addEventListener('mousedown', playClick);
                }});
                // Multiselect
                root.querySelectorAll('[data-baseweb="tag"]:not([data-icts-sound])').forEach(function(el) {{
                    el.setAttribute('data-icts-sound', '1');
                    el.addEventListener('mousedown', playClick);
                }});
                // Tabs
                root.querySelectorAll('[data-baseweb="tab"]:not([data-icts-sound])').forEach(function(el) {{
                    el.setAttribute('data-icts-sound', '1');
                    el.addEventListener('mousedown', playClick);
                }});
            }}

            // Initial attachment + MutationObserver for re-renders
            attachSounds(parentDoc);
            var observer = new MutationObserver(function() {{
                attachSounds(parentDoc);
            }});
            observer.observe(parentDoc.body, {{ childList: true, subtree: true }});
        }})();
        </script>
        """,
        height=0,
        scrolling=False,
    )


def play_sound(sound_name: str) -> None:
    """Play a sound effect. sound_name: 'click', 'send', or 'received'."""
    audio_id = f"icts_{sound_name}_sound_main"
    components.html(
        f"""
        <script>
            (function() {{
                var audio = window.parent.document.getElementById('{audio_id}');
                if (audio) {{
                    audio.currentTime = 0;
                    audio.volume = 0.3;
                    audio.play().catch(function(){{}});
                }}
            }})();
        </script>
        """,
        height=0,
        scrolling=False,
    )


def play_click() -> None:
    """Play click sound."""
    play_sound("click")


def play_send() -> None:
    """Play send sound (pipeline runs, predictions)."""
    play_sound("send")


def play_received() -> None:
    """Play received sound (results loaded, alerts)."""
    play_sound("received")
