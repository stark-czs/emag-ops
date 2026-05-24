# EMAG Ops 运营知识库

## 定价规则
- 涨价 → XLS直改sale_price，上传dcv-import
- 降价 → 必须走活动(Smart Deals/Campaign)
- 活动提报以最高报名价提交 = max(min_price, CMMP×0.95)
- 利润率红线: ≥35%，清仓品除外

## 模板选择
| 场景 | 用哪个模板 |
|------|-----------|
| 单纯改价 | price_update.xlsx (21列) |
| 改价+库存 | price_stock_update.xlsx (29列) |
| 折扣活动 | campaign_proposal.xlsx (28列) |

## EMAG 关键URL
- P&L: marketplace.emag.ro/invoice/product-profit-and-loss/list
- 导入: marketplace.emag.ro/dcv-import
- 订单: marketplace.emag.ro/order/list-xb
- 广告: advertising.emag.net/campaign-manager

## 汇率
1 RON = 1.6 RMB | 1 RMB = 0.625 RON
平台费率: ~33% (佣金+FBE+Genius)
