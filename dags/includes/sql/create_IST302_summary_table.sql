IF OBJECT_ID('dbo.summary_sales','U') IS NULL
BEGIN
    CREATE TABLE dbo.summary_sales
    (
        channel_name varchar(200) NOT NULL,
        product_category varchar(200) NOT NULL,
        transaction_date date NOT NULL,
        dollar_sales decimal(18,2) NOT NULL,
        unit_sales int NOT NULL,
        dollar_cost decimal(18,2) NOT NULL
    );
END
