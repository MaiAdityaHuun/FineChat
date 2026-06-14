import google.generativeai as genai
from collections import Counter

def suggest_relevant_url(query, article_data):
    """Suggest a relevant URL based on keyword matching."""
    query_keywords = Counter(query.lower().split())
    article_scores = {}

    for text, url in article_data:
        article_word_count = Counter(text.lower().split())
        score = sum(article_word_count[keyword] for keyword in query_keywords)
        article_scores[url] = score

    return max(article_scores, key=article_scores.get) if article_scores else None

def generate_response(query, articles):
    """Generate a response using Gemini API based on news articles."""
    model = genai.GenerativeModel("gemini-pro")
    combined_text = "\n\n".join([text for text, _ in articles])
    prompt = f"Based on the following news articles, answer the question:\n\n{combined_text}\n\nQuestion: {query}"

    response = model.generate_content(prompt)
    return response.text if response.text else "No answer generated."
