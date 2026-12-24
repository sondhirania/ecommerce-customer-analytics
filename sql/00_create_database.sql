-- =====================================================================
-- 00_create_database.sql
-- Purpose: create an empty database for the project and give a
--          dedicated MySQL user access to it (and only to it).
--
-- How to run (once). Log in as root, from the project folder:
--     mysql -u root -p
-- Then, at the mysql> prompt, FIRST create the user, typing your own
-- password (it is typed here so it never sits in a file in the repo):
--     CREATE USER IF NOT EXISTS 'olist_user'@'localhost' IDENTIFIED BY 'your_password';
-- then run this file:
--     SOURCE sql/00_create_database.sql;
--
-- Why a separate user instead of root?
--   root can do anything to every database on your machine. Our Python
--   code only needs this one database, so we give it a user that can't
--   do more ("least privilege"). Worth saying in an interview.
-- =====================================================================

-- utf8mb4 = full Unicode. Olist has Portuguese text (ã, ç, é) in city
-- names and reviews; with the wrong charset those turn into "?".
CREATE DATABASE IF NOT EXISTS olist
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

-- Every privilege, but only on the olist database (olist.* = every
-- table inside olist). Fails if you skipped the CREATE USER step above.
GRANT ALL PRIVILEGES ON olist.* TO 'olist_user'@'localhost';

-- Sanity check: should print one row, `olist`.
SHOW DATABASES LIKE 'olist';
