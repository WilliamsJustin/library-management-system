# 阿里云 ECS 部署手册（Docker 四容器）

> 本手册按「本地配置 → 本地打包 → 上传 → Docker 部署 MySQL → Docker 部署后端 → Docker 部署前端」的经典框架编写，
> 但**所有步骤都针对本项目实际形态做了修正**——项目自带多阶段 Dockerfile 与 docker-compose.yml，
> 因此教程中的若干步骤被替换或省略，修正点在每节末尾用「📌 修正」标出。
>
> 实测环境：阿里云 ECS · CentOS 7 · 2 核 1.7G 内存 · 40G 盘 · Docker 26.1.4 + Compose v2.27.1

## 0. 部署前必读：三条与环境相关的硬约束

1. **服务器内存只有 1.7G**（部署时已补 2G swap，见附加步骤 B；swap 只是缓冲，不能当内存用）→ 不要在服务器上跑 Maven/npm 构建（内存余量很小，很可能 OOM——这一点没有实测）。本项目采用「**本地构建产物 → 镜像打包上传 → 服务器只 load+run**」的路线，教程的"阶段二 本地打包"因此是**必选项**而非可选。
2. **直连 Docker Hub 探测无响应**（`curl https://registry-1.docker.io/v2/` 无输出）。稳妥起见，所有镜像（含 mysql/redis）都在本地 `docker save` 打包后上传，服务器 `docker load`。事后 compose 又自行拉取了一次 mysql/redis 并且成功——原因是服务器的 `/etc/docker/daemon.json` 里配置了 9 个镜像加速器（`registry-mirrors`，2026-12-06 实测确认生效；其中 7 个是第三方公共代理）。加速器可能失效或停止同步，不要依赖；经代理拉取的这两个镜像，摘要已与官方核对一致。
3. **CentOS 7 的 glibc 是 2.17** → 宿主机 Node.js 最高只能装 **16.x**（Node 18+ 官方二进制要求 glibc 2.28）。NVM 装好后用 `nvm install 16`。

## 阶段一：本地修改项目配置

本项目配置无需改动代码文件，全部通过环境变量覆盖（见 [docs/development.md](development.md) §5）：

1. 准备服务器 `.env`（compose 自动读取）：
   ```
   DB_PASSWORD=<强密码>          # MySQL root 密码，同时注入后端数据源
   ```
   敏感项 `JWT_SECRET` 已废弃（认证为 Spring Session），**不要**再配置。
2. 确认 `docker-compose.yml` 中 `APP_SEED_ENABLED=true`（演示/答辩带种子账号；真实数据上线改 false）。
3. 决策记录：**MySQL/Redis 用容器**（compose 自带 healthcheck），不在宿主机安装——宿主机再装一套是冗余且会抢 3306/6379 端口。「开机自启」的等效实现：
   ```bash
   systemctl enable docker          # Docker 服务开机自启（ECS 通常已默认）
   ```
   compose 中 app / frontend / redis 带有 `restart: unless-stopped`，**但 mysql 没有配**——服务器重启后 mysql 不会自动启动，app 会因依赖不健康而启动失败。建议给 mysql 服务补上 `restart: unless-stopped` 后执行一次 `docker compose up -d`。

## 阶段二：本地项目打包

📌 修正：教程假设"服务器上构建镜像"，本项目服务器内存不足 + 直连 Docker Hub 探测无响应，改为**本地构建镜像**。

### 2.1 后端（Maven 打包 jar）

```bash
cd backend && mvn -B -DskipTests package
# 产物：backend/target/library-0.1.0-SNAPSHOT.jar（约 70MB）
```

### 2.2 前端（Vite 打包 dist）

```bash
cd frontend && npm run build
# 产物：frontend/dist/
```

### 2.3 组装运行时镜像（运行时 Dockerfile，只 COPY 产物）

> 项目自带的 Dockerfile 是多阶段构建（构建阶段在容器内跑 mvn/npm），适合构建资源充足的环境；
> 内存受限服务器改用下面的"运行时 Dockerfile"承载本地产物。

`build/app/Dockerfile`：
```dockerfile
FROM eclipse-temurin:17-jre
WORKDIR /app
COPY app.jar app.jar
EXPOSE 8080
ENTRYPOINT ["java", "-jar", "/app/app.jar"]
```

`build/frontend/Dockerfile`：
```dockerfile
FROM nginx:1.27-alpine
COPY dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
```

构建并打包四镜像（mysql/redis 直接用官方镜像一并 save，规避服务器拉取问题）：
```bash
docker build -t school-library-app:prod      build/app
docker build -t school-library-frontend:prod build/frontend
docker save school-library-app:prod school-library-frontend:prod \
            mysql:8.0.36 redis:7-alpine | gzip > images.tar.gz
# 实测约 368MB
```

## 阶段三：文件上传至云服务器

```bash
ssh root@<公网IP> "mkdir -p /opt/school-library"
scp images.tar.gz docker-compose.yml .env root@<公网IP>:/opt/school-library/
```

📌 修正：上传的是**镜像包 + compose + .env**，不需要上传源码（构建已在本地完成）。

## 阶段四：Docker 部署 MySQL 容器

📌 修正：无需 `docker pull`（镜像已在 images.tar.gz 内）、无需手写 `docker run`（compose 统一编排）：

