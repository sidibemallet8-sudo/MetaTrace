# META TRACE Architecture

```mermaid
flowchart LR
  App[Instrumented application] -->|OTLP HTTP JSON| API[FastAPI]
  API --> Normalize[OTLP normalizer]
  Normalize --> DB[(SQLite / SQLAlchemy)]
  Repo[Authorized local Git repo] --> Git[Read-only Git and source analysis]
  Git --> API
  UI[React + TypeScript] -->|REST| API
  DB --> UI
```

Runtime spans, static code declarations and commits are separate observations. Static analysis does not prove execution. Temporal proximity does not prove causation.
