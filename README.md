# rent-app 房屋租赁展示 APP（课程作业）

面向租客的房源展示移动端 H5，右上角 AI 按钮接入聊天 + RAG 向量库查询。

## 技术栈

- 前端：Vue3 + Vite + Vant（移动端 H5）
- 后端：FastAPI
- 数据：`houses.json`（普通查询）+ ChromaDB（向量检索）
- LLM：DeepSeek API（.env 配置）
- Embedding：默认本地哈希词袋向量（离线可运行），可通过 `.env` 接入远程 OpenAI 兼容 Embedding

## 目录结构

```
rent-app/
├── backend/
│   ├── main.py           # FastAPI 入口，3 个接口
│   ├── rag_engine.py     # ChromaDB 检索 + 拼 prompt + 调 LLM
│   ├── embeddings.py     # 向量化：远程 Embedding 优先，本地哈希词袋兜底
│   ├── init_data.py      # 生成房源数据（LLM 或内置 24 条）→ JSON + 向量入库
│   ├── houses.json       # 房源数据（LLM 生成或内置示例）
│   ├── chroma_db/        # ChromaDB 持久化向量库
│   ├── requirements.txt
│   └── .env.example      # DEEPSEEK_API_KEY=sk-xxx（复制为 .env 生效）
├── frontend/             # Vue3 + Vant，移动端 H5
│   └── src/
│       ├── views/Home.vue         # 首页（还原原型图 6 大模块）
│       ├── components/AIChat.vue  # 聊天抽屉（含引用房源卡片）
│       └── api/index.js           # 接口请求
└── static/images/        # 房源图片（每套房 1 张，loremflickr 免费图）
```

## 后端接口

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/api/houses?category=&keyword=` | 首页列表（金刚位分类 / 关键词过滤） |
| GET | `/api/houses/{id}` | 房源详情 |
| POST | `/api/chat` | 问题 → ChromaDB 召回 top-3 → LLM 回答 → `{answer, houses, house_ids}` |

## 启动流程

```
cd backend
python3 -m venv .venv                    # 首次：创建虚拟环境
.venv/bin/pip install -r requirements.txt
cp .env.example .env                     # 填入 DEEPSEEK_API_KEY（可选）
.venv/bin/python init_data.py            # 生成数据 + 灌向量库
.venv/bin/uvicorn main:app --reload      # 后端 http://127.0.0.1:8000

cd ../frontend
npm install
npm run dev                              # 前端 http://localhost:5173
```

> 未配置 `DEEPSEEK_API_KEY` 时，`init_data.py` 使用内置 24 条示例数据，聊天回答使用本地模板，项目仍可完整演示。配置了 key 后，房源数据与聊天回答均由 DeepSeek 生成。

## 首页布局（照原型图还原，6 大模块）

1. 顶部搜索栏：定位"广州" + 圆角搜索框 + 右上角 AI 聊天按钮
2. 运营 Banner：轮播图 + 指示点
3. 金刚位 2×4 网格：合租 / 独卫主卧 / 整租1居 / 整租2-3居 / 小客厅 / 大客厅 / 短租 / 押金0首付
4. 服务与计划区：硅谷家服 / 硅谷智能 / 谷粒·精英·企业·English 四色卡片 / 业主委托横幅
5. 周边房源推荐：双列网格卡片（图 + 区域 Label + 红色价格 + 标题 + 绿色 Tag，点击看详情）
6. 底部 TabBar：首页 / 消息 / 社区 / 我的 + 圆形按钮

## RAG 流程（演示讲解重点）

```
用户提问 → 向量化问题 → ChromaDB 检索 top-K 房源
→ 房源文本拼入 prompt → LLM 基于数据回答 → 前端展示回答 + 引用房源卡片
```

关键点：

- 向量库中每套房源存一条"拼接文本"（标题 + 区域 + 地铁站 + 类型 + 标签 + 配套 + 描述），语义检索召回；
- `embeddings.get_embedding()` 在灌库与查询两端保持一致；
- `rag_engine.chat()` 召回 top-3 拼进 prompt，强制 LLM 只依据召回数据回答；
- 前端聊天抽屉渲染回答，并把召回房源渲染成可点击卡片。

## 配色规范

- 主色/点缀：薄荷绿/翡翠绿（按钮、Tag、选中 Tab）
- 价格高亮：橙红/朱红
- 辅助：暖黄（押金0首付）、淡橙（Banner）
- 背景：纯白 + 浅灰分割，文字深灰/黑
