import os

from dotenv import load_dotenv
from langchain_sambanova import ChatSambaNova

load_dotenv()


def get_llm():

    llm = ChatSambaNova(

        model="Meta-Llama-3.3-70B-Instruct",

        temperature=0.2,

        max_tokens=300,

        sambanova_api_key=os.getenv(
            "SAMBANOVA_API_KEY"
        )
    )

    return llm
