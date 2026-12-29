# 音乐小程序

一个用于学习和个人开发的音乐小程序项目，包含微信小程序前端和 Django REST API 后端。

## 项目结构

- `words_front/`：微信小程序前端，请使用微信开发者工具导入此目录。
- `words_api/`：Django 后端 API。
- `services/unm-shim/`：后端使用的 Node.js 音频匹配适配服务。
- `架构设计/`、`项目分析书/`：项目设计文档。

## 本地运行

### 后端

需要 Python 3.10 或更新版本，以及 MySQL。Redis 是可选项；当前 Django 缓存使用进程内缓存。

```powershell
cd words_api
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

编辑 `.env`，填写本地 MySQL 连接信息和随机生成的 `SECRET_KEY`，然后执行：

```powershell
python manage.py migrate
python manage.py runserver
```

API 默认在 `http://127.0.0.1:8000/` 提供服务。首次启动时需要按需创建管理员和导入自己的音乐数据；仓库不附带数据库或受版权保护的音频。

### 微信小程序

在微信开发者工具中导入 `words_front/`，并在本地开发环境配置自己的 AppID。前端 API 地址目前在 `utils/request.js` 中设置为 `http://localhost:8000/api/v1`；真机调试或部署时请改成已备案且启用 HTTPS 的服务地址，并在微信公众平台配置合法域名。

## 环境变量

后端从 `words_api/.env` 读取配置，模板见 `words_api/.env.example`。不要把包含真实密码、密钥或服务地址的 `.env` 文件提交到 Git。

## 内容与许可

本仓库中的原创源代码按 MIT License 发布，见 [LICENSE](LICENSE)。依赖项目保留各自的许可证和版权声明。

音乐录音、歌词、封面、商标及其他第三方素材不属于本项目代码的 MIT 授权范围。仓库忽略本地音频目录；运行项目时只应使用你有权使用和分发的内容。项目中涉及的第三方音乐服务也受其各自条款约束。

## 贡献

欢迎提交 Issue 和 Pull Request。请不要在提交中加入密钥、个人数据、数据库导出、构建产物或未经授权的媒体文件。
