# Clue — Developer Buddy

面向 Python 初学者的 Bug Detective。界面使用英文，便于教师直接演示；开发说明使用中文。

源码仓库：[https://github.com/Wei-Xiao-git/developer-buddy](https://github.com/Wei-Xiao-git/developer-buddy)。Streamlit 部署入口：`app.py`，建议 Python 3.14；公开应用地址待部署后补充。

**当前状态：DeepSeek 真实调用与五个本地场景已验证，Gemini 接入保留。** 真实历史轨迹和三页报告草稿已生成；备份视频由小组后续商讨并自行录制。64 项离线检查通过；公开部署、无痕公网验收、同学反馈和署名贡献仍待完成。

## 目录分类

```text
app.py                      Streamlit 入口及界面
buddy/
  config.py                 在代码中选择提供商与默认模型（不存密钥）
  controller.py             有界动作循环、工具分发、报告和回放验证
  provider.py               DeepSeek 和 Gemini 接入、超时与服务错误处理
  schema.py                 严格 JSON 动作与报告结构
  settings.py               读取服务器配置
system_prompt.txt           人格、工具、证据规则与输出格式
tools.py                    starter 原始工具（未修改）
case_requirements.json      starter 原始需求（未修改）
sample_code/                starter 原始示例（未修改）
tests/                      starter 原始测试（部分应失败，未修改）
evaluation_tests/           新增控制器、SDK、Streamlit UI 检查
scripts/                    验证、录制真实运行、打包脚本
evidence/                   真实工具输出、哈希核对、应用测试结果
saved_runs/                 部署时可访问的真实模型历史运行
docs/                       设计、评估、报告草稿、部署和视频步骤
.streamlit/                 页面主题和无密钥的配置示例
requirements.txt            已实际测试的直接依赖
requirements-lock.txt       本机完整依赖快照
```

## 第 1 步：环境和原始工具

本地验证环境为 Python 3.14.0。已有 `.venv` 可直接使用；换电脑时重新创建：

```sh
cd /Users/xiaowei/code/python/625_developer_buddy
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q tests/test_calculator.py
```

最后一条命令预期退出码为 1：calculator 的小数除法失败是需要调查的课堂案例，不应修改它来让测试变绿。

```sh
python -c 'from tools import inspect_case, run_checks; print(inspect_case("calculator")); print(run_checks("calculator"))'
```

实际基线：calculator 为 1 failed / 6 passed；task_counter 为 3 passed；可选 average 为 1 failed / 2 passed。完整证据见 `evidence/baseline_tools.json`。

## 第 2 步：阅读设计

阅读 `docs/design_note.md` 与 `system_prompt.txt`。Clue 使用单 agent，读取原始需求和测试后解释观察到的行为，不自动修改代码。

## 第 3 步：运行界面

```sh
.venv/bin/python -m streamlit run app.py
```

打开终端显示的本地地址，选择案例、编辑请求并点击 **Run my buddy**。**Reset** 清除当前结果，恢复默认请求和案例，并清除请求缓存；历史运行仅在明确点击 **Replay a saved run** 时展示。切换案例或编辑请求立即隐藏旧报告。

未配置密钥时显示诚实的服务提示，不会执行伪模型来冒充现场演示。

## 第 4 步：复现本地检查

```sh
.venv/bin/python scripts/verify_local.py
.venv/bin/python -m pip check
```

验证脚本分别核对 9 个 starter 文件哈希、运行三个原始案例，并执行新增应用检查。**应用检查通过不意味着课堂示例全部正确，也不代表真实模型已验证。** `evidence/controller_test_double_trace.json` 明确标注使用测试替身和真实工具，不能作为作业要求的真实模型轨迹提交。

```sh
.venv/bin/python -m pytest -q evaluation_tests
```

直接运行 `python -m pytest` 默认执行 starter 课堂测试，会出现两个预期失败。不要将这与应用测试失败混淆。

## 第 5 步：选择提供商并配置 API key

在 `buddy/config.py` 修改实际使用的提供商和默认模型：

```python
MODEL_PROVIDER = "deepseek"  # 改成 "gemini" 即切回 Gemini
DEEPSEEK_MODEL = "deepseek-flash"
GEMINI_MODEL = "gemini-3.5-flash-lite"
```

提供商只由这个代码配置决定，不会因某套 key 缺失而自动切换。改配置后重启 Streamlit 或 CLI。完整说明见 `docs/model_configuration.md`。不要把 API key 发在聊天或提交材料中。

```sh
# 仅首次创建；如果已有 secrets.toml，请编辑它，不要覆盖现有配置。
cp -n .streamlit/secrets.toml.example .streamlit/secrets.toml
```

在本机编辑 `.streamlit/secrets.toml`，使用 DeepSeek 时填 `DEEPSEEK_API_KEY`，使用 Gemini 时填 `GEMINI_API_KEY`（原有 `GOOGLE_API_KEY` 别名仍支持）。两套 key 可以同时存在，未选中的提供商不会被调用。

密钥支持环境变量或 Streamlit Secrets。模型名称的优先级是对应环境变量 > Secrets 同名项 > `buddy/config.py` 默认值；希望只在代码中改模型时，不设置额外的 `DEEPSEEK_MODEL` / `GEMINI_MODEL` 覆盖项。

应用不会要求教师输入 key。只输入非保密课堂文本；任务、代码和工具结果会发往当前选中的提供商。DeepSeek API 是按量计费服务，本项目不包含免费额度承诺或全站费用封顶；仅约束每次调查最多 5 次模型调用、每次最多 4096 输出 token。请使用本人或已获明确授权的密钥。课程费用条款原文保留在 `docs/assignment_requirements.md`，改适配器不代表教师已批准某种计费方案。

```sh
.venv/bin/python scripts/run_live.py calculator
.venv/bin/python scripts/run_live.py task_counter
.venv/bin/python scripts/run_live.py task_counter --task 'Suggest one next test within the written contract.'
```

成功运行保存至 `saved_runs/`，界面自动读取。失败仅将不完整证据保存至 `evidence/`，不会成为成功回放。页面也可下载完成运行，请人工检查后将 JSON 放入 `saved_runs/` 并随仓库发布。

## 第 6 步：评估与提交

按 `docs/evaluation.md` 补做真实模型的五个场景，完成 `docs/deployment.md`，填写 `docs/report_draft.md` 中 PENDING 的真实信息，再按 `docs/video_script.md` 录制两分钟完整运行。提交清单在 `docs/submission_checklist.md`。

公共访问、同学反馈和真实模型输出不会因本地检查通过而自动完成。

## 官方参考

- [Gemini 模型与当前可用性](https://aistudio.google.com/docs/models)
- [Gemini 免费层与定价](https://aistudio.google.com/docs/pricing#gemini-3.5-flash-lite)
- [Google Gen AI Python SDK](https://googleapis.github.io/python-genai/)
- [DeepSeek JSON 输出](https://api-docs.deepseek.com/guides/json_mode/)
- [DeepSeek 模型与计费](https://api-docs.deepseek.com/quick_start/pricing/)
- [Streamlit Community Cloud 部署](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)

已测试直接依赖：Streamlit 1.68.0、google-genai 3.7.0、openai 3.65.0（用于 DeepSeek 兼容 API）、pytest 9.2.0。DeepSeek 实际调用返回的模型标识为 deepseek-flash；Gemini 未进行当前账户的真实调用验证。

## 真实运行与备份材料（2026-12-06）

`evidence/live_evaluation.json` 记录了五个真实本地应用场景；`saved_runs/` 保存真实 DeepSeek 轨迹，可直接在应用中回放。`scripts/evaluate_live.py --run-live` 会进行三次实际模型调查并消耗余额，请只在需要重新评估时执行。

`scripts/build_report.py` 从真实记录制作三页 PDF 草稿，需要 reportlab，属于可选作者工具。备份视频由小组自行录制，本项目不再生成或附带字幕视频。
