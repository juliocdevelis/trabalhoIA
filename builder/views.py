import json
import re

from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_POST
from django.urls import reverse

from .models import GeneratedSite
from .services.ai_agent import generate_website


def home(request):
    sites = GeneratedSite.objects.all().order_by("-created_at")
    return render(request, "builder/home.html", {"sites": sites})


def chat(request):
    return render(request, "builder/chat.html")


def clean_ai_json_response(text):
    """
    Limpa respostas da IA caso venham com markdown.
    Exemplo:
    ```json
    {...}
    ```
    """
    text = str(text).strip()

    text = re.sub(r"^```json\s*", "", text)
    text = re.sub(r"^```\s*", "", text)
    text = re.sub(r"\s*```$", "", text)

    return text.strip()


def extract_generated_site_data(generated):
    """
    Aceita diferentes formatos de resposta do agente:
    1. dict: {"title": "...", "html": "...", "css": "..."}
    2. string JSON: '{"title": "...", "html": "...", "css": "..."}'
    3. objeto com atributos: generated.title, generated.html, generated.css
    4. objeto do Agno com .content
    """

    title = "Site Gerado"
    html = ""
    css = ""

    if hasattr(generated, "content"):
        generated = generated.content

    # Caso 1: dicionário
    if isinstance(generated, dict):
        title = generated.get("title", "Site Gerado")
        html = generated.get("html", "")
        css = generated.get("css", "")

    # Caso 2: string ou JSON em texto
    elif isinstance(generated, str):
        clean_text = clean_ai_json_response(generated)

        try:
            data = json.loads(clean_text)

            title = data.get("title", "Site Gerado")
            html = data.get("html", "")
            css = data.get("css", "")

        except json.JSONDecodeError:
            # Se não for JSON, tenta usar a própria resposta como HTML
            title = "Site Gerado"
            html = clean_text
            css = ""

    # Caso 3: objeto com atributos
    else:
        title = getattr(generated, "title", "Site Gerado")
        html = getattr(generated, "html", "")
        css = getattr(generated, "css", "")

    return {
        "title": title,
        "html": html,
        "css": css,
    }


@require_POST
def chat_api(request):
    prompt = request.POST.get("prompt", "").strip()

    if not prompt:
        return JsonResponse(
            {"success": False, "error": "Prompt é obrigatório."},
            status=400
        )

    try:
        generated = generate_website(prompt)

        data = extract_generated_site_data(generated)

        title = data["title"]
        html = data["html"]
        css = data["css"]

        if not html:
            return JsonResponse(
                {
                    "success": False,
                    "error": (
                        "A IA não retornou HTML válido. "
                        f"Resposta recebida: {str(generated)[:500]}"
                    ),
                },
                status=500
            )

        site = GeneratedSite.objects.create(
            title=title,
            prompt=prompt,
            html_content=html,
            css_content=css,
            status="Published"
        )

        site_url = reverse("render_site", kwargs={"slug": site.slug})

        return JsonResponse(
            {
                "success": True,
                "title": site.title,
                "slug": site.slug,
                "site_url": site_url,
            }
        )

    except ValueError as ve:
        return JsonResponse(
            {"success": False, "error": str(ve)},
            status=400
        )

    except Exception as e:
        return JsonResponse(
            {
                "success": False,
                "error": f"Erro interno ao gerar o site: {str(e)}",
            },
            status=500
        )


def render_site(request, slug):
    site = get_object_or_404(GeneratedSite, slug=slug)

    html = site.html_content or ""
    css = site.css_content or ""

    if "</head>" in html:
        final_html = html.replace("</head>", f"<style>{css}</style></head>")

    else:
        final_html = f"""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{site.title}</title>
    <style>
        {css}
    </style>
</head>
<body>
    {html}
</body>
</html>
"""

    return HttpResponse(final_html)