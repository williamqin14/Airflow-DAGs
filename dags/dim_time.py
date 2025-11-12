# Airflow and Standard Library Includes
from airflow.decorators import dag, task
from airflow.exceptions import AirflowFailException
import logging, time
from airflow.providers.microsoft.mssql.hooks.mssql import MsSqlHook
from includes.dim_time_lib import generate_dim_time

@dag(
    schedule=None,          # or schedule_interval=None on older Airflow
    catchup=False,
    tags=["IST346", "testing"]
)
def dim_time():

    @task
    def load():
        """
        Load sakila_dwh.dim_time by generating rows, truncating the table,
        and bulk copying. Temporarily drops FK on fact_rental.
        """
        verification_sql = "SELECT COUNT(*) FROM [sakila_dwh].[dim_time]"
        logger = logging.getLogger(__name__)

        # Get connection
        hook_db = MsSqlHook(mssql_conn_id="cisat_sql")
        conn = hook_db.get_conn()
        cursor = conn.cursor()

        # Generate data
        times = generate_dim_time()
        rows = times["values"]

        # Drop the FK that references dim_time (so TRUNCATE will work)
        cursor.execute("""
            IF EXISTS (
                SELECT 1
                FROM sys.foreign_keys
                WHERE name = N'FK_fact_rentaltime'
                  AND parent_object_id = OBJECT_ID(N'sakila_dwh.fact_rental')
            )
            ALTER TABLE [sakila_dwh].[fact_rental]
            DROP CONSTRAINT [FK_fact_rentaltime];
        """)

        # Truncate & load
        cursor.execute("TRUNCATE TABLE [sakila_dwh].[dim_time];")
        start = time.perf_counter()
        conn.bulk_copy("[sakila_dwh].[dim_time]", rows)
        insert_duration = time.perf_counter() - start
        logger.info(f"Batch insert took {insert_duration:0.4f} seconds.")

        # Re-create FK
        cursor.execute("""
            ALTER TABLE [sakila_dwh].[fact_rental]
            ADD CONSTRAINT [FK_fact_rentaltime]
                FOREIGN KEY([rental_time_key])
                REFERENCES [sakila_dwh].[dim_time] ([time_key]);
        """)

        # Verify
        conn.commit()
        cursor.execute(verification_sql)
        loaded_count = cursor.fetchone()[0]
        expected = len(rows)
        if loaded_count != expected:
            msg = f"Failed to insert all rows into table. Loaded {loaded_count} of {expected} rows."
            logger.error(msg)
            cursor.close(); conn.close()
            raise AirflowFailException(msg)

        success_msg = f"Success: {expected} rows loaded in {insert_duration:0.4f} seconds."
        logger.info(success_msg)

        cursor.close()
        conn.close()
        return success_msg

    load()

dim_time()
