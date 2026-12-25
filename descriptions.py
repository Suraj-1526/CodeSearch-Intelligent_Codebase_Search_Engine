from langchain_core.documents import Document

from utils import get_files
from llm import get_llm
from vector_db import get_vector_store

import os
import re
import time


IMPORTANT_KEYWORDS = [

    "auth",
    "authentication",
    "jwt",
    "login",
    "logout",
    "middleware",
    "token",
    "router",
    "route",
    "server",
    "upload",
    "handler",
    "database",
    "db",
    "api",
    "request",
    "response",
    "qr",
    "session",
    "cookie",
    "validation",
    "verify"
]


def extract_imports(code):

    imports = re.findall(
        r'import\s+.*|from\s+.*',
        code
    )

    return list(set(imports))


def extract_functions(code):

    functions = re.findall(
        r'def\s+(\w+)|func\s+(\w+)',
        code
    )

    flattened = []

    for item in functions:

        if item[0]:
            flattened.append(item[0])

        elif item[1]:
            flattened.append(item[1])

    return list(set(flattened))


def extract_keywords(code):

    found_keywords = []

    lower_code = code.lower()

    for word in IMPORTANT_KEYWORDS:

        if word in lower_code:
            found_keywords.append(word)

    return list(set(found_keywords))


def generate_file_summary(

    llm,
    file_path,
    code_content,
    keywords,
    functions
):

    short_code = code_content[:400]

    messages = [

        (
            "system",

            "Summarize this code file in 2 lines."
        ),

        (
            "human",

            f"""
            File:
            {file_path}

            Code:
            {short_code}
            """
        )
    ]


    try:

        response = llm.invoke(messages)

        summary = str(
            response.content
        ).strip()

        if len(summary) < 10:

            raise Exception(
                "Weak summary"
            )

        return summary

    except Exception as e:

        print(
            f"⚠️ LLM Failed: {e}"
        )

        return f"""
        File related to:
        {' '.join(keywords)}

        Functions:
        {' '.join(functions)}
        """


def generate_descriptions():

    print(
        "📦 Initializing vector store..."
    )

    vector_store = get_vector_store()

    print(
        "🤖 Initializing LLM..."
    )

    llm = get_llm()

    print(
        "📁 Getting file list..."
    )

    files = get_files()

    if not files:

        print("⚠️ No files found")
        return

    print(f"✓ Found {len(files)} files")

    all_documents = []

    for file_idx, file_path in enumerate(files, 1):

        try:

            print(
                f"\n📝 [{file_idx}/{len(files)}] {file_path}"
            )

            with open(

                file_path,

                "r",

                encoding="utf-8",

                errors="ignore"

            ) as f:

                code_content = f.read()

            if len(code_content.strip()) < 10:
                continue

            keywords = extract_keywords(
                code_content
            )

            functions = extract_functions(
                code_content
            )

            imports = extract_imports(
                code_content
            )

            print(
                "   🤖 Generating summary..."
            )

            summary = generate_file_summary(

                llm,

                file_path,

                code_content,

                keywords,

                functions
            )

            time.sleep(15)

            searchable_text = f"""
            Filename:
            {os.path.basename(file_path)}

            Filepath:
            {file_path}

            Semantic Summary:
            {summary}

            Keywords:
            {' '.join(keywords)}

            Functions:
            {' '.join(functions)}

            Imports:
            {' '.join(imports)}
            """

            doc = Document(

                page_content=searchable_text,

                metadata={

                    "filename":
                        os.path.basename(file_path),

                    "filepath":
                        file_path.replace("\\", "/"),

                    "summary":
                        summary,

                    "keywords":
                        keywords,

                    "functions":
                        functions
                }
            )

            all_documents.append(doc)

            print(
                "   ✅ File completed"
            )

        except Exception as e:

            print(
                f"❌ File Error: {e}"
            )

    if all_documents:

        print(
            "\n📤 Uploading to Pinecone..."
        )

        vector_store.add_documents(
            all_documents
        )

        print(
            "✅ Upload Complete"
        )

    print("\n" + "=" * 50)

    print(
        "✨ Semantic indexing completed!"
    )

    print(
        f"📌 Total files indexed: {len(all_documents)}"
    )

    print("=" * 50)


if __name__ == "__main__":

    generate_descriptions()
