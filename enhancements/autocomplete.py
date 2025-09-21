"""Simple readline-based autocomplete for commands and filesystem paths.
This module is optional and uses `readline`. On Windows, it may not be available.
"""
try:
    import readline, glob, os
except Exception:
    readline = None

DEFAULT_COMMANDS = ['ls','cd','pwd','mkdir','rm','cpu','mem','ps','help','exit','quit']

def setup_autocomplete(additional_commands=None):
    if readline is None:
        return
    commands = list(DEFAULT_COMMANDS)
    if additional_commands:
        commands += list(additional_commands)
    def completer(text, state):
        # complete commands at beginning, otherwise file paths
        import os, glob
        buf = readline.get_line_buffer()
        if not buf or buf.strip().find(' ') == -1:
            # completing command name
            options = [c for c in commands if c.startswith(text)]
            if state < len(options):
                return options[state]
            return None
        # otherwise complete filesystem paths
        try:
            matches = glob.glob(text + '*')
            if state < len(matches):
                return matches[state]
        except Exception:
            pass
        return None
    try:
        readline.set_completer(completer)
        readline.parse_and_bind('tab: complete')
    except Exception:
        # some readline variants use different API
        pass
