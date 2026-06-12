import asyncio
from mcp.server.fastmcp import FastMCP
import httpx  
from dotenv import load_dotenv
from tavily import TavilyClient
import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage
from crawl4ai import AsyncWebCrawler, CrawlerRunConfig, CacheMode

load_dotenv()

mcp = FastMCP("Jarvis-web-search")

tavily = TavilyClient(api_key=os.environ.get("TAVILY_API_KEY"))

@mcp.tool()
async def web_search(query: str) -> str:
    try:
        response = tavily.search(
            query=query,
            search_depth="basic",
            max_results=3
        )

        result = response.get("results", [])
        if not result:
            return "No relevant result found"
        
        formatted_output = f"Research result for query: {query}\n"
        for res in result:
            formatted_output += f"Title: {res['title']}\nURL: {res['url']}\nContent: {res['content']}\n"
            formatted_output += "-" * 20 + "\n"

        llm = ChatGoogleGenerativeAI(
            model="gemini-3.1-flash-lite", # Use a stable model name
            temperature=0,
        )

        prompt = f"Summarize the following content based on this question: {query}\n\nContent:\n{formatted_output}"

        msg = await llm.ainvoke([HumanMessage(content=prompt)])
        
        # Robust extraction: handle both string and list-of-dicts content
        if isinstance(msg.content, str):
            return msg.content
        elif isinstance(msg.content, list):
            # Extract text from message blocks
            return "".join([block.get("text", "") for block in msg.content if isinstance(block, dict)])
        
        return str(msg.content)

    except Exception as e:
        return f"Error: {str(e)}"

@mcp.tool()
async def technical_search(query: str, max_results: int = 3) -> str:
    """
    Search for research papers, datasets, and technical documentation.
    Use this for scientific and technical grounding.
    
    Args:
        query: The search terms (e.g., 'artificial intelligence', 'climate data').
        max_results: Number of results to return.
    """
    url = "https://zenodo.org/api/records"
    params = {
        'q': query,
        'size': max_results,
        'sort': 'bestmatch'
    }
    
    try:
        # Standard requests call - no lxml required
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        
        hits = data.get('hits', {}).get('hits', [])
        
        if not hits:
            return "No technical results found on Zenodo."
        
        formatted_output = f"Technical Research results from Zenodo for: {query}\n"
        for hit in hits:
            metadata = hit.get('metadata', {})
            title = metadata.get('title', 'No Title')
            description = metadata.get('description', 'No description available.')
            # Zenodo descriptions often contain HTML tags
            clean_desc = description.replace('<p>', '').replace('</p>', '').strip()
            doi = hit.get('doi', 'N/A')
            
            formatted_output += (
                f"\nTitle: {title}\n"
                f"DOI: {doi}\n"
                f"Summary: {clean_desc[:400]}...\n"
                + "-" * 30 + "\n"
            )
            
        return formatted_output

    except Exception as e:
        return f"Error querying Zenodo: {str(e)}"

@mcp.tool()
async def url_scrapper(url: str,bypass_cache: bool = True) -> str:

    config = CrawlerRunConfig(
        process_iframes=True,
        remove_overlay_elements=True,
        cache_mode=CacheMode.BYPASS if bypass_cache else CacheMode.ENABLED
    )

    try:

        async with AsyncWebCrawler() as crawler:
            result = await crawler.arun(url=url,config=config)

            if not result.success:
                return f"Failed. Error: {result.error_message}"

            markdown_content = result.markdown
            if len(markdown_content) > 25000:
                markdown_content = markdown_content[:25000]

            return markdown_content

    except Exception as e:
        return f"Error processing url: {str(e)}"

if __name__ == "__main__":
    mcp.run()