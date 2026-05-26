from langchain.tools import tool
import requests
from bs4 import BeautifulSoup
from tavily import TavilyClient
import os
from dotenv import load_dotenv
load_dotenv()
from rich import print


tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

@tool
def web_search(query: str) -> str:
    """
    Search the web for recent, reliable information.
    Returns results in clean Markdown format: Numbered Title, URL, Snippet.
    """
    results = tavily.search(query=query, max_results=5)

    out = []

    for i, r in enumerate(results['results'], start=1):
        out.append(
            f"### {i}. **{r['title']}**\n"
            f"- **URL:** {r['url']}\n"
            f"- **Snippet:** {r['content'][:300]}..."
        )

    return "\n\n".join(out)




@tool
def scrape_url(url : str) -> str:
    """This Function Scrape url and return clean text content from a given url for deep reading."""

    try:
        res = requests.get(url,timeout=8, headers={"User-Agent": "Mozilla/5.0"})
        soup = BeautifulSoup(res.text , "html.parser")
        for tag in soup(["script","style", "nav", "footer"]):
            tag.decompose()
        return soup.get_text(separator="", strip=True)[:3000]    

    except Exception as e:
        return f"Could Scrape URL: {str(e)}"  

