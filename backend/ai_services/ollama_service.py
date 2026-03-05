"""
Ollama Service for Local AI Processing
Replaces OpenAI API with local Ollama instance
"""
import requests
import json
from typing import Dict, Any, Optional


class OllamaService:
    """Service for interacting with local Ollama AI"""
    
    def __init__(self, model_name: str = "llama3.2", base_url: str = "http://localhost:11434"):
        self.model_name = model_name
        self.base_url = base_url
        self.api_url = f"{base_url}/api/generate"
        self.chat_url = f"{base_url}/api/chat"
    
    def generate_response(self, prompt: str, context: Optional[str] = None, conversation_history: list = None) -> Dict[str, Any]:
        """Generate AI response using Ollama"""
        
        # Build system prompt for supply chain context
        system_prompt = """You are SupplyMind AI, an intelligent assistant for supply chain management. 
        You help with inventory management, demand forecasting, risk assessment, and supplier analytics.
        Provide concise, professional responses based on the data available."""
        
        # Prepare the full prompt with context
        full_prompt = f"""{system_prompt}

Context: {context or 'General supply chain operations'}

User Question: {prompt}

Please provide a helpful, professional response about supply chain management."""
        
        try:
            payload = {
                "model": self.model_name,
                "prompt": full_prompt,
                "stream": False,
                "options": {
                    "temperature": 0.7,
                    "num_predict": 1000,
                    "top_p": 0.9,
                    "top_k": 40
                }
            }
            
            response = requests.post(
                self.api_url,
                json=payload,
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                return {
                    "response": result.get("response", "").strip(),
                    "model": self.model_name,
                    "status": "success",
                    "done": result.get("done", True),
                    "total_duration": result.get("total_duration", 0),
                    "load_duration": result.get("load_duration", 0),
                    "prompt_eval_count": result.get("prompt_eval_count", 0),
                    "eval_count": result.get("eval_count", 0)
                }
            else:
                return {
                    "response": f"Error: Ollama returned status {response.status_code}",
                    "model": self.model_name,
                    "status": "error",
                    "error_details": response.text
                }
                
        except requests.exceptions.ConnectionError:
            return {
                "response": "Error: Cannot connect to Ollama. Please ensure Ollama is running with 'ollama serve'",
                "model": self.model_name,
                "status": "error",
                "error_type": "connection"
            }
        except requests.exceptions.Timeout:
            return {
                "response": "Error: Ollama request timed out. The model may be loading or the query is too complex.",
                "model": self.model_name,
                "status": "error",
                "error_type": "timeout"
            }
        except Exception as e:
            return {
                "response": f"Error generating response: {str(e)}",
                "model": self.model_name,
                "status": "error",
                "error_type": "unknown"
            }
    
    def chat(self, messages: list, system: str = None) -> Dict[str, Any]:
        """Chat completion using Ollama chat API"""
        
        try:
            payload = {
                "model": self.model_name,
                "messages": messages,
                "stream": False,
                "options": {
                    "temperature": 0.7,
                    "num_predict": 1000
                }
            }
            
            if system:
                payload["system"] = system
            
            response = requests.post(
                self.chat_url,
                json=payload,
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                message = result.get("message", {})
                return {
                    "response": message.get("content", "").strip(),
                    "role": message.get("role", "assistant"),
                    "model": self.model_name,
                    "status": "success"
                }
            else:
                return {
                    "response": f"Error: {response.status_code}",
                    "model": self.model_name,
                    "status": "error"
                }
                
        except Exception as e:
            return {
                "response": f"Error in chat: {str(e)}",
                "model": self.model_name,
                "status": "error"
            }
    
    def health_check(self) -> Dict[str, Any]:
        """Check if Ollama is running and available"""
        try:
            # Try to get list of models
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                models = data.get("models", [])
                
                # Check if our model is available
                model_available = any(
                    m.get("name", "").startswith(self.model_name) or 
                    m.get("model", "").startswith(self.model_name)
                    for m in models
                )
                
                return {
                    "status": "healthy",
                    "service": "ollama",
                    "model": self.model_name,
                    "model_available": model_available,
                    "available_models": [m.get("name", m.get("model", "unknown")) for m in models],
                    "base_url": self.base_url
                }
            else:
                return {
                    "status": "unhealthy",
                    "service": "ollama",
                    "error": f"HTTP {response.status_code}",
                    "base_url": self.base_url
                }
                
        except requests.exceptions.ConnectionError:
            return {
                "status": "offline",
                "service": "ollama",
                "error": "Cannot connect to Ollama server",
                "base_url": self.base_url,
                "suggestion": "Run 'ollama serve' to start the server"
            }
        except Exception as e:
            return {
                "status": "error",
                "service": "ollama",
                "error": str(e),
                "base_url": self.base_url
            }
    
    def list_models(self) -> Dict[str, Any]:
        """List available models in Ollama"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                models = data.get("models", [])
                
                return {
                    "status": "success",
                    "models": [
                        {
                            "name": m.get("name", m.get("model", "unknown")),
                            "size": m.get("size", 0),
                            "modified_at": m.get("modified_at", "")
                        }
                        for m in models
                    ],
                    "count": len(models)
                }
            else:
                return {
                    "status": "error",
                    "error": f"HTTP {response.status_code}"
                }
                
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }
    
    def pull_model(self, model_name: str = None) -> Dict[str, Any]:
        """Pull a model from Ollama (requires ollama pull command)"""
        import subprocess
        
        model = model_name or self.model_name
        
        try:
            result = subprocess.run(
                ["ollama", "pull", model],
                capture_output=True,
                text=True,
                timeout=300  # 5 minutes timeout for large models
            )
            
            if result.returncode == 0:
                return {
                    "status": "success",
                    "message": f"Model {model} pulled successfully",
                    "output": result.stdout
                }
            else:
                return {
                    "status": "error",
                    "message": f"Failed to pull model {model}",
                    "error": result.stderr
                }
                
        except subprocess.TimeoutExpired:
            return {
                "status": "timeout",
                "message": f"Model pull timed out for {model}"
            }
        except FileNotFoundError:
            return {
                "status": "error",
                "message": "Ollama command not found. Is Ollama installed?"
            }
        except Exception as e:
            return {
                "status": "error",
                "message": str(e)
            }


# Global instance for easy access
ollama_service = OllamaService()


def get_ollama_response(prompt: str, context: str = None, model: str = "llama2") -> str:
    """Convenience function to get Ollama response"""
    service = OllamaService(model_name=model)
    result = service.generate_response(prompt, context)
    
    if result["status"] == "success":
        return result["response"]
    else:
        return f"Error: {result.get('response', 'Unknown error')}"
