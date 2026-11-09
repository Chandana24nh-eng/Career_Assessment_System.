# ML/NLP Services Architecture Diagram

```mermaid
graph TD
    A[Frontend - React] --> B[Backend - Flask/Node]
    B --> C[Chatbot Interview Agent - 5005]
    C --> D[Answer Scoring Service - 5001]
    C --> E[Soft Skills Classifier - 5002]
    C --> F[Sentiment Analyzer - 5003]
    C --> G[Feedback Generator - 5004]
    D --> H[(Database)]
    E --> H
    F --> H
    G --> H
    B --> H
```