import os
import base64
import json
import logging
import nltk
from nltk.sentiment.vader import SentimentIntensityAnalyzer

# Initialize logger
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize sentiment analysis model globally for warm starts
# NLTK data needs to be downloaded. In a Cloud Function environment,
# we might want to include the data in the deployment package or download it if not present.
try:
    nltk.data.find('sentiment/vader_lexicon.zip')
except LookupError:
    nltk.download('vader_lexicon', quiet=True)

analyzer = SentimentIntensityAnalyzer()

def analyze_sentiment(text: str) -> dict:
    """Performs sentiment analysis on the given text."""
    if not text or not isinstance(text, str):
        raise ValueError("Input text must be a non-empty string.")

    # Implement sentiment analysis logic with NLTK VADER
    vs = analyzer.polarity_scores(text)
    
    # Simple thresholding logic
    compound = vs['compound']
    if compound >= 0.05:
        label = 'POSITIVE'
    elif compound <= -0.05:
        label = 'NEGATIVE'
    else:
        label = 'NEUTRAL'
        
    return {
        'text': text, 
        'sentiment_label': label, 
        'sentiment_score': compound
    }

def process_pubsub_message(event, context):
    """Cloud Function entry point for Pub/Sub messages."""
    if 'data' not in event:
        logger.error('No data found in Pub/Sub message.')
        return

    try:
        # Decode the Pub/Sub message data
        message_data = base64.b64decode(event['data']).decode('utf-8')
        message_json = json.loads(message_data)
        text_to_analyze = message_json.get('text')

        if not text_to_analyze:
            logger.warning('Pub/Sub message payload is missing "text" field. Event ID: %s', context.event_id)
            return

        # Perform inference
        sentiment_result = analyze_sentiment(text_to_analyze)
        
        # Log result to Google Cloud Logging
        logger.info('Sentiment analysis result: %s', json.dumps(sentiment_result))

    except json.JSONDecodeError:
        logger.error('Invalid JSON in Pub/Sub message. Data: %s', event.get('data', 'None'))
    except ValueError as e:
        logger.error('Sentiment analysis failed: %s. Text: %s', e, text_to_analyze if 'text_to_analyze' in locals() else 'Unknown')
    except Exception as e:
        logger.error('An unexpected error occurred: %s. Event ID: %s', e, context.event_id)
