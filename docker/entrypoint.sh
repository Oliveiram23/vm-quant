#!/bin/bash
set -e

# Wait for database to be ready
echo "Waiting for database..."
while ! nc -z db 5432; do
  sleep 1
done
echo "Database is ready!"

# Run migrations (if using Alembic)
# alembic upgrade head

# Execute the main command
exec "$@"