```bash
cd /opt/school-library
docker load -i images.tar.gz && rm images.tar.gz
```

`docker-compose.yml` 已定义：`mysql:8.0.36`（healthcheck：mysqladmin ping、utf8mb4、数据卷 mysql_data、自动建库 school_library）。初始化数据库由后端容器首次启动时自动完成（`SPRING_SQL_INIT_MODE=always` 执行 schema.sql + 幂等种子数据），**无需手工导 SQL**。

## 阶段五：Docker 部署 SpringBoot 后端服务

📌 修正：Dockerfile 已在阶段二本地使用，服务器上只需重命名镜像以匹配 compose 的命名规则，再 `--no-build` 启动：

```bash
docker tag school-library-app:prod school-library-app:latest
docker tag school-library-frontend:prod school-library-frontend:latest
docker compose up -d --no-build
```

app 容器依赖 mysql/redis 的 `service_healthy`，会在健康检查通过后自动启动并建表。

## 阶段六：前端容器（Nginx 内置）

📌 修正：**不在宿主机安装 Nginx**。frontend 镜像即 `nginx:1.27-alpine`，已配置 SPA 路由回退 + `/api/` 反向代理到 `app:8080`（见 `frontend/nginx.conf`）。宿主机再装一层 Nginx 属于重复建设；仅当需要「域名 + HTTPS」时才值得在宿主机加一层反代（certbot 证书 + 443 → 80）。

> 端口映射注意：仓库 compose 默认映射 `5173:80`（本地开发习惯），服务器上改为 `80:80` 更利于安全组管理（只放行 80）：
> ```bash
> sed -i 's/5173:80/80:80/' docker-compose.yml && docker compose up -d --no-build
> ```

## 验证（服务器本机）

```bash
docker compose ps                                   # 四容器 Up（mysql/redis 为 healthy）
curl http://127.0.0.1:8080/api/ping                 # 后端探活
curl -s http://127.0.0.1:8080/api/books | head      # 建表+种子数据已就绪
curl -I http://127.0.0.1/                           # 前端静态资源（应 200）
```

浏览器访问 `http://<公网IP>/`，用 admin1 / pass123 登录管理后台。

## 附加步骤 A：安装 NVM 与 Node（本手册保留，注意版本上限）

```bash
git clone https://gitee.com/mirrors/nvm.git ~/.nvm
export NVM_NODEJS_ORG_MIRROR=https://npmmirror.com/mirrors/node
\. ~/.nvm/nvm.sh
nvm install 16          # ⚠️ CentOS 7 glibc 2.17 上限；Node 18+ 会报 GLIBC_2.28 not found
nvm alias default 16 && node -v
```

写入 `~/.bashrc` 的持久化片段见本机 `_deploy/install_nvm.sh`（该目录不入库）。本项目运行**不需要**服务器 Node（前端构建在本地/Docker 内完成），此步仅满足环境管理需求。

## 附加步骤 B：swap（小内存机器强烈建议）

```bash
fallocate -l 2G /swapfile && chmod 600 /swapfile && mkswap /swapfile && swapon /swapfile
echo '/swapfile none swap sw 0 0' >> /etc/fstab
```

## 附加步骤 C：关于「宿主机安装 MySQL/Redis 并开机自启」

容器化方案下这套步骤被如下等效机制取代（本项目已采用）：

| 教程步骤 | 容器化等效 |
|---|---|
| yum/apt 安装 MySQL + `systemctl enable mysqld` | compose 服务 + `systemctl enable docker` + `restart: unless-stopped` |
| 安装 Redis + `systemctl enable redis` | 同上（redis 容器仅存会话，未开持久化——重启丢会话=重新登录） |
| 数据开机自启 | 数据卷 `mysql_data` 持久化 |

> 上表第 1 行要等 mysql 服务补上 `restart: unless-stopped` 才完全成立（见阶段一第 3 条），目前它缺这一项。

如坚持宿主机安装，需同步把 compose 中的 mysql/redis 服务删除、后端数据源指向宿主机内网地址——本项目不采用此路线。

## 安全组与上线检查

- 阿里云控制台安全组**只放行 22（SSH）与 80（HTTP）**。
- **3306 / 6379 / 8080 不对公网暴露，完全依赖安全组。** compose 把这三个端口也映射到了宿主机，`ss -tlnp` 实测显示它们监听在所有网卡上（`*:3306` 等）；服务器的 firewalld 未运行，Redis 没有设密码。2026-12-06 从公网实测：这三个端口连接超时，22 / 80 可连。**不要在安全组放行它们**；更稳妥的做法是线上 compose 里去掉 mysql / redis 的 `ports`（后端按服务名走容器网络访问，用不到宿主机端口），或改绑 `127.0.0.1`——此项尚未实施。
- 上线核对清单见 [DEPLOYMENT_CHECKLIST.md](DEPLOYMENT_CHECKLIST.md)；回滚见 [rollback.md](rollback.md)
- 部署完成后**立即修改 root 密码与 `.env` 中的 DB_PASSWORD**

## 常用运维

```bash
cd /opt/school-library
docker compose ps                      # 状态
docker compose logs -f app             # 后端日志
docker compose restart app             # 重启后端
docker compose down                    # 停止（保留数据）
docker compose down -v                 # 停止并清空数据（慎用）
```
