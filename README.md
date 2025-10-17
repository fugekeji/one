# cto.new integration sample

本仓库提供了一个面向 Python 的示例，展示如何与 [cto.new](https://cto.new/) 的 HTTP API 对接：

- `cto_new/client.py` 提供一个轻量级的 `CTOClient`，
- `examples/run_code_sample.py` 演示如何提交代码片段并轮询执行结果，
- `requirements.txt` 列出了运行示例所需的第三方依赖。

> **注意**：示例中的接口路径基于当前公开信息，实际使用时如遇改动，请以官方文档为准并相应调整。

## 快速开始

1. 创建并激活虚拟环境（可选）：

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```

2. 安装依赖：

   ```bash
   pip install -r requirements.txt
   ```

3. 配置环境变量：

   ```bash
   export CTO_NEW_API_KEY="你的 API Key"
   # 可选：
   # export CTO_NEW_API_URL="https://api.cto.new/v1"
   # export CTO_NEW_TIMEOUT="30"
   # export CTO_NEW_SAMPLE_CODE="print('Hello from cto.new!')"
   ```

4. 运行示例脚本：

   ```bash
   python examples/run_code_sample.py
   ```

脚本会提交一个简单的 Python 代码片段，并最多轮询 5 次等待执行结果。可通过 `CTO_NEW_SAMPLE_CODE` 环境变量替换要执行的代码。

## 目录结构

```text
├── README.md
├── requirements.txt
├── cto_new
│   ├── __init__.py
│   └── client.py
└── examples
    └── run_code_sample.py
```

欢迎根据自身需求扩展 `CTOClient`，例如增加 webhook 支持、分页查询或错误日志记录等能力。
