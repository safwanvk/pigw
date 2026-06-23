#!/bin/sh
set -e

ROLE=${ROLE:-web}

echo "📡 Waiting for database ($DB_HOST:$DB_PORT)..."
until nc -z "$DB_HOST" "$DB_PORT"; do
  echo "   Database not ready yet..."
  sleep 3
done
echo "✅ Database is reachable!"

if [ "$ROLE" = "web" ]; then
  echo "🚀 Running Django setup tasks (migrations + collectstatic)..."

  # yes y | python manage.py makemigrations --merge || {
  #   echo "❌ makemigrations failed!"
  #   exit 1
  # }

  # Run migrations safely
  python manage.py migrate --noinput || {
    echo "⚠️ Migrations failed — trying fake initial..."
    python manage.py migrate --fake-initial || {
      echo "❌ Migration failed completely!"
      exit 1
    }
  }

  # Collect static files
  echo "🧺 Collecting static files..."
  python manage.py collectstatic --noinput || {
    echo "❌ collectstatic failed!"
    exit 1
  }

  echo "✅ Starting Uvicorn server..."
  exec uvicorn pigw.asgi:application --host 0.0.0.0 --port 8000 --reload

elif [ "$ROLE" = "celery" ]; then
  echo "🐝 Waiting for migrations to complete before starting Celery worker..."
  until python manage.py showmigrations --plan | grep '\[X\]' > /dev/null 2>&1; do
    echo "   Migrations not complete yet..."
    sleep 5
  done
  echo "✅ Migrations complete, starting Celery worker..."
  exec celery -A pigw worker --loglevel=info -Q high,default

elif [ "$ROLE" = "celery-beat" ]; then
  echo "⏰ Waiting for migrations to complete before starting Celery Beat..."
  until python manage.py showmigrations --plan | grep '\[X\]' > /dev/null 2>&1; do
    echo "   Migrations not complete yet..."
    sleep 5
  done
  echo "✅ Migrations complete, starting Celery Beat..."
  # exec celery -A pigw beat --scheduler django_celery_beat.schedulers:DatabaseScheduler --loglevel=info
  exec celery -A pigw beat --loglevel=info

else
  echo "❌ Unknown ROLE: $ROLE"
  exit 1
fi