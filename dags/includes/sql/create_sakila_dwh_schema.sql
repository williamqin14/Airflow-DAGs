/* ===========================================================
   Sakila DW -> Your DB (schema: sakila_dwh)
   Copy via SELECT INTO, then add PKs & FKs per ERD
   =========================================================== */

-- 0) Ensure target schema exists
IF SCHEMA_ID(N'sakila_dwh') IS NULL
    EXEC('CREATE SCHEMA sakila_dwh');
GO

/* -----------------------------------------------------------
   1) Clean up existing target tables (drop in FK-safe order)
   ----------------------------------------------------------- */
IF OBJECT_ID('sakila_dwh.fact_rental','U') IS NOT NULL DROP TABLE sakila_dwh.fact_rental;
IF OBJECT_ID('sakila_dwh.dim_film_actor_bridge','U') IS NOT NULL DROP TABLE sakila_dwh.dim_film_actor_bridge;

IF OBJECT_ID('sakila_dwh.dim_time','U')    IS NOT NULL DROP TABLE sakila_dwh.dim_time;
IF OBJECT_ID('sakila_dwh.dim_date','U')    IS NOT NULL DROP TABLE sakila_dwh.dim_date;
IF OBJECT_ID('sakila_dwh.dim_staff','U')   IS NOT NULL DROP TABLE sakila_dwh.dim_staff;
IF OBJECT_ID('sakila_dwh.dim_store','U')   IS NOT NULL DROP TABLE sakila_dwh.dim_store;
IF OBJECT_ID('sakila_dwh.dim_customer','U')IS NOT NULL DROP TABLE sakila_dwh.dim_customer;
IF OBJECT_ID('sakila_dwh.dim_actor','U')   IS NOT NULL DROP TABLE sakila_dwh.dim_actor;
IF OBJECT_ID('sakila_dwh.dim_film','U')    IS NOT NULL DROP TABLE sakila_dwh.dim_film;
GO

/* -----------------------------------------------------------
   2) Copy tables from source DB using SELECT INTO
   (Types & data come from the source; keys will be added later)
   ----------------------------------------------------------- */
-- what?
SELECT *
INTO sakila_dwh.dim_film
FROM Sakila_DW.dbo.dim_film;

SELECT *
INTO sakila_dwh.dim_actor
FROM Sakila_DW.dbo.dim_actor;

SELECT *
INTO sakila_dwh.dim_film_actor_bridge
FROM Sakila_DW.dbo.dim_film_actor_bridge;

-- who? / where?
SELECT *
INTO sakila_dwh.dim_customer
FROM Sakila_DW.dbo.dim_customer;

SELECT *
INTO sakila_dwh.dim_store
FROM Sakila_DW.dbo.dim_store;

SELECT *
INTO sakila_dwh.dim_staff
FROM Sakila_DW.dbo.dim_staff;

-- when?
SELECT *
INTO sakila_dwh.dim_date
FROM Sakila_DW.dbo.dim_date;

SELECT *
INTO sakila_dwh.dim_time
FROM Sakila_DW.dbo.dim_time;

-- fact
SELECT *
INTO sakila_dwh.fact_rental
FROM Sakila_DW.dbo.fact_rental;
GO

-- /* -----------------------------------------------------------
--    3) Primary keys (per ERD)
--    ----------------------------------------------------------- */
ALTER TABLE sakila_dwh.dim_film
  ADD CONSTRAINT PK_dim_film PRIMARY KEY (film_key);

ALTER TABLE sakila_dwh.dim_actor
  ADD CONSTRAINT PK_dim_actor PRIMARY KEY (actor_key);

ALTER TABLE sakila_dwh.dim_film_actor_bridge
  ADD CONSTRAINT PK_dim_film_actor_bridge PRIMARY KEY (film_key, actor_key);

ALTER TABLE sakila_dwh.dim_customer
  ADD CONSTRAINT PK_dim_customer PRIMARY KEY (customer_key);

ALTER TABLE sakila_dwh.dim_store
  ADD CONSTRAINT PK_dim_store PRIMARY KEY (store_key);

ALTER TABLE sakila_dwh.dim_staff
  ADD CONSTRAINT PK_dim_staff PRIMARY KEY (staff_key);

ALTER TABLE sakila_dwh.dim_date
  ADD CONSTRAINT PK_dim_date PRIMARY KEY (date_key);

ALTER TABLE sakila_dwh.dim_time
  ADD CONSTRAINT PK_dim_time PRIMARY KEY (time_key);

ALTER TABLE sakila_dwh.fact_rental
  ADD CONSTRAINT PK_fact_rental PRIMARY KEY (rental_id);
GO


-- /* -----------------------------------------------------------
--    5) Foreign keys (per ERD)
--    ----------------------------------------------------------- */

-- -- Bridge FKs
ALTER TABLE sakila_dwh.dim_film_actor_bridge
  ADD CONSTRAINT FK_fab_film  FOREIGN KEY (film_key)  REFERENCES sakila_dwh.dim_film(film_key),
      CONSTRAINT FK_fab_actor FOREIGN KEY (actor_key) REFERENCES sakila_dwh.dim_actor(actor_key);

-- Fact table FKs
ALTER TABLE sakila_dwh.fact_rental
  ADD CONSTRAINT FK_fact_customer   FOREIGN KEY (customer_key)     REFERENCES sakila_dwh.dim_customer(customer_key),
      CONSTRAINT FK_fact_staff      FOREIGN KEY (staff_key)        REFERENCES sakila_dwh.dim_staff(staff_key),
      CONSTRAINT FK_fact_film       FOREIGN KEY (film_key)         REFERENCES sakila_dwh.dim_film(film_key),
      CONSTRAINT FK_fact_store      FOREIGN KEY (store_key)        REFERENCES sakila_dwh.dim_store(store_key),
      CONSTRAINT FK_fact_rentaldate FOREIGN KEY (rental_date_key)  REFERENCES sakila_dwh.dim_date(date_key),
      CONSTRAINT FK_fact_returndate FOREIGN KEY (return_date_key)  REFERENCES sakila_dwh.dim_date(date_key),
      CONSTRAINT FK_fact_rentaltime FOREIGN KEY (rental_time_key)  REFERENCES sakila_dwh.dim_time(time_key);
GO

/* -----------------------------------------------------------
   Done.
   ----------------------------------------------------------- */
PRINT 'Copy & constraint creation complete.';
