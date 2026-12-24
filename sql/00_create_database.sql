-- Creates the project database. Run through scripts/setup_mysql.sh.

-- utf8mb4 so Portuguese letters (ã, ç, é) are stored correctly
CREATE DATABASE IF NOT EXISTS olist CHARACTER SET utf8mb4;

-- The project user can access this database only, not the whole server
GRANT ALL PRIVILEGES ON olist.* TO 'olist_user'@'localhost';
