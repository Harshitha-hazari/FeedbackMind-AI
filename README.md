# FeedbackMind AI

## AI-Powered Customer Feedback Intelligence Agent

FeedbackMind AI is a memory-driven customer feedback analysis system that processes customer reviews, identifies recurring issues, tracks historical patterns, and provides evidence-based insights.

## Problem Statement

Organizations receive customer feedback through multiple channels. Manually analyzing large amounts of feedback makes it difficult to identify recurring complaints, recognize emerging problems, and track whether corrective actions are effective.

FeedbackMind AI aims to centralize this process using natural language processing, machine learning, semantic clustering, and persistent memory.

## Key Features

- Customer feedback analysis
- Sentiment classification
- Aspect-based sentiment analysis
- Emotion and intent detection
- Complaint categorization
- Urgency classification
- Semantic issue clustering
- Persistent feedback memory using SQLite
- Historical trend analysis
- Evidence-based question answering
- Decision memory and outcome tracking
- Explainable analysis
- CSV upload and report export
- Interactive Streamlit dashboard

## Technology Stack

| Component               | Technology            |
| ----------------------- | --------------------- |
| Programming Language    | Python                |
| Frontend                | Streamlit             |
| Database                | SQLite                |
| Data Processing         | Pandas, NumPy         |
| Sentiment Analysis      | VADER                 |
| Machine Learning        | Scikit-learn          |
| Semantic Embeddings     | Sentence Transformers |
| Deep Learning Framework | PyTorch               |
| Visualization           | Plotly                |
| Testing                 | Pytest                |

## System Architecture

1. Feedback is entered manually or uploaded through CSV.
2. The analysis engine identifies sentiment, aspects, emotions, and urgency.
3. Sentence embeddings support semantic issue clustering.
4. Feedback records are stored in SQLite.
5. Trend analysis compares historical feedback periods.
6. The agent selects available analysis and retrieval tools.
7. The system presents evidence-based insights through Streamlit.
8. Decisions and observed outcomes can be recorded for future review.

## Installation

Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd FeedbackMind-AI
```

Create a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Run the application:

```bash
streamlit run app.py
```

## Testing

Run the test suite:

```bash
python -m pytest -v
```

## Demo

Use `data/demo_feedback.csv` to demonstrate the feedback analysis workflow.

## Limitations

- Sentiment and aspect analysis use a combination of established NLP tools and heuristic rules.
- Keyword-based emotion, intent, and urgency detection may miss context.
- Semantic clustering depends on embedding similarity and category matching.
- Historical comparisons require sufficient records across different time periods.
- Recorded decisions and subsequent feedback do not establish that a decision caused an observed improvement.
- The current agent uses rule-based tool orchestration rather than an autonomous large language model.

## Future Enhancements

- Advanced contextual sentiment models
- Improved multi-label classification
- Integration with external customer feedback platforms
- More robust temporal trend detection
- Larger human-labelled evaluation datasets
- Production-grade authentication and deployment infrastructure

## Project Status

Developed as a AI agent for a hackathon project called Hack With Hyderabad.
