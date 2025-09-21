"""Command parser: splits a line into a command and its arguments.
Also handles redirection symbols.
"""
import shlex
from typing import Tuple, List

def parse_redirects(args: list) -> Tuple[List[str], str, str]:
    """
    Parses a list of arguments for a redirect symbol (>) and returns the
    cleaned arguments, the redirect symbol, and the filename.
    """
    if '>' in args:
        try:
            redirect_index = args.index('>')
            filename = args[redirect_index + 1]
            # Remove the redirect symbol and the filename from the arguments
            cleaned_args = args[:redirect_index]
            return cleaned_args, '>', filename
        except (ValueError, IndexError):
            print("Invalid redirect syntax. Usage: echo <text> > <filename>")
            return args, '', ''
    return args, '', ''

def parse_command(line: str) -> Tuple[str, List[str]]:
    """
    Parses a full command line into a command and a list of arguments.
    It handles quoted strings and other shell-like syntax correctly.
    """
    try:
        parts = shlex.split(line, posix=True)
    except Exception:
        # Fallback for simple parsing if shlex fails on Windows paths, etc.
        parts = line.split()

    if not parts:
        return '', []
    
    cmd = parts[0]
    args = parts[1:]
    
    # We will let the individual command functions handle their own parsing
    # for redirect symbols, as it simplifies this parser.
    return cmd, args