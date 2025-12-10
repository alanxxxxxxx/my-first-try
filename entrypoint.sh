#!/bin/bash

# 等待数据库服务可用
if [ "$DB_HOST" != "localhost" ] && [ "$DB_HOST" != "127.0.0.1" ]; then
    echo "Waiting for database to be ready..."
    while ! nc -z $DB_HOST $DB_PORT; do
        sleep 1
    done
    echo "Database is ready!"
fi

# 执行数据库迁移
echo "Running database migrations..."
python manage.py migrate

# 收集静态文件（如果还没有收集）
echo "Collecting static files..."
python manage.py collectstatic --noinput

# 启动应用服务器
echo "Starting application server..."
gunicorn --bind 0.0.0.0:8000 myblog.wsgi:application