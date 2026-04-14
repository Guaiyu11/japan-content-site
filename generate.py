#!/usr/bin/env python3
"""
Japan Life Hub - Content Generator
Supports --lang ja (Japanese) and --lang en (English) with culturally adapted content.
"""

import argparse
import json
import os
import re
import sys
import textwrap
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.stderr.reconfigure(encoding='utf-8', errors='replace')
from datetime import datetime
from pathlib import Path
from typing import Optional

import requests

# ==================== CONFIG ====================
API_ENDPOINT = "https://api.minimaxi.com/v1/chat/completions"
API_KEY = "sk-cp-R7OKsXMucHD1BI4suytZoLf0JXWZGPCnH28ff7-i0AEGUw1aKLTfAXPjSC9-KFTm0w0831iN_gmmB4EJWrLwYrCRbkrYxJPh7haH8AXGZH7jAul6vBKnizE"
MODEL = "MiniMax-M2.7"

BASE_DIR = Path(__file__).parent
ASSETS_DIR = BASE_DIR / "assets"
ARTICLE_TEMPLATE_PATH = BASE_DIR / "article_template.html"

# ==================== CATEGORY TOPICS ====================
TOPICS = {
    "yoga": {
        "ja": [
            "ヨガの健康効果 - 每日続けるべき理由とは？",
            "朝10分のヨガ Routine - 忙しい朝でも簡単に",
            "オフィスヨガ - デスクでできる肩凝り解消法",
            "睡前瑜伽完全ガイド - 快眠を得るためのポーズ",
            "呼吸法入门 - 瑜伽の核心「調息」を活用する",
        ],
        "en": [
            "5 Yoga Poses Every Beginner Should Know in 2026",
            "10-Minute Morning Yoga Routine for Energy All Day",
            "Office Yoga: Fix Neck and Shoulder Pain at Your Desk",
            "Sleep Better Tonight with These Bedtime Yoga Poses",
            "Breathing Techniques That Will Transform Your Practice",
        ],
    },
    "fitness": {
        "ja": [
            "腹筋トレーニング完全ガイド - 科学的に効果的な方法",
            "HIIT workouts - 20分で脂肪を燃やす効率的な運動",
            "初心者のためのランニングプログラム - 6週間計画",
            "每日続ける拉伸の重要性 - 怪我防止とパフォーマンス向上",
            "<delete_file>質摂取の科学 - 筋肥大を目指す人のための最新情報",
        ],
        "en": [
            "The Ultimate Abs Workout Science - 6 Proven Methods",
            "HIIT vs Steady State: Which Burns More Fat?",
            "6-Week Running Program for Complete Beginners",
            "Why Stretching Every Day Will Change Your Body",
            "Protein Intake for Muscle Growth: The Science in 2026",
        ],
    },
    "recipes": {
        "ja": [
            "5分で完成の朝ごはん - 忙しい朝嬉しい簡単レシピ",
            "本格味噌汁の秘密 - ダシから学ぶプロの技術",
            "家庭本格カレー - スパイスの組み合わせで差をつける",
            "在家做寿司 - 初心者でも失敗しない手巻き寿司",
            "食費半減！家庭料理の見直し - 賢い食材の使い回し",
        ],
        "en": [
            "5-Minute Healthy Breakfast Ideas That Actually Fill You Up",
            "How to Make Restaurant-Quality Miso Soup at Home",
            "The Perfect Homemade Curry: Spice Blending Guide",
            "Sushi Making at Home: Easier Than You Think",
            "Meal Prep Made Simple: 1 Hour, 5 Days of Food",
        ],
    },
    "tech": {
        "ja": [
            "2026年AIツールおすすめ - 仕事効率化のプロが選ぶTOP10",
            "スマホ設定の虎の巻 - 安全と利便性を両立させる",
            "网络安全の基礎知識 - 個人でもできる有效的対策",
            "2026年流行の效率App - タスク管理与い時間術",
            "最新テクノロジー了吗 - 4月の注目トピックまとめ",
        ],
        "en": [
            "Best AI Tools in 2026: The Only List You Need",
            "Smartphone Settings That Protect Your Privacy Today",
            "Cybersecurity Basics: What 90% of People Get Wrong",
            "Top 10 Productivity Apps That Actually Work in 2026",
            "Tech News Roundup: What Happened This Month",
        ],
    },
}

