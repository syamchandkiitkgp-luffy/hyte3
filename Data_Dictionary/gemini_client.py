import requests
import time
from config import API_KEYS, MODELS
import sys
import os

# Add parent directory to path to find observability if needed
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.append(parent_dir)

try:
    from observability import trace_llm_call
except ImportError:
    # Fallback if observability not found (e.g. standalone run)
    def trace_llm_call(name):
        def decorator(f): return f
        return decorator

class GeminiClient:
    """Client for interacting with Gemini API with rate limit handling and API key failover."""
    
    def __init__(self):
        self.current_model_index = 0
        self.current_api_key_index = 0
        self.models = MODELS
        self.api_keys = API_KEYS
    
    def get_url(self, model_name, api_key):
        """Generate API URL for a specific model and API key."""
        return f'https://generativelanguage.googleapis.com/v1/models/{model_name}:generateContent?key={api_key}'

    def get_embedding_url(self, model_name, api_key):
        """Generate API URL for embeddings. Note: v1beta is often required for specific embedding models."""
        return f'https://generativelanguage.googleapis.com/v1beta/models/{model_name}:embedContent?key={api_key}'
    
    @trace_llm_call("GeminiClient")
    def call(self, prompt, generation_config=None):
        """
        Call Gemini API with automatic model and API key rotation on rate limits.
        """
        headers = {'Content-Type': 'application/json'}
        data = {
            "contents": [{"parts": [{"text": prompt}]}]
        }
        
        if generation_config:
            data['generationConfig'] = generation_config
        
        total_attempts = 0
        max_total_attempts = len(self.models) * len(self.api_keys) * 2
        rate_limited_combinations = set()
        
        while total_attempts < max_total_attempts:
            api_key = self.api_keys[self.current_api_key_index]
            model_name = self.models[self.current_model_index]
            combination_key = f"{self.current_api_key_index}_{self.current_model_index}"
            
            if combination_key in rate_limited_combinations:
                self._rotate_to_next_combination()
                total_attempts += 1
                continue
            
            url = self.get_url(model_name, api_key)
            
            try:
                response = requests.post(url, headers=headers, json=data, timeout=120)
                
                if response.status_code == 429:
                    print(f"[WARN] Rate limit hit for {model_name} with API Key #{self.current_api_key_index + 1}")
                    rate_limited_combinations.add(combination_key)
                    self._rotate_to_next_combination()
                    total_attempts += 1
                    time.sleep(1)
                    continue
                    
                response.raise_for_status()
                result = response.json()
                
                if 'candidates' in result and result['candidates']:
                    print(f"[SUCCESS] Success with {model_name} using API Key #{self.current_api_key_index + 1}")
                    
                    # Update span with actual model used
                    try:
                        from opentelemetry import trace
                        span = trace.get_current_span()
                        if span and span.is_recording():
                            span.set_attribute("llm.model_name", model_name)
                            span.set_attribute("llm.api_key_index", self.current_api_key_index)
                    except ImportError:
                        pass
                        
                    return result['candidates'][0]['content']['parts'][0]['text'].strip()
                else:
                    return ""
                    
            except Exception as e:
                print(f"Error calling Gemini API with {model_name}: {e}")
                self._rotate_to_next_combination()
                total_attempts += 1
                time.sleep(2)
        
        return "Error generating response (All API keys and models failed)"

    def embed(self, text):
        """
        Get embeddings for text using Gemini API.
        Uses 'text-embedding-004' (hardcoded or config).
        """
        headers = {'Content-Type': 'application/json'}
        data = {
            "content": {"parts": [{"text": text}]},
            "model": "models/gemini-embedding-001",
            "output_dimensionality": 768
        }
        
        # Simple retry logic for embeddings (using same key rotation concepts if needed, 
        # but for now reusing the current key structure roughly)
        # Ideally we rotate keys here too.
        
        total_attempts = 0
        max_attempts = len(self.api_keys) * 2 # Try a few keys
        
        while total_attempts < max_attempts:
            api_key = self.api_keys[self.current_api_key_index]
            url = self.get_embedding_url("gemini-embedding-001", api_key)
            
            try:
                # Add timeout to prevent hanging
                response = requests.post(url, headers=headers, json=data, timeout=120)
                 
                if response.status_code == 429:
                    print(f"[WARN] Embedding Rate limit hit. Rotating key...")
                    self._rotate_to_next_combination()
                    total_attempts += 1
                    time.sleep(1)
                    continue
                    
                response.raise_for_status()
                result = response.json()
                
                if 'embedding' in result:
                    return result['embedding']['values']
                else:
                    print(f"Unexpected embedding response format: {result}")
                    return None
                    
            except Exception as e:
                print(f"Error getting embedding: {e}")
                self._rotate_to_next_combination()
                total_attempts += 1
                time.sleep(1)
                
        return None
    
    def _rotate_to_next_combination(self):
        self.current_model_index = (self.current_model_index + 1) % len(self.models)
        if self.current_model_index == 0:
            self.current_api_key_index = (self.current_api_key_index + 1) % len(self.api_keys)

_client = None

def get_client():
    global _client
    if _client is None:
        _client = GeminiClient()
    return _client

def call_gemini(prompt):
    return get_client().call(prompt)

def get_embedding(text):
    return get_client().embed(text)
