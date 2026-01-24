# Homework 1: Docker, SQL and Terraform  
This repository contains the solution for Homework 1.  
It covers local PostgreSQL setup with Docker, data ingestion and SQL queries.

## Environment
PostgreSQL is running in Docker:
```bash
docker run -d --name postgres \
  -e POSTGRES_USER=root \
  -e POSTGRES_PASSWORD=root \
  -e POSTGRES_DB=ny_taxi \
  -p 5432:5432 \
  -v ny_taxi_postgres_data:/var/lib/postgresql/data \
  postgres:18
```
Connect to the database:
```bash
docker exec -it postgres psql -U root -d ny_taxi
```
## Data ingestion
Input data is stored locally in the data/ directory.
Ingestion is performed using a parameterized script:

```bash
python ingest_data.py \
  --pg-user=<user> \
  --pg-pass=<password> \
  --pg-host=<host> \
  --pg-port=<port> \
  --pg-db=<database> \
  --target-table=<table_name> \
  --year=<year> \
  --month=<month> \
  --chunksize=<chunk_size>
```
## Answers
Question 1. What's the version of pip in the python:3.13 image?
```bash
docker run -it --entrypoint=bash  python:3.13.11-slim
pip -V
```
Output: "pip 25.3 from /usr/local/lib/python3.13/site-packages/pip (python 3.13)".

Questions 3 - 6:
All SQL queries used to answer questions 3–6 are stored [here](https://github.com/IlyadI/data_engineering-zoomcamp_2026/blob/main/sql/ny_taxi.sql).
