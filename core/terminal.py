"""Terminal REPL: reads user input, parses and dispatches commands.
Enhanced version: integrates history, autocomplete, aliases, prompt customization,
and a debug flag to toggle verbose tracebacks.
"""
import os, sys, traceback
from colorama import init as color_init, Fore, Style
from core import parser as _parser
from core import executor as _executor
from enhancements.nlp_handler import NLPEngine

# Try to import optional enhancement modules; fail gracefully if unavailable
try:
    from enhancements import history as _history
except Exception:
    _history = None
try:
    from enhancements import autocomplete as _autocomplete
except Exception:
    _autocomplete = None

color_init(autoreset=True)

class Terminal:
    def __init__(self, prompt_prefix='pyterm', debug=False):
        self.prompt_prefix = prompt_prefix
        self.debug = bool(debug)
        # alias mapping -> expand before execution
        self.aliases = {
            'll': 'ls -l',
            'la': 'ls -a',
        }
        # Initialize the NLPEngine with the list of valid commands
        self.nlp_engine = NLPEngine(commands=list(_executor._CMD_MAP.keys()))
        # load optional enhancements
        if _history and hasattr(_history, 'setup_history'):
            try:
                _history.setup_history()
            except Exception:
                if self.debug:
                    print('history.setup failed')
        if _autocomplete and hasattr(_autocomplete, 'setup_autocomplete'):
            try:
                _autocomplete.setup_autocomplete(additional_commands=list(_executor._CMD_MAP.keys()))
            except Exception:
                if self.debug:
                    print('autocomplete.setup failed')

    def _build_prompt(self):
        cwd = os.getcwd()
        # Shorten home dir
        home = os.path.expanduser('~')
        if cwd.startswith(home):
            cwd_display = '~' + cwd[len(home):]
        else:
            cwd_display = cwd
        return f"{Fore.GREEN}[{self.prompt_prefix} {cwd_display}]{Style.RESET_ALL}$ "

    def _expand_aliases(self, raw_line: str) -> str:
        """Expand aliases before parsing into cmd/args."""
        import shlex
        try:
            parts = shlex.split(raw_line, posix=True)
        except Exception:
            parts = raw_line.split()
        if not parts:
            return raw_line
        first = parts[0]
        if first in self.aliases:
            replacement = self.aliases[first]
            tail = ' '.join(parts[1:])
            return replacement + (' ' + tail if tail else '')
        return raw_line
        
    def run(self):
        print("Python Terminal — type 'help' for commands. Ctrl-D or 'exit' to quit.")
        while True:
            try:
                raw = input(self._build_prompt())
                if not raw or not raw.strip():
                    continue
                
                # Check for exit commands before parsing
                if raw.lower() in ('exit', 'quit'):
                    print('Exiting.')
                    break

                # The core logic for command execution
                raw_expanded = self._expand_aliases(raw)
                
                # Check for standard commands or process as a natural language query
                cmd, args = _parser.parse_command(raw_expanded)
                
                # internal: change prompt
                if cmd == 'setprompt':
                    if args:
                        self.prompt_prefix = args[0]
                        print(f'Prompt set to: {self.prompt_prefix}')
                    else:
                        print('Usage: setprompt <prefix>')
                    continue

                # internal: toggle debug
                if cmd == 'debug':
                    if args and args[0].lower() in ('on', '1', 'true'):
                        self.debug = True
                        print('Debug ON')
                    else:
                        self.debug = False
                        print('Debug OFF')
                    continue

                commands_to_execute = []
                if cmd not in _executor._CMD_MAP:
                    print("Processing natural language query...")
                    llm_generated_commands = self.nlp_engine.process_query(raw, os.getcwd())
                    if llm_generated_commands:
                        commands_to_execute.extend(llm_generated_commands)
                    else:
                        print("Could not generate a valid command. Please try again.")
                else:
                    commands_to_execute.append(raw_expanded)

                for command_str in commands_to_execute:
                    try:
                        parsed_cmd, parsed_args = _parser.parse_command(command_str)
                        if parsed_cmd in _executor._CMD_MAP:
                            _executor.execute_command(parsed_cmd, parsed_args)
                        else:
                            print(f"Error: Command not recognized: {parsed_cmd}")
                    except Exception as e:
                        print(f"Error while executing command '{command_str}': {e}")
                        if self.debug:
                            traceback.print_exc()

            except (KeyboardInterrupt, EOFError):
                print('\nExiting.')
                break