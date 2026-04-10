"""
Google Gemini API Client for the Todo Chatbot
Handles communication with Google's Gemini API for natural language processing
"""
import os
from typing import Dict, Any, List
from google import genai
from config import settings
import json


class GeminiClient:
    """
    Client for interacting with Google Gemini API
    """

    def __init__(self):
        # Configure the API key
        api_key = settings.GEMINI_API_KEY or os.getenv("GEMINI_API_KEY")
        if not api_key:
            # For testing purposes, we'll initialize with a mock behavior
            # In production, this would still raise an error
            self.client = None
            self.api_key = None
            return

        # Initialize the client with the API key
        self.client = genai.Client(api_key=api_key)
        self.api_key = api_key
    
    def process_user_input(self, user_input: str, conversation_history: List[Dict[str, str]] = None) -> Dict[str, Any]:
        """
        Process user input using Google Gemini and return structured response
        """
        # Build the full prompt with conversation history
        system_prompt = """
        You are a helpful task management assistant. Your job is to interpret user commands 
        and respond with appropriate actions for managing tasks. The available actions are:
        
        1. add_task: To add a new task
        2. list_tasks: To list tasks with optional filters
        3. update_task: To update an existing task
        4. complete_task: To mark a task as complete/incomplete
        5. delete_task: To delete a task
        
        Respond with a JSON object containing:
        - "response": Your natural language response to the user
        - "tool_calls": Array of tool calls to execute (if any)
        
        Example response format:
        {
          "response": "I've added the task 'buy groceries' to your list.",
          "tool_calls": [
            {
              "name": "add_task",
              "arguments": {
                "title": "buy groceries",
                "description": "Needed for dinner tonight"
              }
            }
          ]
        }
        """
        
        full_prompt = system_prompt
        
        if conversation_history:
            for message in conversation_history[-5:]:  # Use last 5 messages as context
                sender = "User" if message['sender_type'] == 'user' else "Assistant"
                full_prompt += f"\n{sender}: {message['content']}"
        
        full_prompt += f"\nUser: {user_input}"
        full_prompt += "\nAssistant (respond with only valid JSON):"

        try:
            # Generate content using the new client API
            response = self.client.models.generate_content(
                model='gemini-2.0-flash',
                contents=full_prompt
            )

            # Extract the text response
            text_response = response.text.strip()
            
            # Try to parse JSON from the response
            tool_calls = []
            
            try:
                # Look for JSON-like structures in the response
                # Find the JSON portion of the response
                json_start = text_response.find('{')
                json_end = text_response.rfind('}') + 1
                
                if json_start != -1 and json_end != 0:
                    json_str = text_response[json_start:json_end]
                    parsed_response = json.loads(json_str)
                    
                    if isinstance(parsed_response, dict):
                        if 'tool_calls' in parsed_response:
                            tool_calls = parsed_response.get('tool_calls', [])
                        text_response = parsed_response.get('response', text_response)
            except json.JSONDecodeError:
                # If JSON parsing fails, return the original text response
                pass
            
            return {
                "response": text_response,
                "tool_calls": tool_calls
            }
        except Exception as e:
            # In case of error, return a helpful message
            return {
                "response": f"I'm sorry, I encountered an error processing your request: {str(e)}",
                "tool_calls": []
            }
    
    def validate_intent(self, user_input: str) -> str:
        """
        Validate the user's intent to determine which tool should be called
        """
        try:
            prompt = f"""
            Determine the user's intent from the following input:
            "{user_input}"
            
            Possible intents:
            - add_task: User wants to add a new task
            - list_tasks: User wants to see their tasks
            - update_task: User wants to update an existing task
            - complete_task: User wants to mark a task as complete/incomplete
            - delete_task: User wants to delete a task
            - other: Other input that doesn't match the above
            
            Respond with just the intent as a single word.
            """
            
            response = self.client.models.generate_content(
                model='gemini-2.0-flash',
                contents=prompt
            )
            intent = response.text.strip().lower()
            
            # Validate the intent is one of our supported ones
            valid_intents = ["add_task", "list_tasks", "update_task", "complete_task", "delete_task", "other"]
            if intent in valid_intents:
                return intent
            else:
                return "other"
                
        except Exception as e:
            print(f"Error validating intent: {e}")
            return "other"


# Create a singleton instance
gemini_client = GeminiClient()