IF OBJECT_ID('stage.SALES','U') IS NULL
CREATE TABLE stage.SALES
(
    prod_id int,
    cust_id int,
    time_id datetime,
    channel_id char(1),
    promo_id int,
    quantity_sold int,
    amount_sold decimal(10,2)
);
GO

IF OBJECT_ID('stage.PRODUCTS','U') IS NULL
CREATE TABLE stage.PRODUCTS
(
    prod_id int,
    prod_name varchar(50),
    prod_desc varchar(4000),
    prod_subcategory varchar(50),
    prod_subcat_desc varchar(2000),
    prod_category varchar(50),
    prod_cat_desc varchar(2000),
    prod_weight_class int,
    prod_unit_of_measure varchar(20),
    prod_pack_size varchar(30),
    supplier_id int,
    prod_status varchar(20),
    prod_list_price decimal(8,2),
    prod_min_price decimal(8,2),
    prod_total varchar(13)
);
GO

IF OBJECT_ID('stage.CHANNELS','U') IS NULL
CREATE TABLE stage.CHANNELS
(
    channel_id char(1),
    channel_desc varchar(20),
    channel_class varchar(20),
    channel_total varchar(13)
);
GO
