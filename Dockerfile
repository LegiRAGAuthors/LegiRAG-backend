# FROM python:3.10.6-slim-bullseye

# WORKDIR /app

# # 安装 MySQL 客户端 
# RUN apt-get update && apt-get install -y default-mysql-client && rm -rf /var/lib/apt/lists/*

# # 复制 requirements.txt 并安装依赖
# COPY requirements.txt .

# RUN pip install --no-cache-dir -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# # 复制项目代码
# COPY . .

# # 启动 FastAPI
# CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

# FROM python:3.10.6-slim-bullseye

# WORKDIR /app

# # 安装依赖，注意这里用 libsqlite3-dev 会自动装新 sqlite3
# RUN apt-get update && apt-get install -y \
#     libsqlite3-dev \
#     default-mysql-client \
#     curl \
#     gcc \
#     build-essential \
#     && apt-get clean \
#     && rm -rf /var/lib/apt/lists/*

# COPY requirements.txt .
# RUN pip install --no-cache-dir -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# COPY . .

# CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]


FROM python:3.10.6-slim-bullseye

WORKDIR /app

# 安装依赖（添加了下载新版SQLite的步骤）
RUN apt-get update && apt-get install -y \
    default-mysql-client \
    wget \
    build-essential \
    && wget https://www.sqlite.org/2023/sqlite-autoconf-3420000.tar.gz \
    && tar -xzf sqlite-autoconf-3420000.tar.gz \
    && cd sqlite-autoconf-3420000 \
    && ./configure \
    && make \
    && make install \
    && cd .. \
    && rm -rf sqlite-autoconf-3420000* \
    && apt-get remove -y wget build-essential \
    && apt-get autoremove -y \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# 确保使用新版SQLite
ENV LD_LIBRARY_PATH="/usr/local/lib"

COPY requirements.txt .
RUN  pip install --no-cache-dir -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 验证SQLite版本
RUN python -c "import sqlite3; print(f'SQLite版本: {sqlite3.sqlite_version}'); assert tuple(map(int, sqlite3.sqlite_version.split('.'))) >= (3,35,0), 'SQLite版本过低'"

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]



# FROM python:3.10.6-slim-bullseye

# WORKDIR /app

# RUN apt-get update && apt-get install -y \
#     default-mysql-client \
#     wget \
#     build-essential \
#     && wget https://www.sqlite.org/2023/sqlite-autoconf-3420000.tar.gz \
#     && tar -xzf sqlite-autoconf-3420000.tar.gz \
#     && cd sqlite-autoconf-3420000 \
#     && ./configure \
#     && make \
#     && make install \
#     && cd .. \
#     && rm -rf sqlite-autoconf-3420000* \
#     && apt-get remove -y wget build-essential \
#     && apt-get autoremove -y \
#     && apt-get clean \
#     && rm -rf /var/lib/apt/lists/*

# # 强制使用新版本 SQLite 动态链接库
# ENV LD_LIBRARY_PATH="/usr/local/lib"
# ENV LD_PRELOAD="/usr/local/lib/libsqlite3.so"

# COPY requirements.txt .
# RUN pip install --no-cache-dir -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# # 验证 SQLite 是否为新版本
# RUN python -c "import sqlite3; print(f'SQLite版本: {sqlite3.sqlite_version}'); assert tuple(map(int, sqlite3.sqlite_version.split('.'))) >= (3,35,0), 'SQLite版本过低'"

# COPY . .

# CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
