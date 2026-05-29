import os
from pydantic import BaseModel, Field
from agno.agent import Agent

class WebsiteSchema(BaseModel):
    title: str = Field(description="O título ou nome do site, apropriado para o tipo de negócio.")
    html: str = Field(description="A estrutura HTML5 completa do site (toda a estrutura contida nas tags html, incluindo head e body se necessário). Use tags semânticas modernas.")
    css: str = Field(description="O CSS completo para estilizar a estrutura HTML do site, com variáveis CSS, layouts flexbox/grid responsivos e design moderno de alta fidelidade visual.")

def get_website_agent():
    gemini_key = os.getenv("GEMINI_API_KEY")
    openai_key = os.getenv("OPENAI_API_KEY")

    print(gemini_key + "teste")
    
    if gemini_key:
        from agno.models.google import Gemini
        model = Gemini(id="gemini-2.0-flash")
    elif openai_key:
        from agno.models.openai import OpenAIChat
        model = OpenAIChat(id="gpt-4o")
    else:
        raise ValueError("Nenhuma chave de API configurada no arquivo `.env`. Por favor, configure a variável `GEMINI_API_KEY` ou `OPENAI_API_KEY` para ativar o agente de IA.")
        
    return Agent(
        model=model,
        output_schema=WebsiteSchema,
        instructions=[
            "Você é um construtor de sites profissional de alta fidelidade.",
            "Sua tarefa é ler a descrição do usuário e gerar um site completo, moderno, elegante e responsivo.",
            "O HTML gerado deve ser limpo e semantico. Ele deve conter os textos reais completos (nada de placeholders ou Lorem Ipsum).",
            "Toda a estilização (cores, tipografia, grid, flexbox, responsividade, animações) deve estar contida unicamente no campo css.",
            "Crie um layout harmônico correspondente ao nicho solicitado. Se for 'Premium', use sombras suaves, bordas arredondadas e fontes elegantes.",
            "No HTML, use tags como <header>, <section>, <main>, <footer class='site-footer'> e classes descritivas.",
            "Garanta que o site gerado tenha uma aparência profissional e esteja pronto para uso."
        ]
    )

def generate_website(prompt: str):
    agent = get_website_agent()
    # Executa o agente obtendo a saída estruturada
    response = agent.run(f"Crie um site completo para: {prompt}")
    
    # O conteúdo retornado será uma instância de WebsiteSchema graças ao output_schema
    if response and response.content:
        return response.content
    else:
        raise RuntimeError("Não foi possível obter uma resposta válida do agente de IA.")
