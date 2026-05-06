# Real-time Sentiment Analysis Inference Pipeline on GCP

A scalable, event-driven sentiment analysis pipeline built using Google Cloud Pub/Sub and Google Cloud Functions. This system automatically processes text data published to a message queue and performs sentiment inference using a lightweight model.

## Architecture

```mermaid
graph LR
    A[Publisher Script] -- JSON Message --> B((GCP Pub/Sub))
    B -- Trigger --> C[GCP Cloud Function]
    C -- Load Model --> D[NLTK VADER]
    C -- Inference Result --> E[GCP Cloud Logging]
```

## Features

- **Event-Driven**: Fully automated processing triggered by message arrival.
- **Serverless**: Zero server management using Cloud Functions.
- **Scalable**: Automatically scales with message volume.
- **Real-time**: Immediate inference and logging.
- **Observability**: Integrated with Google Cloud Logging.

## Prerequisites

- Google Cloud Platform account with billing enabled.
- [gcloud CLI](https://cloud.google.com/sdk/docs/install) installed and authenticated.
- Python 3.9 or newer installed locally.

## Project Setup

### 1. Enable GCP APIs
Run the following commands to enable the required services:
```bash
gcloud services enable pubsub.googleapis.com \
    cloudfunctions.googleapis.com \
    cloudbuild.googleapis.com \
    logging.googleapis.com
```

### 2. Create Pub/Sub Resources
```bash
# Create Topic
gcloud pubsub topics create sentiment-input

# Create Subscription
gcloud pubsub subscriptions create sentiment-input-subscription \
    --topic=sentiment-input \
    --ack-deadline=10 \
    --message-retention-duration=604800s
```

## Deployment

### Deploy the Cloud Function
Navigate to the root directory and run:
```bash
gcloud functions deploy sentiment-analyzer-function \
    --runtime python311 \
    --trigger-topic sentiment-input \
    --entry-point process_pubsub_message \
    --memory 256MB \
    --region us-central1 \
    --source ./sentiment_analyzer \
    --set-env-vars GCP_PROJECT_ID=$(gcloud config get-value project)
```

## Usage

### 1. Install Publisher Dependencies
```bash
pip install -r publisher_requirements.txt
```

### 2. Configure Environment
```bash
# Windows (PowerShell)
$env:GCP_PROJECT_ID = "your-project-id"
$env:PUB_SUB_TOPIC_ID = "sentiment-input"

# Linux/macOS
export GCP_PROJECT_ID="your-project-id"
export PUB_SUB_TOPIC_ID="sentiment-input"
```

### 3. Run the Publisher
```bash
python publisher.py
```

## Testing

### Local Unit Tests
Run the following command to verify the sentiment analysis logic:
```bash
python -m unittest tests/test_sentiment.py
```

## Error Handling & Logging
The pipeline handles the following scenarios:
- **Malformed JSON**: Logged as an error.
- **Missing Text Field**: Logged as a warning.
- **Inference Errors**: Caught and logged with context.

All results and errors are visible in the [Google Cloud Console Logging page](https://console.cloud.google.com/logs).
