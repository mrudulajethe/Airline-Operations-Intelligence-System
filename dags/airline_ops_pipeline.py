from datetime import datetime
from pathlib import Path
import subprocess

from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.python import PythonOperator


PROJECT_ROOT = Path("/opt/airflow/project")

def run_command(command: str):
    """
    Runs a shell command from the project root.
    """
    result = subprocess.run(
        command,
        shell=True,
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
    )

    print("STDOUT:")
    print(result.stdout)

    print("STDERR:")
    print(result.stderr)

    if result.returncode != 0:
        raise RuntimeError(
            f"Command failed with exit code {result.returncode}: {command}"
        )


default_args = {
    "owner": "mrudula",
    "depends_on_past": False,
    "retries": 1,
}


with DAG(
    dag_id="airline_ops_intelligence_pipeline",
    default_args=default_args,
    description="End-to-end pipeline for airline operations intelligence system",
    start_date=datetime(2024, 1, 1),
    schedule_interval=None,
    catchup=False,
    tags=["airline-ops", "data-engineering", "ml"],
) as dag:

    check_project_structure = BashOperator(
        task_id="check_project_structure",
        bash_command="""
        echo "Checking project structure..."
        pwd
        ls
        test -f data/raw/International_Report_Departures_20260426.csv
        test -f src/extract/clean_departures_data.py
        test -f src/load/load_departures_to_postgres.py
        test -d dbt_airline_ops
        """,
        cwd=str(PROJECT_ROOT),
    )

    clean_departures_data = PythonOperator(
        task_id="clean_departures_data",
        python_callable=run_command,
        op_kwargs={
            "command": "PYTHONPATH=. python src/extract/clean_departures_data.py"
        },
    )

    load_departures_to_postgres = PythonOperator(
        task_id="load_departures_to_postgres",
        python_callable=run_command,
        op_kwargs={
            "command": "PYTHONPATH=. python src/load/load_departures_to_postgres.py"
        },
    )

    create_analytics_views = PythonOperator(
        task_id="create_analytics_views",
        python_callable=run_command,
        op_kwargs={
            "command": "PYTHONPATH=. python src/load/create_analytics_views.py"
        },
    )

    run_dbt_models = PythonOperator(
        task_id="run_dbt_models",
        python_callable=run_command,
        op_kwargs={
            "command": "cd dbt_airline_ops && dbt run"
        },
    )

    test_dbt_models = PythonOperator(
        task_id="test_dbt_models",
        python_callable=run_command,
        op_kwargs={
            "command": "cd dbt_airline_ops && dbt test"
        },
    )

    build_model_dataset = PythonOperator(
        task_id="build_model_dataset",
        python_callable=run_command,
        op_kwargs={
            "command": "PYTHONPATH=. python src/features/build_model_dataset.py"
        },
    )

    train_xgboost_model = PythonOperator(
        task_id="train_xgboost_model",
        python_callable=run_command,
        op_kwargs={
            "command": "PYTHONPATH=. python src/models/train_xgboost_delay_proxy.py"
        },
    )

    (
        check_project_structure
        >> clean_departures_data
        >> load_departures_to_postgres
        >> create_analytics_views
        >> run_dbt_models
        >> test_dbt_models
        >> build_model_dataset
        >> train_xgboost_model
    )