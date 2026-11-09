# System Architecture Diagram

```mermaid
graph TD
    A[Frontend - React/Vite] --> B{API Gateway}
    B --> C[Auth Service - JWT]
    B --> D[Interview Session Service]
    B --> E[Question Bank Service]
    B --> F[Evaluation Service]
    B --> G[Code Runner Service]
    B --> H[Media Service]
    B --> I[Analytics Service]

    D --> J[(PostgreSQL - Questions)]
    D --> K[(Redis - Sessions)]

    E --> J

    F --> L[(ML/NLP Models)]
    F --> J

    G --> M[Docker/Firecracker Sandbox]
    G --> J

    H --> N[(S3 - Recordings)]

    I --> O[(PostgreSQL - Analytics)]
    I --> P[(Clickhouse - Reporting)]

    style A fill:#4ade80
    style B fill:#60a5fa
    style C fill:#fbbf24
    style D fill:#fbbf24
    style E fill:#fbbf24
    style F fill:#fbbf24
    style G fill:#fbbf24
    style H fill:#fbbf24
    style I fill:#fbbf24
    style J fill:#c084fc
    style K fill:#c084fc
    style L fill:#c084fc
    style M fill:#c084fc
    style N fill:#c084fc
    style O fill:#c084fc
    style P fill:#c084fc

    classDef service fill:#fbbf24,stroke:#333;
    classDef database fill:#c084fc,stroke:#333;
    classDef frontend fill:#4ade80,stroke:#333;
    classDef gateway fill:#60a5fa,stroke:#333;
```

## Interview Flow

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant API
    participant SessionService
    participant QuestionService
    participant EvaluationService
    participant Database

    User->>Frontend: Start Interview
    Frontend->>API: POST /interview/start
    API->>SessionService: Create Session
    SessionService->>Database: Store Session
    SessionService-->>API: Session ID
    API-->>Frontend: Session Response

    User->>Frontend: Request Question
    Frontend->>API: GET /interview/question
    API->>QuestionService: Get Question
    QuestionService->>Database: Query Questions
    Database-->>QuestionService: Question Data
    QuestionService-->>API: Question
    API-->>Frontend: Question

    User->>Frontend: Submit Answer
    Frontend->>API: POST /interview/submit
    API->>SessionService: Store Answer
    SessionService->>Database: Save Answer
    SessionService-->>API: Confirmation
    API-->>Frontend: Confirmation

    User->>Frontend: Evaluate Round
    Frontend->>API: POST /interview/evaluate
    API->>EvaluationService: Evaluate Answers
    EvaluationService->>Database: Get Answers
    Database-->>EvaluationService: Answer Data
    EvaluationService-->>API: Scores
    API->>SessionService: Update Scores
    SessionService->>Database: Save Scores
    SessionService-->>API: Updated Session
    API-->>Frontend: Results

    User->>Frontend: View Results
    Frontend->>API: GET /interview/results
    API->>SessionService: Get Results
    SessionService->>Database: Query Results
    Database-->>SessionService: Results Data
    SessionService-->>API: Results
    API-->>Frontend: Final Results
```