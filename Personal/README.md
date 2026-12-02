# 个人域名规则

源文件是 [rules.json](rules.json)。初版来自 DAE 生效的 `[filter_local]` 公共域名规则。修改源文件后，GitHub Actions 生成两端使用的清单。客户端引用所在分支的 Raw 地址，接着在客户端刷新规则资源。

| 顺序 | 用途 | 小火箭 | Quantumult X |
| --- | --- | --- | --- |
| 1 | 拦截 | [block](shadowrocket/block.list) | [block](quanx/block.list) |
| 2 | 精确直连例外，包括 Apple 更新和游戏下载 | [direct](shadowrocket/direct.list) | [direct](quanx/direct.list) |
| 3 | 明确走普通代理 | [proxy](shadowrocket/proxy.list) | [proxy](quanx/proxy.list) |
| 4 | 需要备用出口的站点 | [alternate](shadowrocket/alternate.list) | [alternate](quanx/alternate.list) |
| 5 | 需要支持故障切换出口的站点 | [failover](shadowrocket/failover.list) | [failover](quanx/failover.list) |

小火箭通过 `RULE-SET` 添加并选择本机策略。Quantumult X 通过分流资源添加，使用 `force-policy` 绑定本机策略。把这组手写规则放在广泛的直连和兜底规则之前，保留上表的顺序。有更精确的例外时，以实际客户端测试的命中规则为准。

匹配类型有 `exact`（完整域名）和 `suffix`（域名及子域名）。每个列表在设备上绑定一个策略。没有匹配的请求依照设备配置继续分流。请仅提交可公开的域名。内网、设备、节点、订阅和其他涉及隐私的规则保留在本地。
