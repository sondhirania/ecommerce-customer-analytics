# setup_mysql.sh
# One-time setup: creates the project's MySQL user (password from .env)
# and the olist database. Asks for your MySQL root password.
# Run from the project folder: zsh scripts/setup_mysql.sh

export PATH="/usr/local/mysql/bin:$PATH"   # where the Mac installer puts mysql
source .env

{
  echo "CREATE USER IF NOT EXISTS '$DB_USER'@'localhost' IDENTIFIED BY '$DB_PASSWORD';"
  cat sql/00_create_database.sql
} | mysql -u root -p
