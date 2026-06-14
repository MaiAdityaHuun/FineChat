import aiohttp
import asyncio
# import validators  <- Remove validators import
from newspaper import Article
from urllib.parse import urlparse # <- Import urllib.parse


async def fetch_article(url, session):
    """Fetch and parse an article asynchronously."""
    article = Article(url, fetch_images=False)
    try:
        async with session.get(url, timeout=10) as response:
            if response.status != 200:
                return f"Error fetching article: HTTP {response.status} for {url}", url

        article.download()
        article.parse()
        if article.download_state != 2:
            return f"Error fetching article: Download failed for {url}", url
        return article.text, url
    except Exception as e:
        return f"Error fetching article: {str(e)}", url

async def process_articles_async(urls):
    """Process multiple articles asynchronously."""
    async with aiohttp.ClientSession() as session:
        tasks = [fetch_article(url, session) for url in urls]
        return await asyncio.gather(*tasks)

def validate_urls(urls):
    """Validate URLs and return valid and invalid lists.
    Uses urllib.parse for validation to handle long URLs.
    Note: This validation is more lenient than validators.url, especially regarding
    spaces and URL length.
    """
    valid_urls, invalid_urls = [], []
    for url in urls:
        try:
            result = urlparse(url)
            if all([result.scheme, result.netloc]): # Check for scheme and netloc
                valid_urls.append(url)
            else:
                invalid_urls.append(url)
        except:
            invalid_urls.append(url) # If parsing fails, consider it invalid
    return valid_urls, invalid_urls