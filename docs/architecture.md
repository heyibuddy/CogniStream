# Architecture

1. **Sources:** synthetic event adapters represent GitHub, Jira, Slack, and VS Code.
2. **Ingestion:** `generate_data.py` writes a normalized CSV event stream.
3. **Transformation:** Polars parses timestamps, labels event classes, and calculates developer/day metrics.
4. **Serving:** FastAPI exposes JSON endpoints.
5. **Storage:** CSV is the portable demo source; ClickHouse schema and optional adapter are provided for an OLAP deployment.
6. **Presentation:** React renders the dashboard from API responses.
7. **Orchestration:** the Airflow DAG demonstrates a scheduled generate → validate → transform pipeline.

```mermaid
flowchart TD
  A[GitHub / Jira / Slack / VS Code mock sources] --> B[Python event generator]
  B --> C[Raw CSV events]
  C --> D[Polars transformations]
  D --> E[Flow blocks and KPI metrics]
  E --> F[FastAPI]
  F --> G[React + Vite dashboard]
  C -. optional persistence .-> H[(ClickHouse)]
  I[Apache Airflow DAG] --> B
  I --> D
```
