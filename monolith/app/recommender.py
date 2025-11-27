def recommend(articles):
    return sorted(articles, key=lambda x: x.created_at, reverse=True)[:5]
