#!/usr/bin/env python3
"""Entry point for the Python-based command terminal."""
import os
from core.terminal import Terminal
from enhancements import history, autocomplete

def main():
    # Load optional history & autocomplete
    if history and hasattr(history, 'setup_history'):
        history.setup_history()
    
    # Initialize Terminal with the list of available commands
    from core import executor as _executor
    commands = list(_executor._CMD_MAP.keys())
    
    if autocomplete and hasattr(autocomplete, 'setup_autocomplete'):
        autocomplete.setup_autocomplete(additional_commands=commands)

    term = Terminal()
    term.run()

if __name__ == '__main__':
    main()