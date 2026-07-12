"""
Configuration: free news sources (RSS + Hacker News) and runtime settings.
All sources here are free and require no API key.
"""

# RSS feeds — pure AI / tech signal. Add or remove freely.
RSS_FEEDS = [
    ("TechCrunch AI", "https://techcrunch.com/category/artificial-intelligence/feed/"),
    ("The Verge AI", "https://www.theverge.com/rss/ai-artificial-intelligence/index.xml"),
    ("VentureBeat AI", "https://venturebeat.com/category/ai/feed/"),
    ("MIT Tech Review", "https://www.technologyreview.com/feed/"),
    ("Google DeepMind Blog", "https://deepmind.google/blog/rss.xml"),
    ("OpenAI Blog", "https://openai.com/news/rss.xml"),
    ("Hugging Face Blog", "https://huggingface.co/blog/feed.xml"),
    # ArXiv latest AI research
    ("ArXiv cs.AI", "http://export.arxiv.org/rss/cs.AI"),
    ("ArXiv cs.LG", "http://export.arxiv.org/rss/cs.LG"),
]

# Hacker News: front-page stories filtered for AI keywords (community "hot takes").
HN_API = "https://hn.algolia.com/api/v1/search"
HN_QUERY_TERMS = ["AI", "LLM", "GPT", "machine learning", "neural", "Anthropic", "OpenAI"]
HN_MIN_POINTS = 50          # only surface stories with real traction
HN_HITS_PER_PAGE = 30

# How many items (max) to feed the LLM. Keeps token usage tiny/free.
MAX_ITEMS_TO_LLM = 45

# How far back to look (hours). 30h gives a little overlap so nothing slips.
LOOKBACK_HOURS = 30

# Gemini model — free tier. gemini-2.5-flash is current + widely available.
GEMINI_MODEL = "gemini-2.5-flash"

# Email
EMAIL_SUBJECT_PREFIX = "🤖 AI Daily Brief"
