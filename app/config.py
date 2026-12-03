import os
from dotenv import load_dotenv
load_dotenv()
PROVIDER=os.getenv('LLM_PROVIDER','openai').lower()
OPENAI_MODEL=os.getenv('OPENAI_MODEL','gpt-4o-mini')
ANTHROPIC_MODEL=os.getenv('ANTHROPIC_MODEL','claude-3-5-sonnet-latest')
