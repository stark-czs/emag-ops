# 参与贡献

感谢你想帮忙改进 EMAG Ops！

## 报告问题

去 [Issues](https://github.com/your-org/emag-ops/issues) 新建一个issue，请包含：
- 你做了什么操作
- 期望看到什么
- 实际发生了什么
- 如果有报错，贴一下错误信息

## 提功能建议

去 [Discussions](https://github.com/your-org/emag-ops/discussions) 的 Ideas 分类。

## 贡献代码

1. Fork 这个仓库
2. 创建你的功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交改动 (`git commit -m 'feat: add amazing feature'`)
4. 推到你的 fork (`git push origin feature/amazing-feature`)
5. 开一个 Pull Request

## 开发指南

- Python 脚本放在 `scripts/`，每个脚本可独立运行
- 数据库操作通过 `db.py` 的统一接口
- 利润率计算用 `profit_analyzer.calc_margin()`
- 测试：直接 `python3 scripts/xxx.py` 看输出
