from datetime import datetime
import time
import aiohttp
import asyncio
import xml.etree.ElementTree as ET
import anthropic
import dotenv

from attr import dataclass

dotenv.load_dotenv()

RSS_FEEDS = {
    "Hacker News":   "https://news.ycombinator.com/rss",
    "BBC Tech":      "http://feeds.bbci.co.uk/news/technology/rss.xml",
    # "Reuters Tech":  "https://feeds.reuters.com/reuters/technologyNews",
    "Ars Technica":  "http://feeds.arstechnica.com/arstechnica/index",
    "The Verge":     "https://www.theverge.com/rss/index.xml",
}

MAX_NUMBER_OF_FEEDS = 3
MODEL = "claude-sonnet-4-5"

@dataclass
class FeedResult:
    source: str
    headlines: list[str]
    error: str | None = None

async def fetch_feed(client: aiohttp.ClientSession, name: str, url: str):
    try:
        async with client.get(url) as response:
            response.raise_for_status()
            text = await response.text()

        root = ET.fromstring(text)

        ns = {"atom": "http://www.w3.org/2005/Atom"}
        items = root.findall(".//item") or root.findall(".//atom:entry", ns)

        headlines = []
        for item in items[:MAX_NUMBER_OF_FEEDS]:
            title = (
                item.findtext('title') or
                item.findtext('atom:title') or
                ""
            )

            if title:
                headlines.append(title)

        return FeedResult(source=name, headlines=headlines)

    except:
        raise ValueError('Error')

def summarize_feed(client: anthropic.Anthropic, feed: FeedResult):

    if feed.error:
        return f"[fetch failed: {feed.error}]"
    if not feed.headlines:
        return "[no headlines found]"


    headlines_text = '\n'.join(f'- {h}' for h in feed.headlines)
    prompt = f'''
        Here are the main headlines from the News feed source of {feed.source}:

        <headlines>
        {headlines_text}
        </headlines>

        In 2-3 sentences, summarize these headlines and check if there is any correlation among them.
    '''
    full_response = []
    with client.messages.stream(
        model=MODEL,
        messages=[{ 'role': 'user', 'content': prompt }],
        max_tokens=1000
    ) as stream:
        for text_chunk in stream.text_stream:
            print(text_chunk, end='', flush=True)
            full_response.append(text_chunk)

    return full_response



# Function to call anthropics API
def summarize_feeds(feeds: list[FeedResult]):
    client = anthropic.Anthropic()

    summaries = {}
    for feed in feeds:
        print(f"\n{'─'*50}")
        print(f"📰 {feed.source}")
        print(f"{'─'*50}")
        if feed.headlines:
            for h in feed.headlines:
                print(f"  • {h}")
            print(f"\n✦ Claude's take: ", end="")
        summaries[feed.source] = summarize_feed(client, feed)
    return summaries




async def main():

    start = datetime.now()
    async with aiohttp.ClientSession() as client:
        async with asyncio.TaskGroup() as tg:
            tasks = [tg.create_task(fetch_feed(client, name, url)) for name, url in RSS_FEEDS.items()]

    results = [task.result() for task in tasks]

    elapsed = (datetime.now() - start).total_seconds()
    ok= sum(1 for f in results if not f.error)
    print(f"✅ Done in {elapsed:.1f}s  ({ok}/{len(results)} feeds OK)\n")

    summarize_feeds(results)

    print(f"\n{'═'*50}")
    print("All feeds summarised. Happy reading!")




if __name__ == '__main__':
    asyncio.run(main())