#!/usr/bin/env python
# coding: utf-8

import math
import pandas as pd
from sqlalchemy import create_engine, text
from tqdm.auto import tqdm


def ingest_zones_csv(
    csv_path: str,
    engine,
    target_table: str = "taxi_zone_lookup",
) -> None:
    zones = pd.read_csv(csv_path)
    # оставить как есть (в файле обычно: LocationID, Borough, Zone, service_zone)
    zones.to_sql(name=target_table, con=engine, if_exists="replace", index=False)
    print(f"Zones loaded into {target_table}: {len(zones)} rows")


def ingest_trips_parquet(
    parquet_path: str,
    engine,
    target_table: str,
    chunksize: int = 100000,
) -> None:
    # читаем parquet целиком (pandas не умеет stream chunks как read_csv)
    df = pd.read_parquet(parquet_path)

    # green taxi даты
    if "lpep_pickup_datetime" in df.columns:
        df["lpep_pickup_datetime"] = pd.to_datetime(df["lpep_pickup_datetime"], errors="coerce")
    if "lpep_dropoff_datetime" in df.columns:
        df["lpep_dropoff_datetime"] = pd.to_datetime(df["lpep_dropoff_datetime"], errors="coerce")

    # создаём таблицу по схеме
    df.head(0).to_sql(name=target_table, con=engine, if_exists="replace", index=False)
    print(f"Table {target_table} created")

    total = len(df)
    if total == 0:
        print("No rows in parquet, nothing to ingest")
        return

    n_chunks = math.ceil(total / chunksize)

    for i in tqdm(range(n_chunks), desc=f"Ingest {target_table}"):
        start = i * chunksize
        end = min(start + chunksize, total)
        df_chunk = df.iloc[start:end]

        df_chunk.to_sql(name=target_table, con=engine, if_exists="append", index=False)
        # tqdm уже показывает прогресс; это сообщение можно оставить/убрать
        # print(f"Inserted chunk: {len(df_chunk)}")

    print(f"Done ingesting to {target_table}: {total} rows")


def create_indexes(engine, trips_table: str, zones_table: str) -> None:
    # Ускорит домашние запросы (фильтр по дате + join по зонам)
    stmts = [
        f'CREATE INDEX IF NOT EXISTS idx_{trips_table}_pickup_dt ON {trips_table} ("lpep_pickup_datetime");',
        f'CREATE INDEX IF NOT EXISTS idx_{trips_table}_pu_loc ON {trips_table} ("PULocationID");',
        f'CREATE INDEX IF NOT EXISTS idx_{trips_table}_do_loc ON {trips_table} ("DOLocationID");',
        f'CREATE INDEX IF NOT EXISTS idx_{zones_table}_locationid ON {zones_table} ("LocationID");',
    ]
    with engine.begin() as conn:
        for s in stmts:
            conn.execute(text(s))
    print("Indexes created")


def main():
    # Postgres
    pg_user = "root"
    pg_pass = "root"
    pg_host = "127.0.0.1"  # важно: не localhost (Windows/IPv6)
    pg_port = "5432"
    pg_db = "ny_taxi"

    # локальные файлы
    trips_path = "data/green_tripdata_2025-11.parquet"
    zones_path = "data/taxi_zone_lookup.csv"

    # таблицы
    trips_table = "green_tripdata_2025_11"
    zones_table = "taxi_zone_lookup"

    chunksize = 100000

    # engine: psycopg + отключим ssl (чтобы без сюрпризов)
    engine = create_engine(
        f"postgresql+psycopg://{pg_user}@{pg_host}:{pg_port}/{pg_db}",
        connect_args={"password": pg_pass, "sslmode": "disable"},
        pool_pre_ping=True,
    )

    # (опционально) тест коннекта
    with engine.connect() as conn:
        user = conn.execute(text("select current_user")).fetchone()[0]
        print(f"Connected as: {user}")

    # 1) zones
    ingest_zones_csv(zones_path, engine, target_table=zones_table)

    # 2) trips parquet
    ingest_trips_parquet(trips_path, engine, target_table=trips_table, chunksize=chunksize)

    # 3) индексы
    create_indexes(engine, trips_table=trips_table, zones_table=zones_table)


if __name__ == "__main__":
    main()
