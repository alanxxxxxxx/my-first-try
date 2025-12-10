# 使用多阶段构建来优化镜像大小
# 第一阶段：构建阶段
FROM ubuntu:jammy

# 设置工作目录
WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    g++ \
    libc-dev \
    default-libmysqlclient-dev \
    && rm -rf /var/lib/apt/lists/*

# 复制并安装Python依赖
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# 第二阶段：运行阶段
FROM ubuntu:jammy

# 设置环境变量
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DJANGO_SETTINGS_MODULE=myblog.settings

# 设置工作目录
WORKDIR /app

# 安装系统依赖（运行时需要）
RUN apt-get update && apt-get install -y --no-install-recommends \
    default-libmysqlclient-dev \
    netcat \
    && rm -rf /var/lib/apt/lists/*

# 从构建阶段复制Python依赖
COPY --from=builder /usr/local/lib/python3.9/site-packages/ /usr/local/lib/python3.9/site-packages/
COPY --from=builder /usr/local/bin/ /usr/local/bin/

# 复制项目文件
COPY . .

# 创建静态文件和媒体文件目录
RUN mkdir -p /app/static /app/media /app/ckeditor_uploads \
    && chmod -R 755 /app/static /app/media /app/ckeditor_uploads

# 收集静态文件
RUN python manage.py collectstatic --noinput

# 暴露端口
EXPOSE 8000

# 创建并配置入口脚本
RUN echo '#!/bin/bash\n\n# 等待数据库服务可用\nif [ "$DB_HOST" != "localhost" ] && [ "$DB_HOST" != "127.0.0.1" ]; then\n    echo "Waiting for database to be ready..."\n    while ! nc -z $DB_HOST $DB_PORT; do\n        sleep 1\n    done\n    echo "Database is ready!"\nfi\n\n# 执行数据库迁移\necho "Running database migrations..."\npython manage.py migrate\n\n# 启动应用服务器\necho "Starting application server..."\ngunicorn --bind 0.0.0.0:8000 myblog.wsgi:application' > entrypoint.sh \
    && chmod +x entrypoint.sh

# 设置启动命令
CMD ["./entrypoint.sh"]