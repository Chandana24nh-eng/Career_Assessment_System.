class DialogueManager:
    """Manager for controlling conversation flow and context"""

    def __init__(self):
        """Initialize the dialogue manager"""
        self.conversation_history = []
        self.current_context = {}

    def update_context(self, user_message, bot_response):
        """
        Update conversation context

        Args:
            user_message (str): User's message
            bot_response (str): Bot's response
        """
        self.conversation_history.append({
            'user': user_message,
            'bot': bot_response
        })

        # Keep only the last 10 interactions
        if len(self.conversation_history) > 10:
            self.conversation_history.pop(0)

    def get_context(self):
        """
        Get current conversation context

        Returns:
            dict: Current context information
        """
        return {
            'history': self.conversation_history,
            'current_context': self.current_context
        }

    def set_context_variable(self, key, value):
        """
        Set a context variable

        Args:
            key (str): Variable name
            value (any): Variable value
        """
        self.current_context[key] = value

    def get_context_variable(self, key, default=None):
        """
        Get a context variable

        Args:
            key (str): Variable name
            default (any): Default value if key not found

        Returns:
            any: Variable value or default
        """
        return self.current_context.get(key, default)

    def determine_intent(self, user_message):
        """
        Determine user intent from message

        Args:
            user_message (str): User's message

        Returns:
            str: Intent category
        """
        message = user_message.lower()

        if any(word in message for word in ['hello', 'hi', 'hey']):
            return 'greeting'
        elif 'skill' in message:
            return 'skills'
        elif any(word in message for word in ['job', 'role', 'career']):
            return 'career'
        elif any(word in message for word in ['improve', 'learn', 'better', 'weak']):
            return 'improvement'
        elif any(word in message for word in ['result', 'score', 'performance']):
            return 'results'
        else:
            return 'general'

# Singleton instance
dialogue_manager = DialogueManager()