# ==================== LANGUAGE CONFIGS ====================
LANG_CONFIGS = {
    "ja": {
        "site_name": "Japan Life Hub",
        "locale": "ja_JP",
        "category_display": {
            "yoga": "ヨガ",
            "fitness": "フィットネス",
            "recipes": "レシピ",
            "tech": "テクノロジー",
        },
        "site_url": "https://japan-life-hub.vercel.app",
        "author": "Japan Life Hub Editorial Team",
    },
    "en": {
        "site_name": "Global Wellness Hub",
        "locale": "en_US",
        "category_display": {
            "yoga": "Yoga",
            "fitness": "Fitness",
            "recipes": "Recipes",
            "tech": "Tech",
        },
        "site_url": "https://global-wellness-hub.vercel.app",
        "author": "Global Wellness Hub Editorial Team",
    },
}

# ==================== CONTENT STYLE PROMPTS ====================
CONTENT_STYLE = {
    "ja": {
        "system_prompt": "You are a professional Japanese content editor. Write ALL content in Japanese only. Do not use Chinese characters, English words, or romanization. Use humble indirect polite style appropriate for Japanese web content.",
        "user_prompt_template": "Write an article ENTIRELY in Japanese. Every word in Japanese. No English. No Chinese.\nTopic: {topic}\nCategory: {category}\nDate: {date}\n\nWrite natural modern Japanese. 4-6 sections. 1500-2000 chars. Include data. Humble polite style.\n\nReturn valid JSON with these exact fields (all values in Japanese): title, lead, meta_description, keywords, h2_sections (array of heading+content), summary, tags (5 items).",
    },
    "en": {
        "system_prompt": textwrap.dedent("""
            You are a professional content editor specializing in wellness, fitness, recipes, and technology.
            Your writing is direct, data-driven, and action-oriented—exactly what Western audiences expect.

            【STRICT STYLE RULES】
            - Direct headlines that make promises (avoid passive/indirect)
            - Short paragraphs, bullet points where appropriate
            - Confident tone: "This is the best", "You need to do X"
            - Include specific numbers, statistics, and data points
            - Lead with a hook that creates urgency or curiosity
            - H2 sections: 4-6 with bold claims
            - Each section: 150-250 words
            - Conclusion: ask for shares, comments, subscriptions
            - Word count: 1500-2000 words
            - No hedging like "might", "could be", "perhaps"—be direct
        """).strip(),
        "user_prompt_template": textwrap.dedent("""
            Topic: {topic}
            Category: {category}
            Publish Date: {date}

            Write a compelling {category} article (1500-2000 words) on the topic above.

            【Structure】
            - 4-6 H2 sections with direct, benefit-driven headings
            - H3 subsections where they add value
            - Include specific data points and numbers
            - A summary/next-steps section at the end

            【Tone】
            - Confident, direct, no-nonsense
            - Make clear recommendations with reasons
            - Include actionable steps the reader can take immediately
            - End with a call-to-action (share, comment, subscribe)

            【Output Format】
            Return ONLY pure JSON, no explanations:

            {{
              "title": "Article Title",
              "lead": "2-3 sentence hook that creates urgency",
              "meta_description": "150 char meta description for SEO",
              "keywords": "keyword1, keyword2, keyword3, keyword4, keyword5",
              "h2_sections": [
                {{
                  "heading": "H2 Section Title",
                  "content": "Section body text (use ### for H3 subsections)"
                }}
              ],
              "summary": "Wrap up with clear next steps and CTA",
              "tags": ["tag1", "tag2", "tag3", "tag4", "tag5"]
            }}
        """).strip(),
    },
}

# ==================== API CALL ====================
def generate_content(topic: str, category: str, lang: str, date: str) -> dict:
    """Call MiniMax API to generate article content."""
    config = LANG_CONFIGS[lang]
    style = CONTENT_STYLE[lang]
    cat_disp = config["category_display"][category]

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": style["system_prompt"]},
            {
                "role": "user",
                "content": style["user_prompt_template"].format(
                    topic=topic,
                    category=category,
                    category_disp=cat_disp,
                    date=date,
                ),
            },
        ],
        "temperature": 0.7,
        "max_tokens": 4000,
    }

    print(f"  🔄 Generating: {topic}")
    response = requests.post(API_ENDPOINT, headers=headers, json=payload, timeout=120)
    if response.status_code != 200:
        print(f"  ❌ API error {response.status_code}: {response.text[:200]}")
        raise Exception(f"API returned {response.status_code}")
    result = response.json()
    content = result["choices"][0]["message"]["content"].strip()
    if not content:
        raise Exception("API returned empty content")

    # Parse JSON from response
    # Try to extract JSON from markdown code blocks
    json_match = re.search(r"```json\s*(.*?)\s*```", content, re.DOTALL)
    if json_match:
        content = json_match.group(1)
    else:
        # Try plain JSON
        json_match = re.search(r"\{[\s\S]*\}", content)
        if json_match:
            content = json_match.group(1)

    if not content.strip():
        raise Exception(f"Could not parse JSON from response: {content[:100]}")

    return json.loads(content)


