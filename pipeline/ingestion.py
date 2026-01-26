#!/usr/bin/env python
# coding: utf-8

import click
import pandas as pd
from sqlalchemy import create_engine
from tqdm.auto import tqdm

@click.command()
@click.option('--pg-user', default='root', help='PostgreSQL username')
@click.option('--pg-pass', default='root', help='PostgreSQL password')
@click.option('--pg-host', default='localhost', help='PostgreSQL host')
@click.option('--pg-port', default=5432, type=int, help='PostgreSQL port')
@click.option('--pg-db', default='ny_taxi', help='PostgreSQL database name')
@click.option('--year', default=2021, type=int, help='Year of taxi data')
@click.option('--month', default=1, type=int, help='Month of taxi data')
@click.option('--target-table', default='yellow_taxi_data', help='Target table name')
@click.option('--chunksize', default=100000, type=int, help='Chunk size for ingestion')

def run(pg_user, pg_pass, pg_host, pg_port, pg_db, year, month, target_table, chunksize):

    prefix = 'https://d37ci6vzurychx.cloudfront.net/trip-data/'
    url = f'{prefix}yellow_tripdata_{year}-{month:02d}.parquet'

    engine = create_engine(
        f'postgresql://{pg_user}:{pg_pass}@{pg_host}:{pg_port}/{pg_db}'
    )

    print("reading parquet file...")
    df = pd.read_parquet(url)

    total = 0
    first = True

    for start in tqdm(range(0, len(df), chunksize)):
        df_chunk = df.iloc[start:start + chunksize]

        if first:
            df_chunk.to_sql(
                name=target_table,
                con=engine,
                if_exists="replace",
                index=False
            )
            first = False
            print("\nTable created")

        else:
            df_chunk.to_sql(
                name=target_table,
                con=engine,
                if_exists="append",
                index=False
            )

        inserted = len(df_chunk)
        total += inserted

        print("\nInserted chunk of size:", inserted)
        print("Total inserted:", total)

    print(f"\nIngestion completed. Total rows inserted: {total}")

if __name__ == "__main__":
    run()