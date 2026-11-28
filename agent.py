
from tavily import TavilyClient


def study_agent(
    client,
    model,
    question,
    document_text,
    use_web=False,
    tavily_key=None
):
    sources = []
    web_context = ""

    # ---------- WEB RESEARCH ----------
    if use_web and tavily_key:
        try:
            search_client = TavilyClient(api_key=tavily_key)

            search_query = (
                f"{question}\n"
                f"Document context: {document_text[-700:]}"
            )

            search_results = search_client.search(
                query=search_query,
                search_depth="basic",
                max_results=3
            )

            sources = search_results.get("results", [])

            web_context = "\n\n".join(
                f"Title: {item.get('title', '')}\n"
                f"URL: {item.get('url', '')}\n"
                f"Content: {item.get('content', '')[:800]}"
                for item in sources
            )

        except Exception:
            sources = []
            web_context = ""

    # ---------- PROMPT ----------
    prompt = f"""
You are an expert college study assistant.

Answer the student's question using the uploaded document
wherever relevant.

Instructions:
- Give clear, exam-ready explanations.
- Use simple language for difficult concepts.
- Include examples when useful.
- Use headings and bullet points when appropriate.
- Do not invent information from the document.
- Distinguish document information from outside knowledge.
- Admit uncertainty when information is insufficient.

DOCUMENT:
{document_text}

WEB RESEARCH:
{web_context}

QUESTION:
{question}
"""

    # ---------- GEMINI STREAMING ----------
    response_stream = client.models.generate_content_stream(
        model=model,
        contents=prompt
    )

    def answer_generator():
        for chunk in response_stream:
            if chunk.text:
                yield chunk.text

    return answer_generator(), sources
