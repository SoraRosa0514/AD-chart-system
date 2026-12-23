# 老年痴呆量表输入系统（AD-chart-system）

软件工程课程项目。医务人员 / 患者及家属录入老年痴呆相关量表，系统完成保存、查询、统计（一期不做诊断分析）。

## 技术栈（已锁定版本）

| 层 | 选型 | 版本 |
|---|---|---|
| 前端 | HTML + CSS + 少量 JavaScript，Jinja2 模板渲染 | Jinja2 3.1.6 |
| 后端 | Python + Flask（单进程 Web 服务） | Flask 3.1.3 |
| 数据库 | SQLite，使用 Python 自带的 `sqlite3` | 实测 SQLite 3.42.0（内置 sqlite3 3.42.0） |
| Python | 3.12.x | 实测并锁定 **3.12.0** |
| 测试 | pytest | 9.2.0 |

> SQLite 无需单独安装，随 Python 自带；要求 ≥ 3.37 以支持统一结果库的 STRICT 表和 JSON 函数。

## 环境复现（每个人 / 每台机器执行一次）

环境由以下文件锁定，**随仓库提交**：

- `.python-version`：Python 3.12.0
- `pyproject.toml`：`requires-python = ">=3.12,<3.13"`
- `requirements.txt`：运行依赖精确版本（Flask 及传递依赖）
- `requirements-dev.txt`：开发/测试依赖（含运行依赖）
- `.gitignore`：不提交 `.venv/`、`__pycache__/`、本地数据库 `data/`、`*.db`

### Windows（PowerShell，推荐）

```powershell
# 首次：用 Python 3.12 建虚拟环境并装依赖
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt

# 或一键脚本（自动找 Python 3.12、建 venv、装依赖、检查环境）
.\scripts\setup.ps1

# 检查环境是否与锁定版本一致
.\.venv\Scripts\python.exe scripts\check_env.py
```

如果本机没有 `py -3.12`，请安装 Python 3.12.x 并勾选 "Add python.exe to PATH"，确保 `py -3.12` 或 `python` 指向 3.12。

### macOS / Linux

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python scripts/check_env.py
```

## 启动与测试

```powershell
# 启动（单进程开发服务，默认 http://127.0.0.1:5000）
.\.venv\Scripts\python.exe run.py
# 或
.\scripts\run.ps1

# 运行测试
.\.venv\Scripts\python.exe -m pytest
```

页面 `/` 显示当前环境版本；`/healthz` 返回同样的 JSON 供检查。

## 依赖管理约定

1. **不要直接 `pip install` 不记录版本**；新增依赖时改 `requirements*.txt` 并写精确 `==版本`，再提交。
2. 提交前运行 `scripts/check_env.py` 与 `pytest`。
3. `.venv/` 不入库；每人用同一套锁定文件在本地重建环境即可得到一致依赖。
4. 升级 Python 或依赖需全组同步：改 `.python-version` / `requirements*.txt` / 本 README 后统一重装。
5. `requirements*.txt` 的注释保持英文 ASCII：Windows 上 Python 3.12 新建 venv 自带的旧版 pip 会按 GBK 读取文件，中文注释会导致解码失败。

## 目录结构

```
AD-chart-system/
├─ run.py                     # 启动入口
├─ app/                       # Flask 应用
│  ├─ __init__.py             # 应用工厂、路由（当前为最小骨架）
│  ├─ db.py                   # sqlite3 连接辅助（PRAGMA foreign_keys=ON）
│  ├─ templates/              # Jinja2 模板（base.html / index.html）
│  └─ static/css/style.css    # 样式
├─ scripts/
│  ├─ setup.ps1               # Windows 一键建环境
│  ├─ run.ps1                 # 启动脚本
│  └─ check_env.py            # 校验 Python / 依赖 / SQLite 特性
├─ tests/test_smoke.py        # 冒烟测试
├─ requirements.txt           # 运行依赖锁定
├─ requirements-dev.txt       # 开发测试依赖锁定
├─ .python-version            # Python 3.12.0
├─ pyproject.toml             # Python 版本约束 + pytest 配置
├─ .gitignore
├─ docs/                      # 草稿文档（按课程要求选用）
├─ 量表/                      # 原始量表 PDF
├─ AD量表统一结果数据库-v1.0.0/  # 跨组统一结果数据库规范（26 表单 / 943 字段）
└─ data/                      # 本地数据（不入库）
```

## 数据规范

量表结果统一写入 `AD量表统一结果数据库-v1.0.0/` 约定的两张表（`scale_response`、`scale_result`），字段以同目录 `fields.csv` 为准；详细规则见该目录 `README.md` 与 [docs/统一结果数据库-v1.0.0_阅读笔记.md](docs/统一结果数据库-v1.0.0_阅读笔记.md)。

> 说明：本机曾用官方 SQLite CLI 3.55.0 跑通该压缩包 `example.sql` 样例（见 `tools/sqlite/`，属于本地工具、不入库）；项目运行期只依赖 Python 自带的 `sqlite3`。
