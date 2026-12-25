from flask import Flask, request, jsonify
from flask_cors import CORS

from vector_db import get_vector_store

from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

vector_store = None


def initialize_services():

    global vector_store

    if vector_store is None:

        try:

            vector_store = get_vector_store()

        except Exception as e:

            print(f"Error initializing services: {e}")
            raise


@app.before_request
def before_request():

    try:

        initialize_services()

    except Exception as e:

        return jsonify({
            'error': 'Service initialization failed',
            'details': str(e)
        }), 500


def calculate_relevance(query, filename, content):

    query_words = query.lower().split()

    filename = filename.lower()
    content = content.lower()

    score = 0

    # Strong filename relevance
    for word in query_words:

        if word in filename:
            score += 100

    # Semantic/content relevance
    for word in query_words:

        if word in content:
            score += 10

    return score


@app.route('/api/search', methods=['POST'])
def search_code():

    try:

        data = request.get_json()

        if not data:

            return jsonify({
                'error': 'Request body is required'
            }), 400

        query = data.get('query', '').strip()

        if not query:

            return jsonify({
                'error': 'Query parameter is required'
            }), 400

        results_with_scores = (
            vector_store
            .similarity_search_with_score(
                query,
                k=20
            )
        )

        ranked_results = []

        for doc, similarity_score in results_with_scores:

            filename = (
                doc.metadata
                .get("filename", "")
            )

            filepath = (
                doc.metadata
                .get("filepath", "")
            )

            content = doc.page_content

            relevance_score = calculate_relevance(
                query,
                filename,
                content
            )

            # Ignore weak matches
            if (
                relevance_score == 0 and
                similarity_score > 0.35
            ):
                continue

            final_score = (
                relevance_score -
                (similarity_score * 100)
            )

            ranked_results.append({

                "filename": filename,

                "filepath": filepath,

                "score": final_score
            })

        # Sort by relevance
        ranked_results = sorted(
            ranked_results,
            key=lambda x: x["score"],
            reverse=True
        )

        # Remove duplicates
        unique_results = []

        seen_files = set()

        for result in ranked_results:

            if result["filename"] not in seen_files:

                seen_files.add(
                    result["filename"]
                )

                unique_results.append({

                    "filename":
                        result["filename"],

                    "filepath":
                        result["filepath"]
                })

            if len(unique_results) == 2:
                break

        return jsonify({

            "success": True,

            "query": query,

            "count": len(unique_results),

            "results": unique_results

        }), 200

    except Exception as e:

        print(f"Search error: {e}")

        return jsonify({

            "success": False,

            "error": str(e)

        }), 500


@app.route('/api/health', methods=['GET'])
def health():

    return jsonify({

        'status': 'ok',

        'message': 'Backend is running'

    }), 200


@app.route('/api/status', methods=['GET'])
def status():

    return jsonify({

        'backend': 'online',

        'vector_database':
            'initialized'
            if vector_store
            else 'not initialized'

    }), 200


if __name__ == '__main__':

    print("Starting Code Search Backend...")
    print("Server: http://localhost:5000")

    app.run(

        debug=True,

        port=5000,

        host='0.0.0.0'
    )
