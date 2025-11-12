ALTER TABLE [sakila_dwh].[fact_rental] DROP CONSTRAINT [FK_fact_staff];
ALTER TABLE [sakila_dwh].[fact_rental] DROP CONSTRAINT [FK_fact_customer];
ALTER TABLE [sakila_dwh].[fact_rental] DROP CONSTRAINT [FK_fact_store];
ALTER TABLE [sakila_dwh].[fact_rental] DROP CONSTRAINT [FK_fact_rentaldate];
ALTER TABLE [sakila_dwh].[fact_rental] DROP CONSTRAINT [FK_fact_returndate];
ALTER TABLE [sakila_dwh].[fact_rental] DROP CONSTRAINT [FK_fact_rentaltime];