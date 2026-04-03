"""
Conversation Manager - Manages conversation state and routing logic
"""
from datetime import datetime
from logger import setup_logger
from config import IDLE_TIMEOUT

logger = setup_logger(__name__)


class ConversationManager:
    """
    Manages conversation state and routes user inputs to appropriate handlers
    """

    def __init__(self, llm_handler, app_launcher, speech_processor):
        """
        Initialize conversation manager

        Args:
            llm_handler: LLM handler instance
            app_launcher: App launcher instance
            speech_processor: Speech processor instance
        """
        self.llm_handler = llm_handler
        self.app_launcher = app_launcher
        self.speech_processor = speech_processor
        self.is_active = False
        self.last_interaction_time = None

        logger.info("Conversation Manager initialized")

    def start_conversation(self):
        """Start a new conversation session"""
        self.is_active = True
        self.last_interaction_time = datetime.now()

        # Welcome message
        welcome_msg = f"Good evening, Sir. The time is {self._get_time()}. How may I assist you?"
        logger.info(f"Starting conversation: {welcome_msg}")

        self.speech_processor.speak(welcome_msg)

        return welcome_msg

    def process_user_input(self, user_input):
        """
        Process user input and route to appropriate handler

        Args:
            user_input: User's text input

        Returns:
            Response text
        """
        if not user_input:
            return None

        self.last_interaction_time = datetime.now()

        logger.info(f"Processing user input: {user_input}")

        # First check if it's a command
        command_type, command_args = self.llm_handler.extract_command(user_input)

        if command_type == "launch_app":
            return self._handle_app_launch(command_args)
        elif command_type == "system_control":
            return self._handle_system_control(command_args)

        # Otherwise, process as general conversation
        return self._handle_conversation(user_input)

    def _handle_app_launch(self, app_name):
        """Handle application launch command"""
        logger.info(f"Launching app: {app_name}")

        success = self.app_launcher.launch_app(app_name)

        if success:
            response = f"Opening {app_name} for you."
            self.speech_processor.speak_async(response)
            logger.info(f"Successfully launched: {app_name}")
            return response
        else:
            response = f"I couldn't find or open {app_name}."
            self.speech_processor.speak_async(response)
            logger.warning(f"Failed to launch: {app_name}")
            return response

    def _handle_system_control(self, command):
        """Handle system control command"""
        logger.info(f"Executing system control: {command}")

        success = self.app_launcher.execute_system_command(command)

        if success:
            response = f"Adjusting system settings."
            self.speech_processor.speak_async(response)
            logger.info(f"Successfully executed: {command}")
            return response
        else:
            response = "I couldn't execute that command."
            self.speech_processor.speak_async(response)
            logger.warning(f"Failed to execute: {command}")
            return response

    def _handle_conversation(self, user_input):
        """Handle general conversation"""
        logger.info("Handling as general conversation")

        # Get LLM response
        response = self.llm_handler.generate_response(user_input)

        # Speak response asynchronously
        self.speech_processor.speak_async(response)

        return response

    def handle_time_request(self):
        """Handle time request"""
        time_str = self._get_time()
        response = f"The time is {time_str}."

        self.speech_processor.speak_async(response)
        return response

    def end_conversation(self):
        """End the conversation session"""
        self.is_active = False
        farewell = "Powering down, Sir."

        logger.info("Ending conversation")
        self.speech_processor.speak(farewell)

        return farewell

    def is_idle(self):
        """Check if conversation has been idle too long"""
        if not self.is_active or not self.last_interaction_time:
            return False

        elapsed = (datetime.now() - self.last_interaction_time).total_seconds()
        return elapsed > IDLE_TIMEOUT

    @staticmethod
    def _get_time():
        """Get current time as formatted string"""
        now = datetime.now()
        return now.strftime("%I:%M %p")  # e.g., "03:45 PM"

    def cleanup(self):
        """Clean up resources"""
        logger.info("Conversation Manager cleaned up")


# Demo/testing function
if __name__ == "__main__":
    print("Conversation Manager module loaded")
    print("Use with main.py for full integration")
