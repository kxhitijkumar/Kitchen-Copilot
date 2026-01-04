from crawl4ai import AsyncWebCrawler

async def crawl_recipe(url: str):
    print(f"--- Crawl4AI: Scraping {url} ---")
    try:
        async with AsyncWebCrawler(verbose=True) as crawler:
            # We use 'arun' to fetch the page
            # bypass_headfull=True helps on some Windows environments
            result = await crawler.arun(
                url=url,
                bypass_headful=True 
            )
            
            if result.success:
                # Section 6.2: Noise removal is handled automatically by Crawl4AI's 
                # conversion from HTML to Markdown.
                markdown_content = result.markdown
                print(f"--- Successfully crawled {len(markdown_content)} chars ---")
                return markdown_content[:5000] # Stay within context limits
            else:
                print(f"Crawl4AI failed for {url}: {result.error_message}")
                return ""
    except Exception as e:
        print(f"Crawl4AI Exception for {url}: {str(e)}")
        return ""