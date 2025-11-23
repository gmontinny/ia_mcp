import openai
import google.generativeai as genai
from typing import List, Dict, Optional
from .config import settings

class AIClients:
    def __init__(self):
        # Configurar OpenAI
        if settings.openai_api_key and settings.openai_api_key != "sk-placeholder":
            self.openai_client = openai.OpenAI(api_key=settings.openai_api_key)
        else:
            self.openai_client = None
        
        # Configurar Gemini
        if settings.gemini_api_key and settings.gemini_api_key != "placeholder":
            genai.configure(api_key=settings.gemini_api_key)
            self.gemini_model = genai.GenerativeModel('gemini-pro')
        else:
            self.gemini_model = None
    
    async def query_openai(self, prompt: str, context: Optional[str] = None) -> str:
        """Consulta OpenAI GPT-4o-mini"""
        if not self.openai_client:
            return "OpenAI não configurado. Configure OPENAI_API_KEY no .env"
        
        messages = [{"role": "system", "content": "Você é um assistente especializado em análise de documentos."}]
        
        if context:
            messages.append({"role": "system", "content": f"Contexto: {context}"})
        
        messages.append({"role": "user", "content": prompt})
        
        response = self.openai_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            max_tokens=1000,
            temperature=0.7
        )
        
        return response.choices[0].message.content
    
    async def query_gemini(self, prompt: str, context: Optional[str] = None) -> str:
        """Consulta Gemini Pro"""
        if not self.gemini_model:
            return "Gemini não configurado. Configure GEMINI_API_KEY no .env"
        
        full_prompt = prompt
        if context:
            full_prompt = f"Contexto: {context}\n\nPergunta: {prompt}"
        
        response = self.gemini_model.generate_content(full_prompt)
        return response.text
    
    async def compare_responses(self, prompt: str, context: Optional[str] = None) -> Dict[str, str]:
        """Compara respostas de ambos os modelos"""
        openai_response = await self.query_openai(prompt, context)
        gemini_response = await self.query_gemini(prompt, context)
        
        return {
            "openai": openai_response,
            "gemini": gemini_response,
            "prompt": prompt,
            "context_provided": bool(context)
        }