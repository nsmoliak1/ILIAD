"""LLM settings: any endpoint that speaks the Anthropic Messages API."""

from config import ROOT

# DeepSeek (shipped example).
BASE_URL = "https://api.deepseek.com/anthropic"
MODEL = "deepseek-flash"              # exact model id; the served model is recorded per call
MAX_TOKENS = 100_000                  # output token cap per reply
TEMPERATURE = 0.0                     # None to omit
THINKING = {"type": "enabled"}        # None to omit
EFFORT = "max"                        # None to omit
SYSTEM = None                         # system prompt; None to omit

# Anthropic, with the model and settings of the paper runs (see README, LLM provider and API key):
# BASE_URL = "https://api.anthropic.com"
# MODEL = "claude-opus-5"
# MAX_TOKENS = 64_000
# TEMPERATURE = None
# THINKING = {"type": "adaptive"}
# EFFORT = "high"
# SYSTEM = ("You have no tools and no file access. Write everything you produce, including every NDJSON line, "
#           "directly in this reply.")

KEY_FILE = ROOT / "secrets" / "llm.key"  # or set the environment variable ILIAD_LLM_KEY
MAX_INPUT_TOKENS = 900_000               # stop before sending a prompt estimated above this
