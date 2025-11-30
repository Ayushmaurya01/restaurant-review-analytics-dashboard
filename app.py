from flask import Flask, render_template, jsonify
import requests
from datetime import datetime
from collections import Counter

app = Flask(__name__)

API_ENDPOINTS = [
    'https://95znuzxa6l.execute-api.us-west-2.amazonaws.com/prod/api/data',
    'https://95znuzxa6l.execute-api.us-west-2.amazonaws.com/prod/web/reviews'
]

def fetch_reviews():
    """Fetch reviews from all API endpoints"""
    all_reviews = []
    for endpoint in API_ENDPOINTS:
        try:
            response = requests.get(endpoint, timeout=10)
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list):
                    all_reviews.extend(data)
                elif isinstance(data, dict) and 'reviews' in data:
                    all_reviews.extend(data['reviews'])
        except Exception as e:
            print(f"Error fetching from {endpoint}: {e}")
    return all_reviews

def analyze_reviews(reviews):
    """Analyze reviews and return statistics"""
    if not reviews:
        return {
            'average_rating': 0,
            'total_count': 0,
            'rating_trend': [],
            'sentiment_distribution': {},
            'volume_over_time': []
        }
    
    # Calculate average rating
    ratings = [r.get('rating', 0) for r in reviews if 'rating' in r]
    average_rating = sum(ratings) / len(ratings) if ratings else 0
    
    # Rating trend over time
    rating_trend = []
    for review in reviews:
        if 'date' in review and 'rating' in review:
            rating_trend.append({
                'date': review['date'],
                'rating': review['rating']
            })
    rating_trend.sort(key=lambda x: x['date'])
    
    # Sentiment distribution
    sentiments = [r.get('sentiment', 'neutral') for r in reviews if 'sentiment' in r]
    sentiment_counts = Counter(sentiments)
    
    # Volume over time
    dates = [r.get('date', '') for r in reviews if 'date' in r]
    volume_counts = Counter(dates)
    volume_over_time = [{'date': date, 'count': count} for date, count in sorted(volume_counts.items())]
    
    return {
        'average_rating': round(average_rating, 2),
        'total_count': len(reviews),
        'rating_trend': rating_trend,
        'sentiment_distribution': dict(sentiment_counts),
        'volume_over_time': volume_over_time
    }

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/analytics')
def get_analytics():
    reviews = fetch_reviews()
    analytics = analyze_reviews(reviews)
    return jsonify(analytics)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000, debug=True)
