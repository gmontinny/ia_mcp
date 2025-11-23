import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_health():
    """Testa endpoint de saúde"""
    response = requests.get(f"{BASE_URL}/health")
    print(f"Health Check: {response.json()}")

def test_process_pdf():
    """Testa processamento de PDF"""
    pdf_path = "dados/RASEAM-2025-FINAL-WEB.pdf"
    response = requests.post(f"{BASE_URL}/process-pdf", 
                           params={"pdf_path": pdf_path})
    print(f"Process PDF: {response.json()}")

def test_search():
    """Testa busca de documentos"""
    data = {
        "query": "RASEAM 2025",
        "limit": 3,
        "use_ai": "both"
    }
    response = requests.post(f"{BASE_URL}/search", json=data)
    result = response.json()
    print(f"Search Results: {len(result.get('results', []))} documentos encontrados")
    if 'ai_response' in result:
        print("Respostas da IA disponíveis")

def test_ai_query():
    """Testa consulta direta à IA"""
    data = {
        "prompt": "Qual é o tema principal do documento?",
        "use_context": True,
        "model": "both"
    }
    response = requests.post(f"{BASE_URL}/ai-query", json=data)
    result = response.json()
    print(f"AI Query: Respostas recebidas de {len(result.get('response', {}))} modelos")

if __name__ == "__main__":
    print("🧪 Testando API MCP PDF Processor...")
    
    try:
        test_health()
        time.sleep(1)
        
        test_process_pdf()
        time.sleep(2)
        
        test_search()
        time.sleep(1)
        
        test_ai_query()
        
        print("✅ Todos os testes concluídos!")
        
    except requests.exceptions.ConnectionError:
        print("❌ Erro: API não está rodando. Execute 'python main.py' primeiro.")
    except Exception as e:
        print(f"❌ Erro nos testes: {e}")