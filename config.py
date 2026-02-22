# config.py
import os
from dotenv import load_dotenv

load_dotenv()

# API Keys
NEWS_API_KEY = os.getenv('b0466dfbe7c5419d8e5b6b3ea07d08af')
GUARDIAN_API_KEY = os.getenv('dbf30412-85fb-462a-9d24-aec4fcc17cac')

# API Configuration
API_CONFIG = {
    'newsapi': {
        'url': 'https://newsapi.org/v2/everything',
        'params': {
            'apiKey': NEWS_API_KEY,
            'language': 'en',
            'sortBy': 'relevancy',
            'pageSize': 20
        }
    },
    'guardian': {
        'url': 'https://content.guardianapis.com/search',
        'params': {
            'api-key': GUARDIAN_API_KEY,
            'show-fields': 'headline,trailText,bodyText',
            'page-size': 20,
            'lang': 'en'
        }
    }
}

# Credibility Assessment Parameters
CREDIBILITY_INDICATORS = {
    'high_credibility_sources': [
        'reuters', 'associated press', 'bbc', 'the guardian', 'new york times',
        'washington post', 'wall street journal', 'npr', 'abc news', 'cbs news'
    ],
    'medium_credibility_sources': [
        'cnn', 'fox news', 'msnbc', 'usa today', 'time', 'newsweek'
    ],
    'bias_indicators': [
        'shocking', 'unbelievable', 'amazing', 'secret', 'they don\'t want you to know',
        'exposed', 'cover-up', 'conspiracy', 'mainstream media won\'t tell you'
    ],
    'factual_indicators': [
        'according to study', 'research shows', 'official report', 'data indicates',
        'statistics show', 'experts say', 'peer-reviewed'
    ]
}