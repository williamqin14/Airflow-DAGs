CREATE TABLE [sakila_dwh].[dim_time]
(
    time_key INT NOT NULL PRIMARY KEY,
    time_value TIME(0) NOT NULL,
    hours24 TINYINT NOT NULL,
    hours12 TINYINT NOT NULL,
    minutes TINYINT NOT NULL,
    seconds TINYINT NOT NULL,
    am_pm CHAR(2) NOT NULL
);