# research-bookmarks-public

[English](README.md) | 简体中文

公开安全书签目录与可导入浏览器的 HTML 产物。

**选择书签版本** · [简体中文 HTML](exports/research-engineering-bookmarks-public.html) · [English HTML](exports/research-engineering-bookmarks-public-en.html)

## 职责

本仓库独立维护结构化公开来源、公开 taxonomy、确定性浏览器导出器、聚合报告和
可导入浏览器的产物。

## 当前快照

- 两版均为 336 条公开链接，分为 17 个大类、72 个子目录，排列顺序相同。
- 基线命名、分类、归属和冗余审计见
  [目录审计](docs/catalog-audit-2026-07-17.md)。

## 核心文件

- `data/public-sources.json`：持续维护的公开目录。
- `data/taxonomy.json`：公开 taxonomy。
- `data/labels.en.json`：英文目录名和需要本地化的书签标题。
- `exports/`：可导入浏览器的简体中文和英文文件。
- `data/projection-report.json`：生成的计数与边界检查。

## 导入浏览器

在 GitHub 文件页面点 **Download raw file** 保存 `.html` 文件，任选一版在浏览器书签管理器中导入。
[导入指南](exports/README.md#简体中文)列出 Chrome、Edge、Firefox 和 macOS Safari 的入口。
如果浏览器没有批量导入功能，也可打开 HTML，逐个访问并收藏所需站点。

## 低频更新

仅在公开目录变化时运行：

编辑 `data/public-sources.json`，增删条目时同步更新其中的 `counts.public_sources`。
规范标题保持简洁，区域版本写入 `market_scope`；导出时自动为同名区域版本添加显示标签。
每个大类中的子目录和书签按记录出现顺序排列。所有链接（包括证据、跳转及历史地址）都应是
不含凭据的公开 HTTPS 地址。非 HTTPS 历史地址直接省略，不要推测其 HTTPS 版本。
新增目录或中文标题时，在 `data/labels.en.json` 补齐英文名称。两个版本由同一份目录生成。

```bash
python -B scripts/build_public_bookmarks.py
python -B scripts/build_projection_report.py
python -B scripts/test_projection.py
python -B scripts/verify.py
python -B scripts/simulate_user_flow.py
```

CI 对两个生成器使用 `--check`，导出或报告过期时会报错。

## 隐私与贡献

优先收录出版方、产品、官方文档或项目的正式入口。第三方来源应当有可辨认的发布方或
维护者，并有足够证据支撑其具体用途。收录前核对地址和内容范围，目录只提供指向源站的链接。

`brand_verified` 表示已根据证据链接确认发布方、项目或服务品牌；仅 `legal_entity_verified`
表示已核实法律主体。网址访问状态单独记录，自动访问可能受到限制。

确有收录缺口时，用纯文本「待补充」占位。核验通过后，再从同一份目录生成两版书签。

- **待补充** · 中文图数据库厂商资料。复查现有厂商入口在不同客户端的证书兼容性，
  必要时寻找官方替代地址。

`research-bookmarks` 可以提出经过审查的公开安全候选，但由本仓决定是否收录。禁止
提交原始私有书签、目录路径、浏览历史、账号或 session 数据、凭据、私有备注和本地
URL。小范围来源或分类修正可直接使用普通 GitHub Issue 或 Pull Request；本项目不设
正式支持或发布周期。安全与隐私问题按 [SECURITY.md](SECURITY.md) 处理。

## 自愿赞助

赞助完全自愿，用于支持偶尔维护；不购买支持优先级、来源准入、功能、发布或技术影响力。

- 人民币：扫描下方微信支付或支付宝收款码。
- 其他受支持币种：使用
  [PayPal 付款链接](https://www.paypal.com/ncp/payment/LNTF8KXGJXMZY)。

付款前请核对结算页面显示的收款方。

<table>
  <tr>
    <td align="center"><strong>微信支付（人民币）</strong><br><img src="docs/assets/sponsoring/wechat-pay.png" alt="微信支付自愿赞助收款码" width="280"></td>
    <td align="center"><strong>支付宝（人民币）</strong><br><img src="docs/assets/sponsoring/alipay.png" alt="支付宝自愿赞助收款码" width="280"></td>
  </tr>
</table>
