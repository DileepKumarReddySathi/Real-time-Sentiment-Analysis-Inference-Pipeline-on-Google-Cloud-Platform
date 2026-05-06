import os
import json
import base64
import time
from google.cloud import pubsub_v1

# Configuration via environment variables
project_id = os.getenv('GCP_PROJECT_ID')
topic_id = os.getenv('PUB_SUB_TOPIC_ID', 'sentiment-input')
topic_path = f"projects/{project_id}/topics/{topic_id}" if project_id else None

def publish_message(publisher: pubsub_v1.PublisherClient, topic_path: str, message: dict):
    """Publishes a message to a Google Cloud Pub/Sub topic."""
    # Convert dict to JSON string and then to bytes
    data_str = json.dumps(message)
    data_bytes = data_str.encode('utf-8')
    
    # Publish message (Pub/Sub expects bytes)
    future = publisher.publish(topic_path, data_bytes)
    print(f"Published message ID: {future.result()}")

if __name__ == '__main__':
    if not project_id:
        print("Error: GCP_PROJECT_ID environment variable must be set.")
        exit(1)
    
    if not topic_id:
        print("Error: PUB_SUB_TOPIC_ID environment variable must be set.")
        exit(1)

    print(f"Publishing to topic: {topic_path}")
    publisher_client = pubsub_v1.PublisherClient()

    try:
        # Load sample data
        sample_file = 'sample_texts.json'
        if not os.path.exists(sample_file):
            print(f"Error: {sample_file} not found. Creating it with default data.")
            default_data = [
                {"id": "1", "text": "This product is absolutely amazing! Highly recommend."},
                {"id": "2", "text": "The customer service was terrible and I'm very disappointed."},
                {"id": "3", "text": "It's okay, nothing special but gets the job done."},
                {"id": "4", "text": "The quality exceeded my expectations, truly fantastic!"},
                {"id": "5", "text": "Never buying from this brand again, complete waste of money."}
            ]
            with open(sample_file, 'w', encoding='utf-8') as f:
                json.dump(default_data, f, indent=2)

        with open(sample_file, 'r', encoding='utf-8') as f:
            sample_texts = json.load(f)

        for entry in sample_texts:
            publish_message(publisher_client, topic_path, entry)
            # Small delay to avoid hitting quotas too fast and ensure sequential processing visibility
            time.sleep(1) 

    except FileNotFoundError:
        print("Error: sample_texts.json not found.")
    except Exception as e:
        print(f"An error occurred during publishing: {e}")
