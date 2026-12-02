# 共用规则集订阅

选择对应客户端的 Raw 地址，在你原来的配置中绑定自己的策略。

## 固定版本

| 规则集 | 条数 | 小火箭 | Quantumult X |
| --- | ---: | --- | --- |
| X / Twitter | 24 | [Raw](https://raw.githubusercontent.com/lihuu/Rules-For-Quantumult-X/main/Generated/RuleSets/e664d4515601/shadowrocket/twitter.list) | [Raw](https://raw.githubusercontent.com/lihuu/Rules-For-Quantumult-X/main/Generated/RuleSets/e664d4515601/quanx/twitter.list) |
| Claude | 19 | [Raw](https://raw.githubusercontent.com/lihuu/Rules-For-Quantumult-X/main/Generated/RuleSets/e664d4515601/shadowrocket/claude.list) | [Raw](https://raw.githubusercontent.com/lihuu/Rules-For-Quantumult-X/main/Generated/RuleSets/e664d4515601/quanx/claude.list) |
| OpenAI | 34 | [Raw](https://raw.githubusercontent.com/lihuu/Rules-For-Quantumult-X/main/Generated/RuleSets/e664d4515601/shadowrocket/openai.list) | [Raw](https://raw.githubusercontent.com/lihuu/Rules-For-Quantumult-X/main/Generated/RuleSets/e664d4515601/quanx/openai.list) |
| Apple | 1,854 | [Raw](https://raw.githubusercontent.com/lihuu/Rules-For-Quantumult-X/main/Generated/RuleSets/e664d4515601/shadowrocket/apple.list) | [Raw](https://raw.githubusercontent.com/lihuu/Rules-For-Quantumult-X/main/Generated/RuleSets/e664d4515601/quanx/apple.list) |
| 国内域名 | 110,250 | [Raw](https://raw.githubusercontent.com/lihuu/Rules-For-Quantumult-X/main/Generated/RuleSets/e664d4515601/shadowrocket/geosite-cn.list) | [Raw](https://raw.githubusercontent.com/lihuu/Rules-For-Quantumult-X/main/Generated/RuleSets/e664d4515601/quanx/geosite-cn.list) |
| 本地域名分类 | 132 | [Raw](https://raw.githubusercontent.com/lihuu/Rules-For-Quantumult-X/main/Generated/RuleSets/e664d4515601/shadowrocket/geosite-private.list) | [Raw](https://raw.githubusercontent.com/lihuu/Rules-For-Quantumult-X/main/Generated/RuleSets/e664d4515601/quanx/geosite-private.list) |
| 国内网段 | 9,735 | [Raw](https://raw.githubusercontent.com/lihuu/Rules-For-Quantumult-X/main/Generated/RuleSets/e664d4515601/shadowrocket/geoip-cn.list) | [Raw](https://raw.githubusercontent.com/lihuu/Rules-For-Quantumult-X/main/Generated/RuleSets/e664d4515601/quanx/geoip-cn.list) |
| 保留网段 | 28 | [Raw](https://raw.githubusercontent.com/lihuu/Rules-For-Quantumult-X/main/Generated/RuleSets/e664d4515601/shadowrocket/geoip-private.list) | [Raw](https://raw.githubusercontent.com/lihuu/Rules-For-Quantumult-X/main/Generated/RuleSets/e664d4515601/quanx/geoip-private.list) |
| 通用 AI 旧清单 | 14 | — | [上游固定版](https://raw.githubusercontent.com/limbopro/Profiles4limbo/3a5cb8fb042f5f6bd2da127863d973866e8ebb3a/AI_Platforms_qx.list) |

## 每日 GeoSite / GeoIP 版本

GitHub Actions 每天北京时间 09:17 检查 [Loyalsoldier 的公开发布](https://github.com/Loyalsoldier/v2ray-rules-dat/releases/latest)，通过 SHA-256 校验后更新下面的地址。固定版本用来和当前 DAE 快照对照。自动版跟随上游，DAE 要使用同一份数据时对照清单里的 SHA-256。

| 规则集 | 小火箭 | Quantumult X |
| --- | --- | --- |
| X / Twitter | [Raw](https://raw.githubusercontent.com/lihuu/Rules-For-Quantumult-X/main/Generated/GeoSite/latest/shadowrocket/twitter.list) | [Raw](https://raw.githubusercontent.com/lihuu/Rules-For-Quantumult-X/main/Generated/GeoSite/latest/quanx/twitter.list) |
| Claude | [Raw](https://raw.githubusercontent.com/lihuu/Rules-For-Quantumult-X/main/Generated/GeoSite/latest/shadowrocket/claude.list) | [Raw](https://raw.githubusercontent.com/lihuu/Rules-For-Quantumult-X/main/Generated/GeoSite/latest/quanx/claude.list) |
| 国内域名 | [Raw](https://raw.githubusercontent.com/lihuu/Rules-For-Quantumult-X/main/Generated/GeoSite/latest/shadowrocket/geosite-cn.list) | [Raw](https://raw.githubusercontent.com/lihuu/Rules-For-Quantumult-X/main/Generated/GeoSite/latest/quanx/geosite-cn.list) |
| 本地域名分类 | [Raw](https://raw.githubusercontent.com/lihuu/Rules-For-Quantumult-X/main/Generated/GeoSite/latest/shadowrocket/geosite-private.list) | [Raw](https://raw.githubusercontent.com/lihuu/Rules-For-Quantumult-X/main/Generated/GeoSite/latest/quanx/geosite-private.list) |
| 国内网段 | [Raw](https://raw.githubusercontent.com/lihuu/Rules-For-Quantumult-X/main/Generated/GeoSite/latest/shadowrocket/geoip-cn.list) | [Raw](https://raw.githubusercontent.com/lihuu/Rules-For-Quantumult-X/main/Generated/GeoSite/latest/quanx/geoip-cn.list) |
| 保留网段 | [Raw](https://raw.githubusercontent.com/lihuu/Rules-For-Quantumult-X/main/Generated/GeoSite/latest/shadowrocket/geoip-private.list) | [Raw](https://raw.githubusercontent.com/lihuu/Rules-For-Quantumult-X/main/Generated/GeoSite/latest/quanx/geoip-private.list) |

[每日版数据版本和覆盖](https://raw.githubusercontent.com/lihuu/Rules-For-Quantumult-X/main/Generated/GeoSite/latest/manifest.json) · [固定版来源及校验值](manifest.json)

## 怎么加

- 小火箭在现有配置的规则中添加 RULE-SET，粘贴小火箭 Raw 地址并选择自己的策略。
- Quantumult X 在现有配置的分流资源中添加 QuanX Raw 地址并选择自己的策略。手写配置时在 filter_remote 里用 force-policy。
- 通用 AI 旧清单含 Google 域名和关键词，启用时检查与 Claude、OpenAI 的优先级。

固定版 OpenAI 和 Apple 来源为 blackmatrix7 的固定版本，附 [GPL-2.0](licenses/blackmatrix7-GPL-2.0.txt)。Geo 数据来源为 Loyalsoldier 与 v2fly，许可证在 licenses 目录。Apple 含通配符，使用支持 DOMAIN-WILDCARD 的小火箭版本。GeoSite 正则转换限制列在版本清单。
