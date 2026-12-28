import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
os.environ.pop("OPENAI_API_KEY", None)
try:
    OpenAI()
except Exception as error:
    print(type(error).__name__)
    print(str(error).splitlines()[0])
