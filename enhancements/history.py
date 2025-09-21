"""Optional persistent history using readline (works on Unix-like systems).
Gracefully degrades if readline is not available (e.g., some Windows setups).
"""
import os, atexit
HISTORY_FILE = os.path.expanduser('~/.pyterminal_history')

def setup_history():
    try:
        import readline
    except Exception:
        # readline not available on this platform
        return
    try:
        if os.path.exists(HISTORY_FILE):
            readline.read_history_file(HISTORY_FILE)
    except Exception:
        pass
    def _save():
        try:
            readline.write_history_file(HISTORY_FILE)
        except Exception:
            pass
    atexit.register(_save)
