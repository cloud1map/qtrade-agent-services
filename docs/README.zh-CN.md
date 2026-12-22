# QTrade：给 AI Agent 使用的风险、行情与 DeFi 分析接口

[浏览全部 43 个接口，免费试报价](https://api.qtrade.top/zh/) · [接入指南](https://api.qtrade.top/zh/guide/) · [给 Agent 的索引](https://api.qtrade.top/llms.txt)

[Base USDC 接口](https://api.qtrade.top/base/openapi.json) · [交易冲击请求示例](https://api.qtrade.top/base/perp-impact) · [Base 接入说明](base.md)。仅在用户指定 Base 时选择该网络。不要将 X Layer 的支付签名用于 Base。

[English](../README.md) · [原有 20 项接口与参数](services.md) · [收费和错误处理](integration.md) · [机器可读目录](../catalog.json)

这个项目让开发者和 AI Agent 能找到、理解并调用 QTrade 的线上服务。公开的是接入文档和示例代码，采用 MIT 许可证；后台实现和内部评分规则保持闭源。调用收费服务仍需按次支付。

## 现有 43 个线上接口

[事件概率差](https://agents.qtrade.top/zh/api/gap-reference/)、[双边扣费价差](https://agents.qtrade.top/zh/api/gap-net/) 和 [收款条款核对](https://agents.qtrade.top/zh/api/quote-watch/) 可直接调用。以用户提供的快照计算，免登录查看报价。收款核对只接收公开报价摘要，请勿提交签名。

[新增 18 项的示例与计算结果](additional.md)涵盖合约成本、借贷压力、支付核验、事件规则和组合风险。计算使用调用方提供的快照，支付核验读取公开链上记录。下方三个 Agent 提供 20 项服务。平台审核状态可能变化，在线接口可直接使用。

[OpenAPI 文档](https://api.qtrade.top/openapi.json) · [自动发现目录](https://api.qtrade.top/.well-known/x402) · [Skill 源码](../skills/qtrade-services/SKILL.md)

支持 Streamable HTTP 的 MCP 客户端可连接 `https://api.qtrade.top/mcp`。先调用 `list_services`，再用 `{"id":"perp-carry"}` 调用 `describe_service`。两个工具只读且免费。执行 `python examples/python/client.py perp-carry` 可以查看未签名的报价。

## 三个 Agent 各有什么用

| Agent | 适合的场景 | 接口数量 | 每次参考价格 |
|---|---|---:|---:|
| **QTrade Guard #3884** | 签名前检查交易；核对指定授权；筛查地址、代币合约、对手 Agent 指标及可疑网址 | 6 | $0.01～$0.03 |
| **QTrade Market Pulse #5578** | 研究资金费率、持仓量、多空拥挤、波动、跨交易所价差、趋势和突破质量 | 8 | $0.01～$0.03 |
| **QTrade DeFi Intelligence #5570** | 比较协议健康度、收益池、稳定币锚定、链上动量及协议费用/收入信号 | 6 | $0.01～$0.03 |



[批量成本规划](https://agents.qtrade.top/zh/api/budget-plan/) 和 [机器人消费审计](https://agents.qtrade.top/zh/api/budget-audit/) 已提供 X Layer 与 Base 报价。请使用单个任务和币种的匿名快照，不要上传密钥或签名。Budget Guard #16552 已于 2026-12-22 提交 OKX 审核，上架情况以平台实时状态为准。

## 先免费看看怎么接

安装 Python 3.10+ 或 Node.js 22+ 即可，无需额外安装代码依赖。

```bash
git clone https://github.com/cloud1map/qtrade-agent-services.git
cd qtrade-agent-services

# 列出全部服务
python examples/python/client.py --list

# 免费查看参数说明
python examples/python/client.py defi-protocol-health --docs

# 查询收费要求，看到报价就停止，不会登录钱包、签名或付款
python examples/python/client.py url-drain-risk
node examples/javascript/client.mjs market-funding-stress
```

正常的未付款请求会返回 **HTTP 402**。这表示接口已给出收费要求，不表示超时或故障，也不表示已经付款或已获得分析结果。

## 用自己的参数

例如，把下面内容保存为 `my-request.json`：

```json
{"protocol":"aave"}
```

然后运行：

```bash
python examples/python/client.py defi-protocol-health --input my-request.json
```

接口使用 **POST application/json**，参数直接放在 JSON 顶层。不要套 `jsonrpc`、`method`、`params`，也不要只把网址贴到浏览器当成分析调用。

## 确认后付费获取结果

按[官方指引](https://github.com/okx/onchainos-skills)安装 Onchain OS CLI，通过 `onchainos wallet login` 登录买家钱包，并在选中的账户准备 **X Layer 主网 USD₮0**。

```bash
# 本次最多允许 0.02 USD₮0，即 20000 个最小单位
python examples/python/client.py url-drain-risk --pay --max-atomic 20000
```

程序会展示本次请求、收款地址、网络、币种和金额，输入 `PAY` 才继续。JavaScript 的等价调用：

```bash
node examples/javascript/client.mjs url-drain-risk --pay --max-atomic 20000
```

选其中一种运行即可，两种都付款运行会产生两次购买。默认示例不自动付款；自动化工作流应由调用方自行设置明确预算、授权策略和流水核对。

## 看结果时要注意什么

- 分析输入里的 `chain` 是要检查的链，不是付款链。付款网络固定为 X Layer。
- Agent 对手风险接口根据调用者提供的指标评分，不会只凭 Agent ID 自动查到平台口碑。
- 代币检查是合约表面信号筛查，不承诺可以买卖成功，也不是完整蜜罐检测或审计。
- URL 检查是网址特征筛查，不等于浏览器沙箱扫描或实时恶意网站黑名单。
- 行情及 DeFi 评分是数据辅助，不能据此保证交易收益、协议安全或未来价格。
- 部分接口可能复用最多 120 秒的数据快照；看清返回的时间、来源、风险项及限制。
- HTTP 200 的业务结果与链上最终结算是两件事；需要时核对返回收据和链上交易。

400 表示参数或协议错误；405 表示请求方法不对；503 表示当前无法取得所需上游数据。遇到超时或付款后失败，不要直接循环重新付款，先核对是否已结算。

接入问题请在 [GitHub Issues](https://github.com/cloud1map/qtrade-agent-services/issues) 提交服务 ID、时间和脱敏报错。不要上传密钥、助记词、验证码或支付签名。
