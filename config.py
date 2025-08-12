from decouple import config


# Polygon Key
FMP_KEY = config("FMP_KEY", default=None)

# Polygon Key
FREE_POLYGON_KEY = config("FREE_POLYGON_KEY", default=None)

# ALPACA KEYS
# https://app.alpaca.markets/paper/dashboard/overview
ALPACA_PAPER_KEY = config("ALPACA_PAPER_KEY", default=None)
ALPACA_PAPER_SECRET = config("ALPACA_PAPER_SECRET", default=None)

# Claude Key and Models to Use
ANTHROPIC_API_KEY = config("ANTHROPIC_API_KEY", default=None)
SMALL_MODEL = config("SMALL_MODEL", default="claude-3-haiku-20240307", cast=str)
BIG_MODEL = config("BIG_MODEL", default="claude-3-sonnet-20240229", cast=str)

# Supabase
SUPABASE_ID = config("SUPABASE_ID", default=None)
SUPABASE_URL = config("SUPABASE_URL", default=None)
SUPABASE_SERVICE_ROLE_KEY = config("SUPABASE_SERVICE_ROLE_KEY", default=None)
SUPABASE_CONN_STR = config("SUPABASE_CONN_STR", default=None)

# VoyageAI:
VOYAGE_API_KEY = config("VOYAGE_API_KEY", default=None)

# GOOGLE CSE
GOOGLE_API_KEY = config("GOOGLE_API_KEY", default=None)
GOOGLE_CSE_ID = config("GOOGLE_CSE_ID", default=None)

# OpenAI
OPENAI_API_KEY = config("OPENAI_API_KEY", default=None)

SENDLAYER_KEY = config("SENDLAYER_KEY", default=None)

XAI_API_KEY = config("XAI_API_KEY", default=None)

YOUTUBE_API_KEY = config("YOUTUBE_API_KEY", default=None)
