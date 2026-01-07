"""
FinBERT Sentiment Analysis Model
Uses Hugging Face transformers for financial text sentiment
"""
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from typing import List, Dict, Tuple
import numpy as np


class SentimentAnalyzer:
    """FinBERT-based sentiment analyzer for financial text"""
    
    def __init__(self, model_name: str = "ProsusAI/finbert"):
        """
        Initialize FinBERT model
        
        Args:
            model_name: Hugging Face model identifier
        """
        self.model_name = model_name
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.tokenizer = None
        self.model = None
        self.labels = ['positive', 'negative', 'neutral']
    
    def load_model(self):
        """Load FinBERT model and tokenizer"""
        if self.model is None:
            print(f"Loading FinBERT model on {self.device}...")
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            self.model = AutoModelForSequenceClassification.from_pretrained(self.model_name)
            self.model.to(self.device)
            self.model.eval()
            print("Model loaded successfully!")
    
    def analyze(self, text: str) -> Dict:
        """
        Analyze sentiment of a single text
        
        Args:
            text: Text to analyze
            
        Returns:
            Dict with sentiment label and scores
        """
        self.load_model()
        
        # Tokenize
        inputs = self.tokenizer(
            text, 
            return_tensors="pt", 
            truncation=True, 
            max_length=512,
            padding=True
        )
        inputs = {k: v.to(self.device) for k, v in inputs.items()}
        
        # Predict
        with torch.no_grad():
            outputs = self.model(**inputs)
            probs = torch.softmax(outputs.logits, dim=1).cpu().numpy()[0]
        
        # Get prediction
        pred_idx = np.argmax(probs)
        
        return {
            'text': text[:200] + '...' if len(text) > 200 else text,
            'sentiment': self.labels[pred_idx],
            'confidence': float(probs[pred_idx]),
            'scores': {
                'positive': float(probs[0]),
                'negative': float(probs[1]),
                'neutral': float(probs[2])
            }
        }
    
    def analyze_batch(self, texts: List[str]) -> List[Dict]:
        """
        Analyze sentiment of multiple texts
        
        Args:
            texts: List of texts to analyze
            
        Returns:
            List of sentiment results
        """
        self.load_model()
        results = []
        
        # Process in batches for efficiency
        batch_size = 8
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            
            inputs = self.tokenizer(
                batch,
                return_tensors="pt",
                truncation=True,
                max_length=512,
                padding=True
            )
            inputs = {k: v.to(self.device) for k, v in inputs.items()}
            
            with torch.no_grad():
                outputs = self.model(**inputs)
                probs = torch.softmax(outputs.logits, dim=1).cpu().numpy()
            
            for j, text in enumerate(batch):
                pred_idx = np.argmax(probs[j])
                results.append({
                    'text': text[:200] + '...' if len(text) > 200 else text,
                    'sentiment': self.labels[pred_idx],
                    'confidence': float(probs[j][pred_idx]),
                    'scores': {
                        'positive': float(probs[j][0]),
                        'negative': float(probs[j][1]),
                        'neutral': float(probs[j][2])
                    }
                })
        
        return results
    
    def get_aggregate_sentiment(self, results: List[Dict]) -> Dict:
        """
        Get aggregate sentiment from multiple results
        
        Args:
            results: List of individual sentiment results
            
        Returns:
            Aggregated sentiment metrics
        """
        if not results:
            return {'sentiment': 'neutral', 'score': 0.0}
        
        # Count sentiments
        counts = {'positive': 0, 'negative': 0, 'neutral': 0}
        scores = {'positive': [], 'negative': [], 'neutral': []}
        
        for r in results:
            counts[r['sentiment']] += 1
            for label in self.labels:
                scores[label].append(r['scores'][label])
        
        # Average scores
        avg_scores = {k: np.mean(v) if v else 0.0 for k, v in scores.items()}
        
        # Composite score (-1 to 1)
        composite = avg_scores['positive'] - avg_scores['negative']
        
        # Dominant sentiment
        dominant = max(counts, key=counts.get)
        
        return {
            'sentiment': dominant,
            'composite_score': float(composite),
            'counts': counts,
            'average_scores': avg_scores,
            'total_articles': len(results)
        }


# For testing
if __name__ == "__main__":
    analyzer = SentimentAnalyzer()
    
    # Test texts
    texts = [
        "Apple stock surges after strong earnings beat expectations",
        "Tesla shares plummet amid concerns over demand",
        "Microsoft announces quarterly dividend payment"
    ]
    
    print("Testing FinBERT Sentiment Analysis...")
    for text in texts:
        result = analyzer.analyze(text)
        print(f"\nText: {text[:50]}...")
        print(f"Sentiment: {result['sentiment']} ({result['confidence']:.2%})")
