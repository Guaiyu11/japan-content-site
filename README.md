# Japan Content Site

日本 + 欧美 市场自动内容生成网站 | Auto-generated content for Japan + Western markets

## 📁 项目结构

```
japan-content-site/
├── index.html           # 日本市场主页 (ja)
├── index-en.html        # 欧美市场主页 (en)
├── article_template.html # 文章模板
├── generate.py          # 核心内容生成脚本
├── publish.sh           # 手动发布脚本
├── feed.xml             # RSS Feed
├── assets/
│   ├── style.css        # 日语站样式
│   └── style-en.css     # 英语站样式
├── articles/
│   ├── yoga/
│   ├── fitness/
│   ├── recipes/
│   └── tech/
└── .github/workflows/
    └── daily.yml        # 每日自动生成
```

## 🚀 快速开始

### 1. 生成内容

```bash
# 日语内容（日本市场）
python generate.py --lang ja --category all --count 3

# 英语内容（欧美市场）
python generate.py --lang en --category all --count 3

# 指定分类
python generate.py --lang ja --category yoga --count 5

# 手动发布到 GitHub
bash publish.sh ja
bash publish.sh en
```

### 2. 参数说明

| 参数 | 说明 | 可选值 |
|------|------|--------|
| `--lang` | 语言/市场 | `ja`, `en` |
| `--category` | 文章分类 | `yoga`, `fitness`, `recipes`, `tech`, `all` |
| `--count` | 每分类生成篇数 | 默认 3 |
| `--topics-file` | 自定义话题 JSON | 文件路径 |

### 3. GitHub Actions 自动部署

- 每天 UTC 00:00 自动运行
- 生成 4 分类 × 2 语言 × 3 篇 = 24 篇文章/天
- 自动推送到 GitHub → Vercel 自动部署

**需要设置 Secret:**
- `MINIMAX_API_KEY`: MiniMax API 密钥

## 📝 内容风格差异

### 🇯🇵 日语内容（日本）
- 谦逊语气：`〜かもしれません`、`〜のようです`
- 间接表达：避免「最高」，用「とても良いでしょう」
- 情感共鸣：情景描写开头
- 结尾：感谢 + 期待互动

### 🇺🇸 英语内容（欧美）
- 直接有力：标题即承诺
- 数据驱动：具体数字、统计数据
- 行动号召：`This is the best`, `You need to X`
- 结尾：Share / Comment / Subscribe

## 💰 成本估算

| 项目 | 计算 |
|------|------|
| 每天生成 | 24 篇文章 (12 ja + 12 en) |
| 每篇字数 | 1500-2000 字 |
| MiniMax 费率 | ~$0.001/1K tokens (估算) |
| 每篇 tokens | ~2000 tokens |
| **每天成本** | **~$0.048 (约 ¥7)** |
| **每月成本** | **~$1.44 (约 ¥210)** |

## 🖼️ 图片方案

使用 Unsplash Source API（免费）：
```python
get_image_url("yoga,meditation")
# → https://source.unsplash.com/1200x630/?yoga,meditation
```

## 📊 AdSense 占位符

在 `article_template.html` 中已预留位置：
```html
<!-- Google AdSense -->
<!-- 申请后替换 ca-pub-XXXXXXXX -->
```

## 🛠️ 技术栈

- **生成**: Python 3 + MiniMax API
- **静态站点**: HTML + CSS（响应式）
- **部署**: Vercel（GitHub 联动）
- **CI/CD**: GitHub Actions
- **字体**: Noto Sans JP / Inter

## 📄 许可证

MIT
