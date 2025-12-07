import unittest
from unittest.mock import MagicMock, patch
import sys
import os

# Add current directory to path so we can import audio_io
sys.path.append(os.getcwd())

import audio_io
import speech_recognition as sr

class TestAudioFallback(unittest.TestCase):
    @patch('audio_io.sr.Microphone')
    @patch('audio_io.sr.Recognizer')
    def test_fallback(self, mock_recognizer, mock_microphone):
        # Setup Mock Recognizer
        mock_r_instance = MagicMock()
        mock_recognizer.return_value = mock_r_instance
        
        # Setup Mock Microphone to fail on first init (index 26) and succeed on second (default)
        def side_effect(device_index=None):
            if device_index == 26:
                raise OSError("Mocked Error for Index 26")
            return MagicMock(device_index=None)
            
        mock_microphone.side_effect = side_effect
        
        # Mock _listen_with_source to avoid actual listening
        with patch('audio_io._listen_with_source') as mock_listen_helper:
            mock_listen_helper.return_value = "mocked text"
            
            # Run listen
            result = audio_io.listen(timeout=1)
            
            # Verify
            self.assertEqual(result, "mocked text")
            self.assertEqual(mock_microphone.call_count, 2) # Called twice: once for 26, once for default
            mock_listen_helper.assert_called_once() # Should be called once with the valid source

if __name__ == '__main__':
    unittest.main()
