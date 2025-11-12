from airflow.sdk import dag, task
from airflow.exceptions import AirflowFailException
import logging, time
import time
# For every database you connect to using Airflow you must install the
# provider.
from airflow.providers.microsoft.mssql.hooks.mssql import MsSqlHook
from includes.dim_date_lib import generate_dim_date


@dag(
    schedule=None,
    catchup=False,
    tags=["IST346", "testing"],
)
def dim_date():
    @task
    def load_dim_date():
        logger = logging.getLogger(__name__)
        dates = generate_dim_date()
        verification_sql = """
            select count(*) from [sakila_dwh].[dim_date]
            """
        # Get the connection to the database that we configured in Airflow
        hook_db = MsSqlHook(mssql_conn_id="cisat_sql")
        conn = hook_db.get_conn()
        # Get the cursor
        cursor = conn.cursor()

        # drop the foreign keys on the fact table before we truncate the dimension
        cursor.execute("alter table [sakila_dwh].[fact_rental] drop constraint if exists [FK_fact_rentaldate]")
        cursor.execute("alter table [sakila_dwh].[fact_rental] drop constraint if exists [FK_fact_returndate]")

        # First truncate the [dim_date] table
        cursor.execute("truncate table [sakila_dwh].[dim_date]")

        start = time.perf_counter()  # start timer

        # Use bulk_copy to do the insert
        conn.bulk_copy("[sakila_dwh].[dim_date]", dates['values'])

        end = time.perf_counter()  # end our timer

        # Calculate how long our insert took
        insert_duration = end - start
        logger.info(f"Batch insert took {insert_duration:0.4f} seconds.")

        # replace the foreign key relationships on the fact table
        cursor.execute("""ALTER TABLE [sakila_dwh].[fact_rental]
            ADD CONSTRAINT [FK_fact_rentaldate] FOREIGN KEY([rental_date_key])
            REFERENCES [sakila_dwh].[dim_date] ([date_key])""")

        cursor.execute("""ALTER TABLE [sakila_dwh].[fact_rental]
            ADD CONSTRAINT [FK_fact_returndate] FOREIGN KEY([return_date_key])
            REFERENCES [sakila_dwh].[dim_date] ([date_key])""")

        # Commit the changes
        conn.commit()

        # Verify that all data was loaded successfully
        # If all data was not loaded, fail the job by raising an
        # AirflowFailException
        cursor.execute(verification_sql)
        row = cursor.fetchone()
        if row[0] != len(dates['values']):
            msg = f"Failed to insert all rows into table dim_date. Loaded {row[0]} of {len(dates['values'])} rows."
            logger.error(msg)
            raise AirflowFailException(msg)

        # Log our success
        success_msg = f"Success {len(dates['values'])} rows loaded in {insert_duration:0.4f} seconds."
        logger.info(success_msg)
        return(success_msg)

    load_dim_date()

dim_date()



