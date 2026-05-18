"""
Gemini API client with automatic key rotation for rate limit handling.
Supports multiple API keys and rotates through them on rate limit errors.
"""
import os
import time
import google.generativeai as genai
from typing import Optional

class GeminiClient:
    """Manages multiple Gemini API keys with automatic rotation."""
    
    def __init__(self):
        # Load all available API keys
        self.api_keys = []
        for i in range(1, 10):  # Support up to 9 keys
            key = os.getenv(f"GEMINI_API_KEY_{i}")
            if key and key != f"mock_gemini_key_{i}":
                self.api_keys.append(key)
        
        if not self.api_keys:
            print("⚠️  WARNING: No valid Gemini API keys found. Using mock mode.")
            self.api_keys = ["mock_key"]
        
        self.current_key_index = 0
        
        # Use multiple models to distribute rate limit load
        self.models = [
            "gemini-3-flash-preview",
            "gemini-2.5-flash",
            "gemini-2.0-flash",
            "gemini-flash-latest"
        ]
        self.current_model_index = 0
        
        self.retry_delay = 2  # seconds
        self.max_retries = len(self.api_keys) * 2  # Try each key twice
        
        print(f"✓ Gemini client initialized with {len(self.api_keys)} API key(s)")
        print(f"✓ Using {len(self.models)} models for rotation: {', '.join(self.models)}")
    
    def _get_current_key(self) -> str:
        """Get the current API key."""
        return self.api_keys[self.current_key_index]
    
    def _rotate_key(self):
        """Rotate to the next API key and Model."""
        self.current_key_index = (self.current_key_index + 1) % len(self.api_keys)
        # Also rotate the model to bypass per-model rate limits
        self.current_model_index = (self.current_model_index + 1) % len(self.models)
        
        print(f"🔄 Rotated to API key #{self.current_key_index + 1} and Model '{self.models[self.current_model_index]}'")
    
    def _configure_genai(self):
        """Configure the genai library with current API key."""
        genai.configure(api_key=self._get_current_key())
    
    def generate_content(self, prompt: str, temperature: float = 0.7) -> Optional[str]:
        """
        Generate content using Gemini with automatic key rotation on rate limits.
        
        Args:
            prompt: The prompt to send to Gemini
            temperature: Sampling temperature (0.0 to 1.0)
            
        Returns:
            Generated text or None if all keys exhausted
        """
        for attempt in range(self.max_retries):
            try:
                self._configure_genai()
                current_model = self.models[self.current_model_index]
                
                model = genai.GenerativeModel(
                    current_model,
                    generation_config={"temperature": temperature}
                )
                response = model.generate_content(prompt)
                return response.text
                
            except Exception as e:
                error_msg = str(e).lower()
                
                # Check if it's a rate limit error
                if "quota" in error_msg or "rate limit" in error_msg or "429" in error_msg:
                    print(f"⚠️  Rate limit hit on key #{self.current_key_index + 1}: {error_msg}")
                    self._rotate_key()
                    time.sleep(self.retry_delay)
                    continue
                
                # Check if it's an API key error
                elif "api key" in error_msg or "invalid" in error_msg or "401" in error_msg:
                    print(f"⚠️  Invalid API key #{self.current_key_index + 1}")
                    self._rotate_key()
                    continue
                
                # Other errors - log and retry with next key
                else:
                    print(f"⚠️  Error with key #{self.current_key_index + 1}: {e}")
                    if attempt < self.max_retries - 1:
                        self._rotate_key()
                        time.sleep(self.retry_delay)
                        continue
                    else:
                        print(f"❌ All API keys exhausted after {attempt + 1} attempts")
                        return None
        
        print(f"❌ Failed to generate content after {self.max_retries} attempts")
        return None


# Global singleton instance
_gemini_client: Optional[GeminiClient] = None

def get_gemini_client() -> GeminiClient:
    """Get or create the global Gemini client instance."""
    global _gemini_client
    if _gemini_client is None:
        _gemini_client = GeminiClient()
    return _gemini_client
