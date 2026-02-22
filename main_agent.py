# main_agent.py
import re
import nltk
import string
from typing import List, Dict, Tuple
from news_apis import NewsAPIManager
from config import CREDIBILITY_INDICATORS

# Download required NLTK data
class NLTLibrary:
    def __init__(self):
        self.download_nltk_data()
    
    def download_nltk_data(self):
        """Download required NLTK datasets"""
        try:
            nltk.data.find('tokenizers/punkt')
        except LookupError:
            print("📥 Downloading NLTK punkt tokenizer...")
            nltk.download('punkt', quiet=True)
        
        try:
            nltk.data.find('corpora/stopwords')
        except LookupError:
            print("📥 Downloading NLTK stopwords...")
            nltk.download('stopwords', quiet=True)
        
        try:
            nltk.data.find('corpora/wordnet')
        except LookupError:
            print("📥 Downloading NLTK wordnet...")
            nltk.download('wordnet', quiet=True)

# Initialize NLTK
nltk_lib = NLTLibrary()
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer

class FakeNewsDetectionAgent:
    def __init__(self):
        self.news_api = NewsAPIManager()
        self.stop_words = set(stopwords.words('english'))
        self.lemmatizer = WordNetLemmatizer()
        
    def analyze_news_claim(self, user_input: str) -> Dict:
        """
        Main method that orchestrates all three agents
        """
        print("🚀 Starting Fake News Detection Pipeline")
        print("=" * 50)
        
        # Agent 1: Keyword Extraction
        print("\n🔍 [AGENT 1] Keyword Extraction")
        keywords, processed_query = self._extract_keywords_and_query(user_input)
        print(f"   📋 Keywords: {', '.join(keywords)}")
        
        # Agent 2: News Research
        print("\n📰 [AGENT 2] News Research")
        articles = self.news_api.fetch_news(keywords, num_articles=10)
        print(f"   ✅ Collected {len(articles)} articles")
        
        # Agent 3: Credibility Analysis
        print("\n⚖️ [AGENT 3] Credibility Analysis")
        analysis_result = self._comprehensive_credibility_analysis(user_input, articles)
        
        return analysis_result
    
    def _extract_keywords_and_query(self, text: str) -> Tuple[List[str], str]:
        """Agent 1: Extract keywords and create search query"""
        # Text cleaning
        text = text.lower().translate(str.maketrans('', '', string.punctuation))
        
        # Tokenization
        words = word_tokenize(text)
        
        # Remove stopwords and short words, then lemmatize
        keywords = [
            self.lemmatizer.lemmatize(word) 
            for word in words 
            if word not in self.stop_words and len(word) > 2 and word.isalpha()
        ]
        
        # Remove duplicates and limit to 8 keywords
        keywords = list(dict.fromkeys(keywords))[:8]
        
        # Create natural language query
        processed_query = ' '.join(keywords)
        
        return keywords, processed_query
    
    def _comprehensive_credibility_analysis(self, user_input: str, articles: List[Dict]) -> Dict:
        """Agent 3: Perform comprehensive credibility analysis"""
        
        # Initialize scoring components
        scores = {
            'source_reliability': 0,
            'content_consistency': 0,
            'corroboration_level': 0,
            'language_analysis': 0,
        }
        
        weights = {
            'source_reliability': 0.4,
            'content_consistency': 0.3,
            'corroboration_level': 0.2,
            'language_analysis': 0.1,
        }
        
        # 1. Source Reliability Analysis
        reliable_count = 0
        source_breakdown = {'high': 0, 'medium': 0, 'low': 0}
        
        for article in articles:
            source = article.get('source', '').lower()
            if any(rel_source in source for rel_source in CREDIBILITY_INDICATORS['high_credibility_sources']):
                source_breakdown['high'] += 1
                reliable_count += 1
            elif any(med_source in source for med_source in CREDIBILITY_INDICATORS['medium_credibility_sources']):
                source_breakdown['medium'] += 1
                reliable_count += 0.5
            else:
                source_breakdown['low'] += 1
        
        if articles:
            scores['source_reliability'] = reliable_count / len(articles)
        
        # 2. Content Consistency Analysis
        user_keywords = set(self._extract_keywords_and_query(user_input)[0])
        matching_articles = 0
        
        for article in articles:
            article_text = f"{article.get('title', '')} {article.get('description', '')}"
            article_keywords = set(self._extract_keywords_and_query(article_text)[0])
            
            # Calculate keyword overlap
            overlap = len(user_keywords.intersection(article_keywords)) / len(user_keywords) if user_keywords else 0
            if overlap > 0.3:
                matching_articles += 1
        
        if articles:
            scores['content_consistency'] = matching_articles / len(articles)
        
        # 3. Corroboration Level
        unique_sources = len(set(article.get('source', '') for article in articles))
        scores['corroboration_level'] = min(unique_sources / 5, 1.0)
        
        # 4. Language Analysis
        scores['language_analysis'] = self._analyze_language_characteristics(user_input)
        
        # Calculate weighted final score
        final_score = sum(scores[component] * weights[component] for component in scores)
        
        # Generate verdict
        verdict, confidence, explanation = self._generate_verdict(final_score, source_breakdown, matching_articles, len(articles))
        
        return {
            'verdict': verdict,
            'confidence_score': round(final_score, 2),
            'confidence_percentage': round(confidence * 100),
            'explanation': explanation,
            'detailed_analysis': {
                'total_articles_analyzed': len(articles),
                'source_reliability_breakdown': source_breakdown,
                'matching_articles_count': matching_articles,
                'unique_sources_count': unique_sources,
            },
            'top_articles': [
                {
                    'source': article.get('source', 'Unknown'),
                    'title': article.get('title', 'No title')[:100] + '...' 
                             if len(article.get('title', '')) > 100 else article.get('title', 'No title'),
                    'url': article.get('url', '#'),
                    'reliability': self._classify_source_reliability(article.get('source', ''))
                }
                for article in articles[:3]
            ]
        }
    
    def _analyze_language_characteristics(self, text: str) -> float:
        """Analyze text for sensational/bias indicators"""
        text_lower = text.lower()
        
        # Penalize sensational language
        sensational_penalty = sum(
            1 for indicator in CREDIBILITY_INDICATORS['bias_indicators'] 
            if indicator in text_lower
        ) * 0.1
        
        # Reward factual language
        factual_bonus = sum(
            1 for indicator in CREDIBILITY_INDICATORS['factual_indicators'] 
            if indicator in text_lower
        ) * 0.1
        
        base_score = 0.7
        final_score = base_score - sensational_penalty + factual_bonus
        
        return max(0.1, min(1.0, final_score))
    
    def _classify_source_reliability(self, source: str) -> str:
        """Classify source reliability level"""
        source_lower = source.lower()
        
        if any(high_source in source_lower for high_source in CREDIBILITY_INDICATORS['high_credibility_sources']):
            return 'High'
        elif any(med_source in source_lower for med_source in CREDIBILITY_INDICATORS['medium_credibility_sources']):
            return 'Medium'
        else:
            return 'Unknown'
    
    def _generate_verdict(self, score: float, sources: Dict, matches: int, total_articles: int) -> Tuple[str, float, str]:
        """Generate final verdict based on analysis"""
        
        if score >= 0.7:
            verdict = "LIKELY TRUE"
            confidence = score
            explanation = f"This claim appears credible. Found supporting evidence from {sources['high']} high-reliability sources. {matches} out of {total_articles} articles corroborate this information."
        
        elif score >= 0.5:
            verdict = "UNCERTAIN"
            confidence = score
            explanation = f"Mixed evidence found. {sources['high'] + sources['medium']} reliable sources discuss related topics, but direct corroboration is limited. Further verification recommended."
        
        elif score >= 0.3:
            verdict = "LIKELY FALSE"
            confidence = 1 - score
            explanation = f"Little supporting evidence from reliable sources. Only {matches} articles directly relate to this claim, and few come from high-reliability sources."
        
        else:
            verdict = "INCONCLUSIVE"
            confidence = 0.5
            explanation = f"Insufficient data for analysis. Only found {total_articles} articles with limited reliable sources."
        
        return verdict, confidence, explanation

