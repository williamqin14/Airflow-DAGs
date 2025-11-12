TRUNCATE TABLE dbo.summary_sales;

INSERT INTO dbo.summary_sales
    (
    channel_name, product_category, transaction_date,
    dollar_sales, unit_sales, dollar_cost
    )
SELECT
    c.channel_desc                          AS channel_name,
    p.prod_category                         AS product_category,
    CAST(s.time_id AS date)                 AS transaction_date,
    SUM(s.amount_sold)                      AS dollar_sales,
    SUM(s.quantity_sold)                    AS unit_sales,
    SUM(s.quantity_sold * p.prod_min_price) AS dollar_cost
FROM stage.SALES    AS s
    JOIN stage.PRODUCTS AS p ON p.prod_id    = s.prod_id
    JOIN stage.CHANNELS AS c ON c.channel_id = s.channel_id
WHERE s.time_id BETWEEN '1998-01-01' AND '1998-12-31'
GROUP BY c.channel_desc, p.prod_category, CAST(s.time_id AS date);
