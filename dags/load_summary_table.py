# Airflow and Standard Library Includes
from airflow.sdk import dag, task, task_group
from airflow.exceptions import AirflowFailException
import logging, os

# Airflow providers
from airflow.providers.microsoft.mssql.hooks.mssql import MsSqlHook
from airflow.providers.common.sql.operators.sql import SQLExecuteQueryOperator
from operators.MsSqlCopyOperator import MsSqlCopyOperator


@dag(
    schedule=None,
    catchup=False,
    tags=["IST302", "summary", "Q4"],
    template_searchpath=os.path.join(os.getcwd(), 'dags', 'includes', 'sql')
)
def summary_sales():
    """
    IST302 Q4 (staged):
      1) Ensure dbo.summary_sales exists in cisat_sql (create_IST302_summary_table.sql)
      2) Stage IST302 source tables into cisat_sql.stage (truncate + copy)
      3) Aggregate from stage.* into dbo.summary_sales (populate_IST302_summary_sales.sql)
      4) Verify + log 10 rows
    """

    # -------------------------
    # STEP 1: BUILD TARGET TABLE (cisat_sql.dbo)
    # -------------------------
    @task_group(group_id="build")
    def build():
        create_tbl = SQLExecuteQueryOperator(
            task_id="create_summary_table",
            conn_id="cisat_sql",
            sql="create_IST302_summary_table.sql",
        )
        create_tbl

    # -------------------------
    # STEP 2: STAGE SOURCE TABLES (truncate + copy)
    # -------------------------
    @task_group(group_id="stage_copy")
    def stage_copy():
        @task
        def truncate_stage():
            logger = logging.getLogger(__name__)
            hook = MsSqlHook(mssql_conn_id="cisat_sql")
            conn = hook.get_conn()
            cur = conn.cursor()
            # Ensure stage schema exists; then truncate landing tables if they exist
            cur.execute("IF NOT EXISTS (SELECT * FROM sys.schemas WHERE name='stage') EXEC('CREATE SCHEMA stage');")
            for tbl in ("SALES", "PRODUCTS", "CHANNELS"):
                cur.execute(f"IF OBJECT_ID('stage.{tbl}','U') IS NOT NULL TRUNCATE TABLE stage.{tbl};")
            conn.commit()
            logger.info("Stage schema ensured; stage tables truncated if present.")

        copy_sales = MsSqlCopyOperator(
            task_id="copy_sales",
            src_conn_id="ist302_sql", src_schema="dbo", src_table="SALES",
            dest_conn_id="cisat_sql", dest_schema="stage", dest_table="SALES",
            batch_size=100000, bulk_copy=True
        )
        copy_products = MsSqlCopyOperator(
            task_id="copy_products",
            src_conn_id="ist302_sql", src_schema="dbo", src_table="PRODUCTS",
            dest_conn_id="cisat_sql", dest_schema="stage", dest_table="PRODUCTS",
            batch_size=5000, bulk_copy=False
        )
        copy_channels = MsSqlCopyOperator(
            task_id="copy_channels",
            src_conn_id="ist302_sql", src_schema="dbo", src_table="CHANNELS",
            dest_conn_id="cisat_sql", dest_schema="stage", dest_table="CHANNELS",
            batch_size=5000, bulk_copy=False
        )

        truncate_stage() >> [copy_sales, copy_products, copy_channels]

    # -------------------------
    # STEP 3: AGGREGATE IN cisat_sql.dbo
    # -------------------------
    aggregate_summary = SQLExecuteQueryOperator(
        task_id="aggregate_summary_sales",
        conn_id="cisat_sql",
        sql="populate_IST302_summary_sales.sql",  # reads stage.SALES/PRODUCTS/CHANNELS; fills dbo.summary_sales
    )

    # -------------------------
    # STEP 4: VERIFY + SAMPLE ROWS
    # -------------------------
    @task
    def verify():
        logger = logging.getLogger(__name__)
        hook_db = MsSqlHook(mssql_conn_id="cisat_sql")
        conn = hook_db.get_conn()
        cur = conn.cursor()

        cur.execute("SELECT COUNT(*) FROM dbo.summary_sales;")
        count = cur.fetchone()[0]
        if count == 0:
            raise AirflowFailException("No rows found in dbo.summary_sales after aggregation.")
        logger.info("dbo.summary_sales populated successfully with %s rows", count)

        cur.execute("""
            SELECT TOP 10
                   channel_name, product_category, transaction_date,
                   dollar_sales, unit_sales, dollar_cost
            FROM dbo.summary_sales
            ORDER BY transaction_date, channel_name, product_category;
        """)
        logger.info("----- SAMPLE ROWS (TOP 10) -----")
        for row in cur.fetchall():
            logger.info("%s", row)

    # Orchestration
    build() >> stage_copy() >> aggregate_summary >> verify()


summary_sales()