def main():
    """Main interactive function"""
    agent = FakeNewsDetectionAgent()
    
    print("🎯 FAKE NEWS DETECTION SYSTEM")
    print("=" * 55)
    print("This system analyzes news claims using NewsAPI and Guardian API.")
    print("Enter a news claim to verify its credibility.")
    print("Type 'quit' to exit.\n")
    
    while True:
        user_input = input("📝 Enter news claim: ").strip()
        
        if user_input.lower() in ['quit', 'exit', 'q']:
            print("\n👋 Thank you for using the Fake News Detection System!")
            break
        
        if not user_input or len(user_input) < 10:
            print("❌ Please enter a detailed claim (at least 10 characters).\n")
            continue
        
        print("\n" + "=" * 55)
        result = agent.analyze_news_claim(user_input)
        
        # Display results
        print("\n📊 VERIFICATION RESULTS")
        print("=" * 35)
        print(f"🏁 Verdict: {result['verdict']}")
        print(f"🎯 Confidence: {result['confidence_percentage']}%")
        print(f"📖 Explanation: {result['explanation']}")
        
        if result['top_articles']:
            print(f"\n🔗 Top Related Articles:")
            for i, article in enumerate(result['top_articles'], 1):
                reliability_icon = '✅' if article['reliability'] == 'High' else '⚠️' if article['reliability'] == 'Medium' else '❓'
                print(f"   {i}. {reliability_icon} {article['source']}: {article['title']}")
        
        print("=" * 55 + "\n")

if __name__ == "__main__":
    main()