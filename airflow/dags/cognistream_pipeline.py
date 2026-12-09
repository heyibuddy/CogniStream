\"\"\"Example Airflow DAG. Mount backend/app and data into the Airflow worker.\"\"\"
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator

with DAG(
    dag_id="cognistream_daily_pipeline",
    start_date=datetime(2025, 1, 1),
    schedule="@daily",
    catchup=False,
    default_args={"owner": "cognistream", "retries": 1,
                  "retry_delay": timedelta(minutes=5)},
    tags=["cognistream", "analytics"],
) as dag:
    generate_mock_events = BashOperator(
        task_id="generate_mock_events",
        bash_command="python -m app.generate_data --days 14 --developers 8",
    )
    validate_and_transform = BashOperator(
        task_id="validate_and_transform",
        bash_command="python -c \"from app.analytics import calculate; d=calculate(); assert d['summary']['total_events'] > 0; print(d['summary'])\"",
    )
    generate_mock_events >> validate_and_transform
