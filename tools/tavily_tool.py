from tavily import TavilyClient
import  os
from urllib.parse import urlparse
from dotenv import load_dotenv

load_dotenv()

client = TavilyClient(
    api_key = os.environ.get("TAVILY_API_KEY")
)


def tavily_search(query):
    response = client.search(
        query = query,
        max_results = 5
    )

    results = []
    sources = []

    for i, r in enumerate(response["results"], 1):
        title = r.get("title") or "Unknown"
        url = r.get("url") or ""
        snippet = (r.get("content") or "").strip()

        parsed_url = urlparse(url)
        has_valid_url = (
            parsed_url.scheme in {"http", "https"}
            and parsed_url.netloc
            and not any(character.isspace() for character in url)
        )
        if has_valid_url:
            sources.append({"title": title, "url": url})

        if len(snippet) > 300:
            snippet = snippet[:300].rsplit(" ", 1)[0] + "..."

        result = f"{i}. **{title}**"
        if has_valid_url:
            result += f"\n   {url}"
        if snippet:
            result += f"\n   {snippet}"
        results.append(result)

    return {"content": "\n\n".join(results), "sources": sources}