"""Helper utilities used by command implementations."""
import os, textwrap

def format_bytes(n):
    """Human-readable file size"""
    try:
        n = int(n)
    except Exception:
        return str(n)
    for unit in ['B','KB','MB','GB','TB']:
        if n < 1024:
            return f"{n}{unit}"
        n = n // 1024
    return f"{n}PB"

def cmd_help(args=None):
    """Print help text for built-in commands."""
    help_text = textwrap.dedent('''                Available commands:
          ls [path]        - list files in directory
          cd <dir>         - change directory
          pwd              - print working directory
          mkdir <dir>      - create directory
          rm [-r] <path>   - remove file or directory
          cpu              - show CPU usage (requires psutil)
          mem              - show memory usage (requires psutil)
          ps [n]           - list top n processes by CPU (default 10)
          help             - show this help
          exit, quit       - exit the terminal
        ''')
    print(help_text)
