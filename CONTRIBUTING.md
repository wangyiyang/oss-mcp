# Contributing to OSS-MCP

感谢你对 OSS-MCP 的贡献兴趣！

## 开发环境

```bash
# 克隆仓库
git clone https://github.com/your-username/oss-mcp.git
cd oss-mcp

# 安装依赖（包括开发依赖）
uv sync --all-extras

# 生成 JWT 密钥
python scripts/generate_keys.py

# 启动 MinIO
docker run -d -p 9000:9000 -p 9001:9001 \
  -e MINIO_ROOT_USER=minioadmin \
  -e MINIO_ROOT_PASSWORD=minioadmin \
  minio/minio server /data --console-address ":9001"
```

## 代码规范

项目使用 [Ruff](https://github.com/astral-sh/ruff) 进行代码检查和格式化：

```bash
# 检查代码
uv run ruff check .

# 自动修复
uv run ruff check --fix .

# 格式化
uv run ruff format .
```

## 测试

```bash
uv run pytest
```

## 提交 PR

1. Fork 本仓库
2. 创建功能分支：`git checkout -b feature/your-feature`
3. 提交更改：`git commit -m "Add your feature"`
4. 推送分支：`git push origin feature/your-feature`
5. 创建 Pull Request

## 提交规范

使用语义化提交信息：

- `feat:` 新功能
- `fix:` Bug 修复
- `docs:` 文档更新
- `refactor:` 代码重构
- `test:` 测试相关
- `chore:` 构建/工具相关

## 问题反馈

如有问题或建议，请创建 [Issue](https://github.com/your-username/oss-mcp/issues)。
