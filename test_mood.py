import unittest
from unittest.mock import MagicMock, patch
import sys
import os

# Add current directory to path
sys.path.append(os.getcwd())

from ai_logic import analyze_mood, ask_venom_brain
from companion_state import CompanionState

class TestMoodTracking(unittest.TestCase):
    @patch('ai_logic.model')
    def test_analyze_mood(self, mock_model):
        # Mock Gemini response for mood analysis
        # Case 1: User is Sad -> Expect SUPPORTIVE or OPTIMISTIC
        mock_response = MagicMock()
        mock_response.text = "SUPPORTIVE"
        mock_model.generate_content.return_value = mock_response
        
        current_mood = "NEUTRAL"
        user_input = "I am feeling really down today."
        
        new_mood = analyze_mood(user_input, current_mood)
        
        self.assertEqual(new_mood, "SUPPORTIVE")
        # Verify prompt contained new rules
        args, _ = mock_model.generate_content.call_args
        self.assertIn("If user is SAD/NEGATIVE -> Be SUPPORTIVE or OPTIMISTIC", args[0])

    @patch('ai_logic.model')
    def test_ask_venom_brain_with_mood(self, mock_model):
        # Mock Gemini response for conversation
        mock_response = MagicMock()
        mock_response.text = "That is wonderful to hear!"
        mock_model.generate_content.return_value = mock_response
        
        response = ask_venom_brain("I am happy", mode="CONVERSATION", current_mood="HAPPY")
        
        self.assertEqual(response, "That is wonderful to hear!")
        # Verify prompt contained mood instruction
        args, _ = mock_model.generate_content.call_args
        self.assertIn("Your current emotional state is: HAPPY", args[0])

if __name__ == '__main__':
    unittest.main()
