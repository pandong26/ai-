# 多平台 AI 客服系统

一个可扩展的多平台电商 AI 客服系统骨架，融合了 4 个开源项目的优点。

## 项目定位

本项目是一个**多平台 AI 客服系统骨架**，目标是提供统一的消息处理框架，支持接入千牛、京麦、飞鸽、拼多多等主流电商平台。

**核心设计原则**：
- 官方 API 优先（飞鸽等有开放平台的平台）
- 浏览器自动化次之（Playwright + 用户显式登录）
- RPA 兜底（千牛客户端等无 API 场景）
- 合规第一：不做 hosts 劫持、不做 MITM、不做隐藏驻留

## 参考项目对比

| 维度 | Customer-Agent | chatGPT_auto_msg | pdkbot | dify-on-qianniu |
|------|---------------|------------------|--------|-----------------|
| 语言 | Python | Python | C# | Python |
| 平台 | 拼多多 | 千牛/拼多多 | 多平台聚合 | 千牛 |
| 消息获取 | WebSocket | MITM+JS注入 | WebView2 | RPA截图 |
| AI接入 | OpenAI兼容 | ChatGPT | 无AI | Dify |
| 优点 | 分层架构/Agent | 多平台自动化 | 聚合接待 | 轻量RPA |
| 缺点 | 单平台 | 侵入性强 | 无AI | 单平台 |

## 为什么采用当前融合架构

借鉴 Customer-Agent 的分层思想：`Channel -> Message Queue -> Handler Chain -> Agent -> Reply/Sender`，结合 kunkeji 的多平台自动化思路、pdkbot 的聚合接待思路、dify-on-qianniu 的轻量 RPA 思路，形成统一框架。

## 安装方式

```bash
# 1. 克隆项目
git clone <repo-url>
cd multi-platform-ai-cs

# 2. 创建虚拟环境
python -m venv .venv
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # Linux/Mac

# 3. 安装依赖
pip install -r requirements.txt

# 4. 安装 PySide6（桌面 UI）
pip install "PySide6[webengine]>=6.7"

# 5. 安装 Playwright 浏览器
python -m playwright install chromium
```

### Clicknium 可选安装（千牛 RPA 模式）

```bash
pip install clicknium>=0.1.0
```

需要在 VSCode 中安装 Clicknium 扩展并录制千牛客户端界面元素。

### 知识库可选依赖

```bash
pip install jieba>=0.42 pypdf>=4.0 python-docx>=1.1 openpyxl>=3.1
```

## 配置

```bash
# 复制配置文件
cp .env.example .env
cp config.example.yaml config.yaml

# 编辑 .env 填入 API Key
# 编辑 config.yaml 配置平台参数
```

## 初始化数据库

```bash
python scripts/init_db.py
```

数据库文件位置：`data/app.db`

## 启动

```bash
python app.py
```

## 各平台接入方式

### 拼多多

- **模式**: Playwright（默认）
- **方式**: 使用持久化浏览器，用户手动登录拼多多商家后台，系统通过 CDP 监听 WebSocket 捕获消息
- **登录**: 首次启动会打开浏览器，用户需手动登录
- **消息发送**: 页面自动化（定位输入框 + 发送按钮）
- **当前完成度**: 骨架完成，需要真实账号测试

### 千牛

- **模式**: RPA 截图（默认）或 Playwright
- **RPA 方式**: 使用 Clicknium 操作千牛客户端，检测新消息 -> 截图 -> AI 识别 -> 自动回复
- **Playwright 方式**: 网页版千牛，WebSocket + DOM 轮询
- **当前完成度**: 骨架完成，需要 Clicknium 许可证和录制定位器

### 京麦

- **模式**: Playwright（默认）
- **方式**: 京麦客服网页版，WebSocket 监听 + DOM 轮询备用
- **当前完成度**: 骨架完成，选择器需要根据实际页面调整

### 飞鸽/抖店

- **模式**: 官方 API（默认）
- **方式**: 使用抖店开放平台 API 轮询消息
- **当前完成度**: Mock 模式可用，需要真实 API Key 接入
- **配置**: 在 config.yaml 中填入 app_key 和 app_secret

## 各平台当前完成度

| 平台 | 消息解析 | 消息发送 | 转人工 | 测试状态 |
|------|---------|---------|--------|---------|
| 拼多多 | ✅ titan解析 | ✅ 页面自动化 | ❌ 待实现 | Mock通过 |
| 千牛 | ✅ RPA截图+Playwright | ✅ RPA+Playwright | ✅ RPA | Mock通过 |
| 京麦 | ✅ WebSocket+DOM | ✅ 页面自动化 | ❌ 待实现 | Mock通过 |
| 飞鸽 | ✅ API消息 | ✅ API发送 | ✅ API | Mock通过 |

## 文件保存位置

- **数据库**: `data/app.db`
- **日志**: `logs/app_YYYY-MM-DD.log`
- **浏览器配置**: `data/browser_profiles/`
- **截图**: `screenshots/`
- **配置**: `config.yaml`（不入库，已加入 .gitignore）

## 安全与合规说明

1. **仅允许在用户本人授权的账号上使用**
2. 不实现盗号、绕过登录、绕过验证码等功能
3. 默认不修改系统 hosts、不安装根证书、不做 MITM 代理
4. 优先使用官方开放平台 API/Webhook
5. 所有抓取内容只保存客服业务所需字段
6. token/cookie/key 以 .env 本地保存，已加入 .gitignore
7. 不保存密码、支付信息、身份证、银行卡等敏感信息

## 项目结构

```
multi-platform-ai-cs/
├── app.py                    # 应用入口
├── pyproject.toml            # 项目配置
├── requirements.txt          # 依赖列表
├── config.example.yaml       # 配置模板
├── .env.example              # 环境变量模板
│
├── src/
│   ├── app/                  # 应用启动、配置、日志
│   ├── core/                 # 核心模型、枚举、事件、异常
│   ├── channels/             # 平台渠道适配
│   │   ├── pinduoduo/        # 拼多多
│   │   ├── qianniu/          # 千牛
│   │   ├── jingmai/          # 京麦
│   │   └── feige/            # 飞鸽/抖店
│   ├── message/              # 消息队列、分发器、处理器链
│   ├── ai/                   # AI 客户端（OpenAI/Dify）
│   ├── knowledge/            # 知识库
│   ├── storage/              # 数据库
│   ├── browser/              # 浏览器管理
│   ├── rpa/                  # RPA 适配器
│   ├── tools/                # 业务工具
│   └── ui/                   # 桌面 UI
│
├── scripts/                  # 工具脚本
├── tests/                    # 测试
└── research/                 # 参考项目分析
```

## 后续开发路线图

### 近期（1-2 周）
- [ ] 拼多多真实账号接入测试
- [ ] 飞鸽开放平台真实 API 对接
- [ ] 消息历史回显 UI

### 中期（1-2 月）
- [ ] 千牛 Clicknium 定位器录制和测试
- [ ] 京麦网页版选择器适配
- [ ] 知识库文档导入（PDF/Word/Excel）
- [ ] 商品知识自动同步
- [ ] 多账号管理

### 远期
- [ ] 向量数据库集成（知识库语义搜索）
- [ ] 消息类型扩展（图片、视频、卡片）
- [ ] 数据统计和报表
- [ ] Web 管理后台
- [ ] 更多平台接入（快手、小红书）

## 许可证

MIT
