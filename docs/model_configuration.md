# 模型配置：DeepSeek / Gemini

## 1. 在代码中选择实际调用的提供商

编辑项目中的 `buddy/config.py`：

```python
MODEL_PROVIDER = "deepseek"  # 只允许 "deepseek" 或 "gemini"
DEEPSEEK_MODEL = "deepseek-flash"
GEMINI_MODEL = "gemini-3.5-flash-lite"
```

默认使用 DeepSeek。切回 Gemini 只需把第一行改为 `MODEL_PROVIDER = "gemini"`。提供商选择只读取此代码配置；不会因为另一家密钥存在或当前服务失败而自动切换。

修改后重启 `streamlit run app.py` 或重新启动命令行脚本，确保模块加载了新配置。界面侧栏和 CLI 启动信息会显示实际选择，回放则显示原始运行的提供商与模型。

## 2. 在本机填写密钥

如果没有 `.streamlit/secrets.toml`，从 `.streamlit/secrets.toml.example` 复制。若已经存在，则保留原内容，仅增加或修改相应字段：

```toml
DEEPSEEK_API_KEY = "在本机填入获授权的 DeepSeek key"
GEMINI_API_KEY = "在本机填入 Gemini key；不用时可留空"
```

密钥不放在 Python 代码或 Git 中；真实 Secrets 被 `.gitignore` 忽略，打包脚本也排除该文件。不要把密钥发送到聊天里。部署时使用平台 Secrets，教师无需输入密钥。

## 3. 模型与密钥的读取顺序

| 项目 | 顺序 |
|---|---|
| 提供商 | 仅 `buddy/config.py` 的 `MODEL_PROVIDER` |
| DeepSeek key | `DEEPSEEK_API_KEY` 环境变量 > Secrets 同名项 |
| Gemini key | 先查 `GEMINI_API_KEY` 环境变量/Secrets，再查原有 `GOOGLE_API_KEY` 别名 |
| DeepSeek 模型 | `DEEPSEEK_MODEL` 环境变量 > Secrets 同名项 > `config.DEEPSEEK_MODEL` |
| Gemini 模型 | `GEMINI_MODEL` 环境变量 > Secrets 同名项 > `config.GEMINI_MODEL` |

示例 Secrets 中模型覆盖项默认注释，便于直接在代码中改默认模型。如果代码中的模型修改没有生效，检查是否还有环境变量或 Secrets 覆盖值。

## 4. 启动与记录真实运行

```sh
cd /Users/xiaowei/code/python/625_developer_buddy
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

或直接记录当前提供商的完整运行：

```sh
.venv/bin/python scripts/run_live.py calculator
.venv/bin/python scripts/run_live.py task_counter
```

点击 Run 或执行上述 CLI 会请求当前模型；若使用付费账户，会消耗关联账户的余额。回放和命中应用缓存不会重新请求模型。配置错误不自动回退，避免误用其他账户。

## 5. DeepSeek 实现说明

使用官方 OpenAI 兼容端点 `https://api.deepseek.com`，通过 OpenAI Python SDK 调用 Chat Completions。按 [DeepSeek JSON 输出指南](https://api-docs.deepseek.com/guides/json_mode/)启用 `json_object` 并提供动作 schema，由原有控制器严格验证动作和报告。当前默认模型 `deepseek-flash` 来自[官方模型文档](https://api-docs.deepseek.com/quick_start/pricing/)。

显式关闭 thinking，限制输出 4096 token，SDK 自动重试为 0，单次请求超时为 30 秒。一次调查仍最多 4 次工具执行和 5 次模型调用。认证失败、余额不足（402）、限流、服务故障、超时、空内容及截断结果会显示对应提示。原始课堂工具、示例与测试未修改。

2026-12-06 已使用真实 DeepSeek key 完成必选案例和五个本地应用场景。离线检查仍使用测试替身；真实证据单独保存在 evidence/live_evaluation.json 和 saved_runs/。公网部署和当前 Gemini 账户访问尚未验证。
