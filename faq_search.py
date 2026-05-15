import re

from data.faqs import FAQS

STOP_WORDS = {
    "a", "an", "the", "is", "are", "was", "were", "be", "been", "being",
    "have", "has", "had", "do", "does", "did", "will", "would", "could",
    "should", "may", "might", "must", "shall", "can", "need", "dare",
    "ought", "used", "to", "of", "in", "for", "on", "with", "at", "by",
    "from", "as", "into", "through", "during", "before", "after", "above",
    "below", "between", "under", "again", "further", "then", "once", "here",
    "there", "when", "where", "why", "how", "all", "each", "few", "more",
    "most", "other", "some", "such", "no", "nor", "not", "only", "own",
    "same", "so", "than", "too", "very", "just", "and", "but", "if", "or",
    "because", "until", "while", "about", "what", "which", "who", "whom",
    "this", "that", "these", "those", "am", "i", "you", "he", "she", "it",
    "we", "they", "me", "my", "your", "our", "their", "tell", "know",
}


def tokenize(text: str) -> list[str]:
    words = re.sub(r"[^\w\s]", " ", text.lower()).split()
    return [w for w in words if len(w) > 1 and w not in STOP_WORDS]


def score_faq(query: str, faq: dict) -> int:
    query_tokens = tokenize(query)
    if not query_tokens:
        return 0

    corpus_parts = [
        faq["question"],
        faq["answer"],
        faq["category"],
        *faq.get("keywords", []),
    ]
    corpus = " ".join(corpus_parts).lower()
    corpus_tokens = set(tokenize(corpus))
    score = 0

    for token in query_tokens:
        if token in corpus:
            score += 2
        if token in corpus_tokens:
            score += 3
        for keyword in faq.get("keywords", []):
            kw = keyword.lower()
            if token in kw or kw in token:
                score += 4

    normalized_query = query.lower()
    question_lower = faq["question"].lower()
    if question_lower in normalized_query:
        score += 10
    if normalized_query in question_lower[:20]:
        score += 5

    return score


def search_faqs(query: str, limit: int = 4) -> list[dict]:
    ranked = sorted(
        ((faq, score_faq(query, faq)) for faq in FAQS),
        key=lambda x: x[1],
        reverse=True,
    )
    return [faq for faq, score in ranked if score > 0][:limit]


def build_context_from_faqs(relevant_faqs: list[dict]) -> str:
    if not relevant_faqs:
        return "No closely matching FAQ entries were found in the knowledge base."

    blocks = []
    for i, faq in enumerate(relevant_faqs, start=1):
        blocks.append(
            f"[{i}] Category: {faq['category']}\n"
            f"Q: {faq['question']}\n"
            f"A: {faq['answer']}"
        )
    return "\n\n".join(blocks)


def generate_local_answer(query: str, relevant_faqs: list[dict]) -> dict:
    if not relevant_faqs:
        return {
            "answer": (
                "I couldn't find a specific answer in our FAQ database. Try asking about "
                "admissions, tuition, housing, majors, financial aid, or campus life—or "
                "contact admissions@riverside.edu for personal help."
            ),
            "sources": [],
            "mode": "local",
        }

    top = relevant_faqs[0]
    related = ""
    if len(relevant_faqs) > 1:
        others = "; ".join(f["question"] for f in relevant_faqs[1:3])
        related = f"\n\nYou might also want to know: {others}."

    return {
        "answer": f"{top['answer']}{related}",
        "sources": [
            {"id": f["id"], "question": f["question"], "category": f["category"]}
            for f in relevant_faqs
        ],
        "mode": "local",
    }
