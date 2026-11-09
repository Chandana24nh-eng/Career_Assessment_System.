# Interview Flow Diagram

```mermaid
graph TD
    A[Start Interview] --> B[Instructions Page]
    B --> C[Initialize Session]
    C --> D[Round 1: MCQs/Personality]
    D --> E{Submit Answers}
    E --> F[Round 2: Coding/Situational]
    F --> G{Submit Answers}
    G --> H[Round 3: Problem-Solving/Communication]
    H --> I{Submit Answers}
    I --> J[Round 4: HR/Logical]
    J --> K{Submit Answers}
    K --> L[Evaluate All Rounds]
    L --> M[Generate Results]
    M --> N[Display Score & Feedback]

    style A fill:#4ade80
    style B fill:#60a5fa
    style C fill:#fbbf24
    style D fill:#60a5fa
    style F fill:#60a5fa
    style H fill:#60a5fa
    style J fill:#60a5fa
    style L fill:#fbbf24
    style M fill:#fbbf24
    style N fill:#4ade80
```

## Technical Interview Track
```mermaid
graph TD
    T1[Round 1: MCQs] --> T2[Round 2: Coding]
    T2 --> T3[Round 3: Problem-Solving]
    T3 --> T4[Round 4: HR/Communication]

    style T1 fill:#60a5fa
    style T2 fill:#60a5fa
    style T3 fill:#60a5fa
    style T4 fill:#60a5fa
```

## Non-Technical Interview Track
```mermaid
graph TD
    NT1[Round 1: Personality] --> NT2[Round 2: Situational]
    NT2 --> NT3[Round 3: Communication]
    NT3 --> NT4[Round 4: Logical]

    style NT1 fill:#f87171
    style NT2 fill:#f87171
    style NT3 fill:#f87171
    style NT4 fill:#f87171
```

## Backend API Flow
```mermaid
graph LR
    A[Client] --> B[POST /start]
    B --> C[GET /questions/:round]
    C --> D[POST /submit/:round]
    D --> E[POST /evaluate]
    E --> F[GET /results]

    style A fill:#94a3b8
    style B fill:#4ade80
    style C fill:#60a5fa
    style D fill:#fbbf24
    style E fill:#f87171
    style F fill:#4ade80
```