# ==================== SLUG & IMAGE ====================
def make_slug(title: str, lang: str) -> str:
    """Create URL-safe slug from title."""
    # Remove special chars, keep letters/numbers/spaces
    slug = re.sub(r"[^\w\s]", "", title)
    if lang == "ja":
        # For Japanese:romanize or use as-is with hyphens
        slug = re.sub(r"\s+", "-", slug)[:60]
    else:
        slug = slug.lower().replace(" ", "-")[:60]
    return slug


def get_image_url(keyword: str) -> str:
    """Get image URL from Unsplash source."""
    # Use source.unsplash.com (deprecated but still works) or picsum
    # Fallback to picsum.photos for reliability
    keyword_encoded = keyword.replace(" ", ",")
    return f"https://source.unsplash.com/1200x630/?{keyword_encoded}"


# ==================== HTML GENERATION ====================
def build_article_html(
    article_data: dict,
    category: str,
    lang: str,
    topic: str,
    publish_date: str,
    output_path: Path,
) -> None:
    """Build article HTML from template and content data."""
    config = LANG_CONFIGS[lang]
    cat_disp = config["category_display"][category]
    slug = make_slug(article_data["title"], lang)

    # Build body HTML from sections
    body_html = ""
    for section in article_data.get("h2_sections", []):
        # Check for H3 subsections (### in content)
        if "###" in section["content"]:
            parts = section["content"].split("###")
            body_html += f'<h2>{section["heading"]}</h2>\n'
            for part in parts:
                part = part.strip()
                if not part:
                    continue
                if "\n" in part and part.split("\n")[0].strip():
                    h3_line, *rest = part.split("\n", 1)
                    body_html += f"<h3>{h3_line.strip()}</h3>\n"
                    body_html += f"<p>{'</p><p>'.join([p.strip() for p in rest[0].split('\n') if p.strip()])}</p>\n"
                else:
                    body_html += f"<p>{'</p><p>'.join([p.strip() for p in part.split('\n') if p.strip()])}</p>\n"
        else:
            body_html += f'<h2>{section["heading"]}</h2>\n'
            paragraphs = [p.strip() for p in section["content"].split("\n") if p.strip()]
            body_html += "<p>" + "</p><p>".join(paragraphs) + "</p>\n"

    # Build tags HTML
    tags_html = "".join(
        f'<span class="article-tag">{tag.strip()}</span>' for tag in article_data.get("tags", [])
    )

    # Hero image
    hero_image = get_image_url(topic)

    # Related articles placeholder (links to index)
    related_html = f"""
    <li class="related-item">
      <div class="related-item-title"><a href="../index.html">{config["site_name"]} - Home</a></div>
    </li>
    """

    # OG image
    og_image = hero_image

    # Substitution map
    replacements = {
        "{{title}}": article_data["title"],
        "{{meta_description}}": article_data["meta_description"],
        "{{keywords}}": article_data.get("keywords", ""),
        "{{og_image}}": og_image,
        "{{publish_date}}": publish_date,
        "{{category}}": category,
        "{{category_display}}": cat_disp,
        "{{lead_paragraph}}": article_data["lead"],
        "{{hero_image}}": hero_image,
        "{{content}}": body_html,
        "{{summary}}": article_data["summary"],
        "{{tags}}": tags_html,
        "{{related_articles}}": related_html,
    }

    # Read template
    with open(ARTICLE_TEMPLATE_PATH, "r", encoding="utf-8") as f:
        html_content = f.read()

    # Read base index.html for common elements (header/footer)
    index_path = BASE_DIR / "index.html"
    if index_path.exists():
        with open(index_path, "r", encoding="utf-8") as f:
            index_content = f.read()

    # Apply replacements
    for old, new in replacements.items():
        html_content = html_content.replace(old, new)

    # Write output
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html_content)

    print(f"  ✅ Saved: {output_path.relative_to(BASE_DIR)}")


