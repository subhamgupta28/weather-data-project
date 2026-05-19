from airflow import DAG
from airflow.providers.docker.operators.docker import DockerOperator
from datetime import datetime, timedelta
from docker.types import Mount

default_args = {
    "owner": "airflow",
    'start_date': '2026-05-10',
    'catchup': False,
}

with DAG(
    dag_id="weather_dbt_orchestrator",
    default_args=default_args,
    start_date=datetime(2026, 5, 10),
    schedule_interval=timedelta(minutes=10),
    catchup=False,
) as dag:

    dbt_run = DockerOperator(
        task_id="dbt_run",
        image="airflow-dbt",   # image built from your docker-compose service
        api_version="auto",
        auto_remove=True,
        docker_url="unix://var/run/docker.sock",
        network_mode="airflow_airflow-net",
        working_dir="/usr/app",
        command="dbt run --project-dir weather_pipeline",
        mounts=[
            Mount(
                source="/home/subham/Projects/repos/weather-data-project/airflow/dbt/weather_pipeline",
                target="/usr/app",
                type="bind",
            ),
            Mount(
                source="/home/subham/Projects/repos/weather-data-project/airflow/profiles",
                target="/root/.dbt",
                type="bind",
            ),
        ],
        
    )