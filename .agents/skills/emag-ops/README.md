# EMAG Ops — 跨境电商EMAG卖家运营助手

> 🧪 **早期测试版（Early Beta）** — 免费开源，欢迎大家试用和反馈。

自动化EMAG Marketplace运营：活动报名、利润分析、库存周转预警、每日数据同步。

## 适用人群

在EMAG Marketplace（罗马尼亚电商平台）上开店的跨境电商卖家，特别是中国卖家。

## 安装

```bash
npx skills add https://github.com/your-org/emag-ops --skill emag-ops
```

## 环境要求

- Python 3.12+，安装 `openpyxl`, `playwright`
- EMAG Marketplace 卖家账号
- Playwright 浏览器会话（首次运行会自动打开浏览器登录）
- 以下文件放在 `~/Desktop/EMAG/`：
  - `emag_price_stock_template.xlsx`（从EMAG后台下载）
  - `eMAG平台进货明细表.xlsx`（你自己的采购数据）

## 快速上手

在 Claude Code 里说：

```
同步数据          → 导出P&L，更新产品，计算KPI
帮我报活动        → 发现可报活动 → 利润筛选 → 生成报名文件
算利润            → 全店利润率排行榜
哪些滞销          → 周转>90天+死库存清单
```

## 功能

| 模块 | 做什么 |
|------|--------|
| 每日同步 | P&L导出 → 入库 → 产品/成本同步 |
| 活动引擎 | 扫描可报活动 → 匹配产品 → 利润筛选 → 智能填价 → 生成XLS |
| 利润分析 | 用真实成本+平台费算每个产品的实际利润率 |
| 库存预警 | 自动标出周转>90天的滞销品和零销量的死库存 |

## 文件结构

```
emag-ops/
├── SKILL.md              Agent 指令
├── README.md             本文件
├── CONTRIBUTING.md       参与贡献指南
├── scripts/              自动化脚本
├── templates/            EMAG XLSX 模板
├── memory/               运营知识库
└── data/                 本地数据库（自动创建）
```

## 隐私

所有数据留在你的电脑上，永不上传。

## 反馈 & 贡献

这是早期测试版，你的反馈非常重要！

- 🐛 发现bug → [GitHub Issues](https://github.com/your-org/emag-ops/issues)
- 💡 提建议 → [GitHub Discussions](https://github.com/your-org/emag-ops/discussions)
- 🤝 想贡献 → 看 [CONTRIBUTING.md](./CONTRIBUTING.md)

## 路线图

- [x] V1: 活动引擎 + 利润分析 + 库存预警（免费）
- [ ] V2: 广告引擎 + 关键词优化（付费）
- [ ] V2: 集体智慧飞轮 — 匿名关键词池、活动策略共享
- [ ] V3: 竞品价格监控 + 自动比价

## License

MIT
