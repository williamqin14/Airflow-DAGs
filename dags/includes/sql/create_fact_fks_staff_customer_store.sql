--
-- (Re)create the constraints for the Staff, Customer, and Store dimensions.
--
ALTER TABLE [sakila_dwh].[fact_rental] WITH CHECK ADD CONSTRAINT [FK_fact_staff]
FOREIGN KEY([staff_key]) REFERENCES [sakila_dwh].[dim_staff]([staff_key]);
ALTER TABLE [sakila_dwh].[fact_rental] WITH CHECK ADD CONSTRAINT [FK_fact_customer]
FOREIGN KEY([customer_key]) REFERENCES [sakila_dwh].[dim_customer]([customer_key]);
ALTER TABLE [sakila_dwh].[fact_rental] WITH CHECK ADD CONSTRAINT [FK_fact_store]
FOREIGN KEY([store_key]) REFERENCES [sakila_dwh].[dim_store]([store_key]);

--
-- (Re)create the constraints for the Date and Time dimensions.
--
ALTER TABLE [sakila_dwh].[fact_rental] WITH CHECK ADD CONSTRAINT [FK_fact_rentaldate]
FOREIGN KEY([rental_date_key]) REFERENCES [sakila_dwh].[dim_date]([date_key]);
ALTER TABLE [sakila_dwh].[fact_rental] WITH CHECK ADD CONSTRAINT [FK_fact_returndate]
FOREIGN KEY([return_date_key]) REFERENCES [sakila_dwh].[dim_date]([date_key]);
ALTER TABLE [sakila_dwh].[fact_rental] WITH CHECK ADD CONSTRAINT [FK_fact_rentaltime]
FOREIGN KEY([rental_time_key]) REFERENCES [sakila_dwh].[dim_time]([time_key]);
