#!/bin/bash

set -e

export AIRFLOW_HOME=$(pwd)/airflow

echo "AIRFLOW_HOME is set to: $AIRFLOW_HOME"

mkdir -p "$AIRFLOW_HOME/dags"
mkdir -p "$AIRFLOW_HOME/logs"
mkdir -p "$AIRFLOW_HOME/plugins"

echo "Copying DAG file..."
cp dags/airline_ops_pipeline.py "$AIRFLOW_HOME/dags/airline_ops_pipeline.py"

echo "Initializing Airflow database..."
airflow db migrate

echo "Creating Airflow admin user if needed..."
airflow users create \
    --username admin \
    --firstname Admin \
    --lastname User \
    --role Admin \
    --email admin@example.com \
    --password admin || true

echo "Airflow setup complete."
echo "Start the webserver with:"
echo "export AIRFLOW_HOME=$(pwd)/airflow"
echo "airflow webserver --port 8080"
echo ""
echo "In a second terminal, start the scheduler with:"
echo "export AIRFLOW_HOME=$(pwd)/airflow"
echo "airflow scheduler"