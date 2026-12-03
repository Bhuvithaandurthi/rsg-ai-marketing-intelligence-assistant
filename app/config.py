import os

APP_NAME = "AI Marketing Intelligence Assistant"
USER_AGENT = "RSG-SEO-Audit/1.0 (+educational assessment crawler)"
MAX_PAGES_DEFAULT = 20
MAX_DEPTH_DEFAULT = 2
REQUEST_TIMEOUT = 12
MAX_LINK_CHECKS = 150
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
