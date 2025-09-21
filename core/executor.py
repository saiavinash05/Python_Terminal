"""Command executor: maps command names to implementation functions."""
import shutil
import subprocess

# import command modules
from commands import filesystem, system_monitor, utils as cmd_utils

# command registry
# command registry
# command registry
_CMD_MAP = {
    'ls': filesystem.ls,
    'cd': filesystem.cd,
    'pwd': filesystem.pwd,
    'mkdir': filesystem.mkdir,
    'rmdir':filesystem.rmdir,
    'rm': filesystem.rm,
    'mv': filesystem.mv,
    'touch': filesystem.touch,
    'echo': filesystem.echo,  # Added 'echo' command
    'cpu': system_monitor.cpu,
    'mem': system_monitor.mem,
    'ps': system_monitor.ps,
    'help': cmd_utils.cmd_help,
}

def execute_command(cmd: str, args: list):
    """Find and call the function for `cmd`. If not found, try to run as shell command.
    Supported behavior:

    - If cmd is registered, call with args
    - If cmd is '!' then join args and run using system shell
    - If cmd is a valid external command, run it using the system shell
    - Otherwise, print 'Command not found' message
    """
    if cmd in _CMD_MAP:
        func = _CMD_MAP[cmd]
        return func(args)

    # Allow explicit shell execution with leading '!'
    if cmd == '!':
        if not args:
            print('Usage: ! <shell command>')
            return
        shell_cmd = ' '.join(args)
        subprocess.run(shell_cmd, shell=True)
        return

    # Check if the command exists on the system path and run it
    if shutil.which(cmd):
        try:
            # Reconstruct command with arguments
            full_command = [cmd] + args
            subprocess.run(full_command)
        except Exception as e:
            print(f"Error executing external command: {e}")
        return

    # Not a built-in or external command
    print(f"Command not found: {cmd}. Type 'help' to see available commands.")