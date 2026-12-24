#!/bin/zsh
# setup_mysql.sh: one-time MySQL setup for this project.
#
# What it does:
#   1. reads DB_USER and DB_PASSWORD from .env
#   2. logs in to MySQL as root (YOU type the root password when asked)
#   3. creates the project user, then runs sql/00_create_database.sql
#
# Run from the project root:   zsh scripts/setup_mysql.sh
# Safe to run twice: every statement uses IF NOT EXISTS.

set -e                     # stop at the first error
cd "$(dirname "$0")/.."    # go to the project root, wherever we were called from

# Pull the two values out of .env (lines look like KEY=value).
DB_USER=$(grep '^DB_USER=' .env | cut -d= -f2)
DB_PASSWORD=$(grep '^DB_PASSWORD=' .env | cut -d= -f2)

echo "Logging in to MySQL as root. Type your MySQL root password:"
# The CREATE USER line plus the .sql file are fed to mysql on stdin.
# (SOURCE only works when typed at the mysql> prompt, not inside -e.)
{
  echo "CREATE USER IF NOT EXISTS '${DB_USER}'@'localhost' IDENTIFIED BY '${DB_PASSWORD}';"
  echo "ALTER USER '${DB_USER}'@'localhost' IDENTIFIED BY '${DB_PASSWORD}';"
  cat sql/00_create_database.sql
} | /usr/local/mysql/bin/mysql -u root -p

echo "Done. Now run:  .venv/bin/python scripts/check_setup.py"
