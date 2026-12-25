from pinecone import Pinecone, ServerlessSpec

from langchain_pinecone import PineconeVectorStore
from langchain_cohere import CohereEmbeddings

from dotenv import load_dotenv

import os
import time

load_dotenv()

PINECONE_API_KEY = os.getenv(
    "PINECONE_API_KEY"
)

COHERE_API_KEY = os.getenv(
    "COHERE_API_KEY"
)

INDEX_NAME = "descriptions"


def get_embeddings():

    embeddings = CohereEmbeddings(

        model="embed-english-v3.0",

        cohere_api_key=COHERE_API_KEY
    )

    return embeddings


def initialize_pinecone():

    pc = Pinecone(

        api_key=PINECONE_API_KEY
    )

    existing_indexes = [

        index["name"]

        for index in pc.list_indexes()
    ]

    if INDEX_NAME not in existing_indexes:

        print(
            f"Creating Pinecone index: {INDEX_NAME}"
        )

        pc.create_index(

            name=INDEX_NAME,

            dimension=1024,

            metric="cosine",

            spec=ServerlessSpec(

                cloud="aws",

                region="us-east-1"
            )
        )

        # wait for index creation
        time.sleep(10)

    return pc


def get_vector_store():

    pc = initialize_pinecone()

    index = pc.Index(INDEX_NAME)

    embeddings = get_embeddings()

    vector_store = PineconeVectorStore(

        index=index,

        embedding=embeddings,

        text_key="text"
    )

    return vector_store


def get_retriever():

    vector_store = get_vector_store()

    retriever = vector_store.as_retriever(

        search_type="similarity",

        search_kwargs={

            "k": 5
        }
    )

    return retriever
