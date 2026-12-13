# MiniPi 学习交接

## M1 · 第一次模型请求（urllib 已验证，SDK 对照待做）

**下一步**　把聊天中的 SDK 草稿改成与当前 `urllib` 请求相同的消息和参数，并显式设 `timeout=10`、`max_retries=0`。先做代码对照，不执行 SDK 请求，除非 Luke 明确选择再发一次真实请求。提交前删除 `main.py` 中旧响应注释，并只留下脱敏记录。确认旧 API key 已撤销并轮换。

**已核实**　独立仓库已建立，学习路线和架构图在 [README](README.md)。Luke 确认受限的原始 HTTP 请求已经验证通过，并能定位 `choices[0].message` 中 assistant 的 `content`、顶层 completion `id`、`usage` 和 `system_fingerprint`。当前 `main.py` 使用 `urllib`，消息为「请只回复 MiniPi」，`max_tokens` 为 100，`urlopen` timeout 为 10 秒。Luke 写出一份 OpenAI 兼容 SDK 草稿，已加入 `.env` 加载、`max_tokens=100` 和 timeout 参数，尚未运行；仍需对齐 `reasoning_effort` 与消息内容，并显式将 `max_retries` 设为 0。旧响应注释仍需删除，不应提交原始输出。已创建被 `.gitignore` 排除的本地 `.env` 文件；排查时工具输出意外显示其中密钥，已告知用户立即撤销并轮换，进度文件不含密钥。已创建本机 Conda 环境 `minipi`（Python 3.12.16，含 `python-dotenv`）。

**待解决**　SDK 对照尚未执行；无脱敏响应记录。确认旧 API key 已撤销并轮换。下次关注 SDK 如何编码 JSON、添加认证头、发送 HTTP 请求、处理错误和解析响应对象。

## 已达成的决定

- 2026-12-12　旧项目的框架让核心行为难以看清。新 MiniPi 从单文件开始，第一次只做请求，再把模型接口和只读工具接成 M4 循环。等遇到具体问题再拆模块。
- 2026-12-12　学习目标是离开现成项目也能重写核心循环。Luke 负责行为与关键测试预期，模型可准备类型和辅助设施。优先提示，让 Luke 保留独立推理的机会。
- 2026-12-12　为方便跨模型学习，持续维护本页。保留决策理由、证据与下一步，原始聊天和私密数据留在仓库外。

## 如何续写

顶部只保留当前阶段，标题沿用“## M编号 · 目标（状态）”。更新下一步、已核实和待解决，重要决定在下面按日期追加。阶段变更需有验收证据，同时校准 README 和图中的位置。

[自动提交快照](docs/commits.md) 列出本次提交的文件及此前十次提交。用 git log -1 核对最新标题和哈希，用 git log -p -- PROGRESS.md 回看讨论结论的变化。
