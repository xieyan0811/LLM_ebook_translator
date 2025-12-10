"""
Configuration Management Module
"""
import os
from dotenv import load_dotenv


class Config:
    
    def __init__(self, env_file=None):
        if env_file:
            load_dotenv(env_file)
        else:
            load_dotenv()
        
        self._setup_proxy()
        
        self.api_key = os.getenv('OPENAI_API_KEY')
        self.api_base = os.getenv('OPENAI_BASE_URL', 'https://api.openai.com/v1')
        self.model_name = os.getenv('OPENAI_MODEL', 'gpt-4o-mini')
        
        if not self.api_key:
            raise ValueError(
                "API Key not found!\n"
                "Please set environment variable OPENAI_API_KEY,\n"
                "or configure in .env file."
            )
    
    def _setup_proxy(self):
        """Configure HTTP/HTTPS proxy"""
        if os.getenv('HTTP_PROXY'):
            os.environ['HTTP_PROXY'] = os.getenv('HTTP_PROXY')
        if os.getenv('HTTPS_PROXY'):
            os.environ['HTTPS_PROXY'] = os.getenv('HTTPS_PROXY')
    
    def get_translator_params(self):
        return {
            'api_key': self.api_key,
            'api_base': self.api_base,
            'model_name': self.model_name
        }
    
    def display(self):
        """Display current configuration"""
        print("Current Configuration:")
        print(f"  API Endpoint: {self.api_base}")
        print(f"  Model: {self.model_name}")
        print(f"  API Key: {self.api_key[:10]}...{self.api_key[-4:]}" if len(self.api_key) > 14 else f"  API Key: {self.api_key}")
        
        if os.getenv('HTTP_PROXY'):
            print(f"  HTTP Proxy: {os.getenv('HTTP_PROXY')}")
        if os.getenv('HTTPS_PROXY'):
            print(f"  HTTPS Proxy: {os.getenv('HTTPS_PROXY')}")
