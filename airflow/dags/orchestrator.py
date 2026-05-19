from airflow import DAG
from datetime import datetime, timedelta
from airflow.operators.python import PythonOperator
from airflow.providers.docker.operators.docker import DockerOperator
from docker.types import Mount
import sys

sys.path.append('/opt/airflow/api-request')
from fetch_weather import main
    
# Default arguments
default_args = {
    'description': 'DAG for orchestrating weather data collection and processing',
    'start_date': '2026-05-10',
    'catchup': False,
}

# Define the DAG


dag = DAG(
    dag_id='weather_data_orchestrator',
    default_args=default_args,
    schedule_interval=timedelta(minutes=30),
)


task1 = PythonOperator(
    task_id='collect_weather_data',
    python_callable=main,
    dag=dag,
)

task2 = DockerOperator(
    task_id="dbt_run",
    image="airflow-dbt",   # image built from your docker-compose service
    api_version="auto",
    auto_remove=True,
    docker_url="unix://var/run/docker.sock",
    network_mode="airflow_airflow-net",
    working_dir="/usr/app",
    command="dbt run --project-dir weather_pipeline",
    mount_tmp_dir=False,
    mounts=[
        Mount(
            source="/home/subham/Projects/repos/weather-data-project/airflow/dbt",
            target="/usr/app",
            type="bind",
        ),
        Mount(
            source="/home/subham/Projects/repos/weather-data-project/airflow/profiles",
            target="/root/.dbt",
            type="bind",
        ),
    ],
    dag=dag,
)

task1 >> task2