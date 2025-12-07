import unittest
from unittest.mock import MagicMock, patch
import sys
import os

# Add current directory to path
sys.path.append(os.getcwd())

from ai_logic import ask_venom_brain
from companion_state import CompanionState

class TestCharacterSwitching(unittest.TestCase):
    @patch('ai_logic.model')
    def test_ask_venom_brain_with_character(self, mock_model):
        # Mock Gemini response
        mock_response = MagicMock()
        mock_response.text = "Hello son."
        mock_model.generate_content.return_value = mock_response
        
        response = ask_venom_brain("Hi dad", mode="CONVERSATION", current_character="FATHER")
        
        self.assertEqual(response, "Hello son.")
        # Verify prompt contained character instruction
        args, _ = mock_model.generate_content.call_args
        self.assertIn("CHARACTER: You are a stoic, wise, and protective father figure", args[0])

if __name__ == '__main__':
    unittest.main()