# ==================== RSS FEED ====================
def update_rss_feed(lang: str) -> None:
    """Update RSS feed with latest articles."""
    config = LANG_CONFIGS[lang]
    articles_dir = BASE_DIR / "articles"

    # Collect all articles
    all_articles = []
    for cat in ["yoga", "fitness", "recipes", "tech"]:
        cat_dir = articles_dir / cat
        if not cat_dir.exists():
            continue
        for html_file in cat_dir.glob("*.html"):
            # Extract date from filename or use file mtime
            mtime = html_file.stat().st_mtime
            all_articles.append((mtime, html_file))

    all_articles.sort(key=lambda x: x[0], reverse=True)

    # Build RSS items
    rss_items = []
    for _, article_path in all_articles[:20]:
        with open(article_path, "r", encoding="utf-8") as f:
            content = f.read()

        title_match = re.search(r"<title>([^<]+)</title>", content)
        desc_match = re.search(r'<meta name="description" content="([^"]+)"', content)
        date_match = re.search(r'<meta property="article:published_time" content="([^"]+)"', content)

        title = title_match.group(1) if title_match else "Article"
        description = desc_match.group(1) if desc_match else ""
        pub_date = date_match.group(1) if date_match else datetime.now().isoformat()
        link = f"{config['site_url']}/{article_path.name}"

        rss_items.append(
            f"""    <item>
      <title><![CDATA[{title}]]></title>
      <link>{link}</link>
      <description><![CDATA[{description}]]></description>
      <guid isPermaLink="true">{link}</guid>
      <pubDate>{pub_date}</pubDate>
    </item>"""
        )

    rss_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>{config["site_name"]}</title>
    <link>{config["site_url"]}</link>
    <description>Daily updated articles on wellness, fitness, recipes, and technology</description>
    <language>{config["locale"]}</language>
    <atom:link href="{config["site_url"]}/feed.xml" rel="self" type="application/rss+xml"/>
    <lastBuildDate>{datetime.now().strftime('%a, %d %b %Y %H:%M:%S +0000')}</lastBuildDate>
{rss_items}
  </channel>
</rss>"""

    rss_path = BASE_DIR / "feed.xml"
    with open(rss_path, "w", encoding="utf-8") as f:
        f.write(rss_xml)

    print(f"  📡 Updated RSS feed: {rss_path.name}")


# ==================== MAIN ====================
def main():
    parser = argparse.ArgumentParser(description="Generate content for Japan Life Hub")
    parser.add_argument(
        "--lang",
        choices=["ja", "en"],
        default="ja",
        help="Language: ja (Japanese) or en (English)",
    )
    parser.add_argument(
        "--category",
        choices=["yoga", "fitness", "recipes", "tech", "all"],
        default="all",
        help="Category to generate (or 'all')",
    )
    parser.add_argument(
        "--count",
        type=int,
        default=3,
        help="Number of articles per category (default: 3)",
    )
    parser.add_argument(
        "--topics-file",
        type=str,
        help="Optional JSON file with custom topics (overrides defaults)",
    )

    args = parser.parse_args()
    lang = args.lang
    config = LANG_CONFIGS[lang]

    print(f"\n{'='*50}")
    print(f"🏋️ Japan Content Generator")
    print(f"   Language: {lang.upper()} ({'日本語' if lang == 'ja' else 'English'})")
    print(f"   Category: {args.category}")
    print(f"   Articles per category: {args.count}")
    print(f"{'='*50}\n")

    # Load topics
    if args.topics_file:
        with open(args.topics_file, "r", encoding="utf-8") as f:
            custom_topics = json.load(f)
            # Merge with defaults
            for cat in ["yoga", "fitness", "recipes", "tech"]:
                if cat in custom_topics:
                    TOPICS[cat][lang] = custom_topics[cat]
    else:
        # Use date to rotate through topics
        pass

    categories = ["yoga", "fitness", "recipes", "tech"] if args.category == "all" else [args.category]
    today = datetime.now().strftime("%Y-%m-%d")

    total_generated = 0

    for cat in categories:
        print(f"\n📂 Category: {cat}")
        print("-" * 30)

        cat_dir = BASE_DIR / "articles" / cat
        cat_dir.mkdir(parents=True, exist_ok=True)

        # Get topics for this category
        topics = TOPICS.get(cat, {}).get(lang, [])

        if not topics:
            print(f"  ⚠️ No topics found for {cat}/{lang}")
            continue

        # Take first `count` topics
        selected_topics = topics[: args.count]

        for i, topic in enumerate(selected_topics):
            try:
                # Generate content
                article_data = generate_content(topic, cat, lang, today)

                # Create filename
                slug = make_slug(article_data["title"], lang)
                filename = f"{today}-{slug}.html"
                output_path = cat_dir / filename

                # Build HTML
                build_article_html(
                    article_data=article_data,
                    category=cat,
                    lang=lang,
                    topic=topic,
                    publish_date=today,
                    output_path=output_path,
                )

                total_generated += 1

            except Exception as e:
                print(f"  ❌ Error generating '{topic}': {e}")
                import traceback
                traceback.print_exc()

    print(f"\n{'='*50}")
    print(f"✅ Generation complete!")
    print(f"   Total articles: {total_generated}")
    print(f"   Categories: {', '.join(categories)}")
    print(f"{'='*50}\n")

    # Update RSS feed
    if total_generated > 0:
        update_rss_feed(lang)

    return 0


if __name__ == "__main__":
    sys.exit(main())
