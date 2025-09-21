# python_terminal/enhancements/nlp_handler.py

import os
import google.generativeai as genai
from typing import Optional, List
import json
import re

class NLPEngine:
    def __init__(self, commands: list):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY environment variable not set.")
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-1.5-flash')
        self.available_commands = commands
    
    def process_query(self, query: str, current_path: str) -> Optional[List[str]]:
        """
        Processes a natural language query and generates a list of terminal commands.
        """
        prompt = self.create_prompt(query, current_path)
        try:
            response = self.model.generate_content(prompt)
            text_response = response.text.strip()
            
            # Debugging: print the raw response from the AI
            print(f"DEBUG: AI Raw Response: '{text_response}'")
            
            if not text_response.startswith('{') or not text_response.endswith('}'):
                print("Error: AI returned a non-JSON response. Attempting to parse manually.")
                # Fallback to a simple regex to extract a command
                match = re.search(r'"commands":\s*\[(.*?)\]', text_response)
                if match:
                    commands_str = match.group(1).replace('"', '').replace("'", '')
                    commands = [cmd.strip() for cmd in commands_str.split(',') if cmd.strip()]
                    print(f"DEBUG: Manually extracted commands: {commands}")
                    if commands:
                        return commands
                return None
            
            json_response = json.loads(text_response)
            commands = json_response.get("commands")
            
            if not isinstance(commands, list):
                print("Error: AI response does not contain a list of commands.")
                return None
            
            for cmd_str in commands:
                if cmd_str.split()[0] not in self.available_commands:
                    print(f"Warning: AI generated an invalid command: {cmd_str}")
                    return None
            
            return commands
        except json.JSONDecodeError as e:
            print(f"An error occurred with the AI response: Invalid JSON: {e}")
            return None
        except Exception as e:
            print(f"An unexpected error occurred with the AI request: {e}")
            return None

    def create_prompt(self, query: str, current_path: str) -> str:
        """
        Engineers a detailed prompt for the LLM to ensure accurate command generation.
        """
        command_list = ", ".join(self.available_commands)
        
        prompt = f"""
You are a command-line assistant. Your only job is to translate user requests into valid terminal commands.

Available commands: {command_list}.
Current directory: {current_path}

Your response must be a single JSON object. Do not include any other text, explanations, or conversational phrases.

Format:
{{"commands": ["command_1", "command_2", ...]}}

Example:
User: create a new folder called my_project
Response: {{"commands": ["mkdir my_project"]}}

User: create a new folder called reports and move all files ending with .txt into it
Response: {{"commands": ["mkdir reports", "mv *.txt reports"]}}

User: {query}
Response:
"""
        return prompt