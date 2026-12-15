# job-radar 外包需求雷达

[English](README.md)

不用再挨个刷外包网站。`job-radar` 读取各平台的**公开接口**，按你写的技能给每条需求打分，生成一份排好序的报告：最对口、竞争最少、预算最高的排在前面。

## 支持的平台（10 个）
- **Freelancer.com**：公开项目接口，默认 38 个搜索词，预算按接口汇率换算成美元。
- **RemoteOK、Remotive、Jobicy、Himalayas、We Work Remotely**：远程职位，只保留合同制、兼职、自由职业。
- **Hacker News** 每月外包帖：只保留"找人干活"的帖子。
- **V2EX**：外包节点和酷工作节点（酷工作只保留外包、兼职类）。
- **电鸭**：招聘帖分类。
- **GitHub 悬赏**：带 bounty 标签的 issue，过滤掉积分、代币悬赏和低于 50 美元的。

## 安装和使用
```bash
pip install -e ".[dev]"
jobradar scan                                  # 输出 Markdown 报告
jobradar scan --format json --out leads.json   # 也支持 csv
jobradar scan --seen seen.jsonl                # 记住看过的需求，新的标 ★
jobradar scan --config my.toml --min-score 8   # 用自己的技能配置
jobradar scan --fixtures tests/fixtures        # 离线运行，用录好的样例数据
```

## 自定义
复制 `jobradar/default_config.toml` 为 `my.toml`，改这几项：
- `[[skills]]`：每项技能写一个正则、一个权重和一个名称，标题里命中算两次。
- `core_pattern`：标题必须命中这个，才参与打分。
- `avoid_pattern`：不接的活，比如设计、销售，以及违规单（绕过验证码、刷评）。
- `[sources.*]`：每个平台的搜索词、页数、最低悬赏金额。

## 守规矩
- 只读公开接口，不登录，不爬需要权限的内容，不破解验证码。
- 每次请求至少间隔 1.2 秒，带重试和退避。
- 不投标，不发消息，只告诉你去哪里看。

## 开发
```bash
pytest -q   # 22 个离线测试，每个平台都有样例数据，不需要联网
```

本项目借助 AI 辅助开发（Claude），MIT 许可。
