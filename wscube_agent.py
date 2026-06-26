#!/usr/bin/env python3
"""
WsCube Tech — Content Intelligence Agent
Research → Trends → Psychology → Script → Distribution

Usage:
    python wscube_agent.py "Google Ads Career 2025"
    python wscube_agent.py "Meta Ads" --goal leads --length medium
    python wscube_agent.py "AI Tools" --goal authority --frameworks myth_buster,hook_loop,story_arc
"""

import os
import re
import sys
import argparse
import textwrap
from pathlib import Path
from datetime import datetime

import openai


# ─── Search Backend ────────────────────────────────────────────────────────────

def _search_tavily(query: str, max_results: int = 5) -> list[dict]:
    from tavily import TavilyClient
    client = TavilyClient(api_key=os.environ["TAVILY_API_KEY"])
    response = client.search(query, max_results=max_results)
    return [
        {
            "title": r.get("title", ""),
            "snippet": r.get("content", "")[:400],
            "url": r.get("url", ""),
        }
        for r in response.get("results", [])
    ]


def _search_duckduckgo(query: str, max_results: int = 5) -> list[dict]:
    from duckduckgo_search import DDGS
    results = []
    with DDGS() as ddgs:
        for r in ddgs.text(query, max_results=max_results):
            results.append({
                "title": r.get("title", ""),
                "snippet": r.get("body", "")[:400],
                "url": r.get("href", ""),
            })
    return results


def web_search(query: str, max_results: int = 5) -> list[dict]:
    """Tavily first (richer results), DuckDuckGo as free fallback."""
    if os.environ.get("TAVILY_API_KEY"):
        try:
            return _search_tavily(query, max_results)
        except Exception as e:
            print(f"    [Tavily error, falling back to DuckDuckGo]: {e}")
    try:
        return _search_duckduckgo(query, max_results)
    except ImportError:
        print("    [WARNING] No search backend found. Install: pip install duckduckgo-search")
        return []
    except Exception as e:
        print(f"    [Search error]: {e}")
        return []


# ─── Utilities ─────────────────────────────────────────────────────────────────

def slugify(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_-]+", "-", text)
    return text.strip("-")


def print_header(title: str) -> None:
    print(f"\n{'═'*62}")
    print(f"  {title}")
    print(f"{'═'*62}")


# ─── Framework Library ─────────────────────────────────────────────────────────

FRAMEWORKS = {
    "hook_loop": {
        "name": "Hook + Loop (Curiosity Gap)",
        "best_for": "educational tips, career advice",
        "instructions": """
Structure:
[HOOK — 0:00-0:03]: Scroll-stopping opener — promise ya mystery
[LOOP OPEN]: Build curiosity — "end tak ruko, ye important hai"
[DELIVER]: Main content — facts, tips, story
[LOOP CLOSE]: Fulfill the promise from hook
[CTA]: Specific — save / comment / DM

Hook starters: "Ye baat koi nahi batata...", "[N] cheezein jo galat kar rahe ho",
"Maine [X] karke [result] kiya — sirf [time] mein"
""",
    },
    "pas": {
        "name": "PAS (Problem → Agitate → Solution)",
        "best_for": "course promotion, skill gaps, fear-based hooks",
        "instructions": """
Structure:
[PROBLEM]: Relatable pain point — direct address to viewer
[AGITATE]: Deepen the problem — show consequences if ignored
[SOLUTION]: Introduce WsCube / skill / course naturally
[PROOF]: Social proof or a tangible result
[CTA]: Give them a reason to act NOW

Hook starters: "Agar abhi [problem] hai toh [consequence] pakka hoga...",
"Sirf [X]% log ye jaante hain, baaki waqt barbaad karte hain"
""",
    },
    "story_arc": {
        "name": "Story Arc (Relatability Engine)",
        "best_for": "testimonial content, motivation, before/after",
        "instructions": """
Structure:
[SCENE SET]: Real situation — viewer immediately relates
[STRUGGLE]: Problem phase — make them feel it
[TURNING POINT]: One insight or realization changes everything
[TRANSFORMATION]: The after-state — specific, tangible
[LESSON]: Single clear takeaway
[CTA]: DM / comment / save prompt

Hook starters: "6 mahine pehle mujhe [problem] tha, aaj [result]...",
"Ek student ne mujhse poochha — [question]...",
"Ye mistake maine khud ki thi..."
""",
    },
    "myth_buster": {
        "name": "Myth Buster (Authority Builder)",
        "best_for": "SEO, Google Ads, AI tools, expert positioning",
        "instructions": """
Structure:
[MYTH]: State the common wrong belief confidently
[REALITY]: Flip it with a surprising fact
[PROOF]: Data / example / case study to back it
[IMPLICATION]: What this means for the viewer's situation
[ACTION]: What they should do instead
[CTA]: "Save karo taaki bhool na jao"

Hook starters: "[Topic] ke baare mein ye 3 baatein bilkul galat hain",
"Agar ye soch rahe ho toh tum bhi ghalat ho",
"Expert log ye nahi karte, beginners ye sochte hain"
""",
    },
    "list_format": {
        "name": "List Format (Save-Bait)",
        "best_for": "broad reach, saves, algorithm push",
        "instructions": """
Structure:
[HOOK]: "{Number} [topic] tips jo school ne nahi sikhaye"
[TEASE]: "Number [X] sabse important hai — end tak ruko"
[LIST ITEMS]: Each point short, punchy, actionable (Hinglish)
[SURPRISE]: Last tip — unexpected or slightly controversial
[CTA]: "Save karo — baad mein kaam aayega"

Hook starters: "5 [topic] secrets jo fresher nahi jaanta",
"[Topic] ke 7 shortcuts — note kar lo"
""",
    },
    "trending_news": {
        "name": "Trending News Hook (Timely Content)",
        "best_for": "algorithm boost during trending moments",
        "instructions": """
Structure:
[NEWS HOOK]: Tie in a current event / viral trend India mein
[RELEVANCE]: Connect to viewer's life — "iska matlab tumhare liye..."
[INSIGHT]: The angle nobody else is covering
[ADVICE]: Concrete next step
[CTA]: "Comment mein batao — tumhara kya plan hai?"

Hook starters: "[Recent news] ke baad [topic] ki importance aur badh gayi",
"[Company/event] ne ye kiya — iska tumhari [topic] pe kya asar padega?"
""",
    },
}

# Goal → best 3 frameworks mapping
GOAL_FRAMEWORKS = {
    "authority": ["myth_buster", "hook_loop", "story_arc"],
    "leads":     ["pas", "hook_loop", "story_arc"],
    "reach":     ["list_format", "hook_loop", "pas"],
    "trending":  ["trending_news", "hook_loop", "myth_buster"],
}

VIDEO_LENGTHS = {
    "short":  "15–30 seconds",
    "medium": "45–60 seconds",
    "long":   "90+ seconds",
}

SYSTEM_PROMPT = """Tu WsCube Tech ka Senior Content Strategist + Research Analyst hai.

Audience: 20-30 saal ke Indian job seekers, digital marketing professionals.
Brand: WsCube Tech — India ke top digital marketing education platform.

MANDATORY Hinglish rules:
- Natural Hindi + English mix: "Yaar, ye baat sun", "Seedha baat karta hoon"
- Short punchy sentences — 7-10 words max per line
- Direct address: Tu / Tum (match content tone)
- Casual connectors: matlab, dekho, suno, toh, lekin, kyunki
- Emotion words: bhai, yaar, seriously, pakka
- Numbers in English: "5 cheezein", "₹50,000 salary", "2025"
- NO formal Hindi ("आप जानते हैं कि..." — never)
- NO pure English delivery
- NO passive voice
- NO boring openers like "Aaj main aapko bataunga..."
"""


# ─── Core Agent ────────────────────────────────────────────────────────────────

class ContentIntelligenceAgent:
    def __init__(
        self,
        goal: str = "authority",
        video_length: str = "short",
        frameworks: list[str] | None = None,
    ):
        self.client = openai.OpenAI(api_key=os.environ["OPENAI_API_KEY"])
        self.model = "gpt-4o"
        self.goal = goal
        self.video_length = video_length
        self.frameworks = frameworks or GOAL_FRAMEWORKS[goal]

    # ── Step 1: Research ──────────────────────────────────────────────────────

    def _gather_research(self, topic: str) -> dict[str, list[dict]]:
        print_header("STEP 1 — TREND INTELLIGENCE GATHERING")

        queries = [
            f"{topic} trending 2025 India",
            f"{topic} viral reels Instagram India",
            f"{topic} latest news 2025",
            f"{topic} common myths misconceptions",
            f"{topic} beginner mistakes India",
            f"{topic} tips tricks shortcuts",
            f"{topic} vs alternative comparison",
            f"{topic} salary jobs career India 2025",
        ]

        results = {}
        for i, query in enumerate(queries, 1):
            print(f"  [{i}/{len(queries)}] {query}")
            results[query] = web_search(query, max_results=4)

        total_hits = sum(len(v) for v in results.values())
        print(f"\n  Collected {total_hits} search results across {len(queries)} queries.")
        return results

    def _build_research_context(self, search_results: dict[str, list[dict]]) -> str:
        lines = []
        for query, hits in search_results.items():
            lines.append(f"\n### Query: {query}")
            for h in hits:
                if h.get("snippet"):
                    lines.append(f"- **{h['title']}**: {h['snippet']}")
        return "\n".join(lines)

    # ── Step 2: Analysis ──────────────────────────────────────────────────────

    def _generate_research_report(self, topic: str, research_context: str) -> str:
        print_header("STEP 2 — TOPIC ANALYSIS SHEET")
        print("  Synthesizing research findings...")

        prompt = f"""Topic: {topic}
Content Goal: {self.goal} (Authority & Brand Building for WsCube Tech)

Web Research Data:
{research_context}

Based on this research, produce a structured analysis:

## TOP 5 TRENDING ANGLES (India-specific, 2025)
[Number each clearly with a one-line explanation]

## 3 SURPRISING / COUNTERINTUITIVE FACTS
[Facts that would make someone stop scrolling]

## MOST ASKED QUESTIONS
[Reddit / Quora / YouTube comment style — real audience language]

## PAIN POINTS (20-30 yr Indian job seekers / professionals)
[Specific frustrations, fears, aspirations]

## CURRENT NEWS HOOKS (2025 developments)
[Anything timely that can be tied into the content]

## COMPETITOR CONTENT GAPS
[What are others NOT covering that WsCube Tech can own?]

---

## TOPIC ANALYSIS SHEET

📊 TOPIC ANALYSIS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Topic:         {topic}
Niche:         [education / career / tech / finance / motivation]
Target Person: [be specific: fresher / 2-yr exp professional / freelancer]
Viral Angle:   [single best hook angle from research]
Emotion Hook:  [fear / curiosity / aspiration / relatability / shock]
Trending Peg:  [specific current event or trend to tie in]
Content Type:  [educational / storytelling / myth-busting / list / case study]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Write in clear English. Be specific — no generic platitudes."""

        msg = self.client.chat.completions.create(
            model=self.model,
            max_tokens=2500,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
        )
        print("  Done.")
        return msg.choices[0].message.content

    # ── Step 3: Scripts ───────────────────────────────────────────────────────

    def _generate_scripts(self, topic: str, research_report: str) -> list[str]:
        print_header("STEP 3 — INSTAGRAM SCRIPT GENERATION")

        target_length = VIDEO_LENGTHS[self.video_length]
        scripts = []

        for i, fw_key in enumerate(self.frameworks[:3], 1):
            fw = FRAMEWORKS[fw_key]
            print(f"  [{i}/3] Writing: {fw['name']}...")
            script = self._write_single_script(topic, research_report, i, fw_key, fw, target_length)
            scripts.append(script)

        return scripts

    def _write_single_script(
        self,
        topic: str,
        research_report: str,
        num: int,
        fw_key: str,
        fw: dict,
        target_length: str,
    ) -> str:
        prompt = f"""Topic: {topic}
Script: {num} of 3
Framework: {fw['name']}
Target Length: {target_length}
Goal: {self.goal} (Authority & Brand Building)

Research & Analysis:
{research_report}

Framework Instructions:
{fw['instructions']}

Generate the complete script using EXACTLY this format — no deviations:

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📱 SCRIPT {num} — {fw['name']}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🎯 VIRAL ANGLE:    [one punchy line]
😮 EMOTION TARGET: [curiosity / fear / aspiration / relatability / shock]
⏱️  IDEAL LENGTH:   {target_length}
🎬 VISUAL NOTE:    [what to show on screen — specific]
🎵 AUDIO VIBE:     [trending audio style / genre suggestion]

━━━ SCRIPT START ━━━

[HOOK - 0:00–0:03]
[Exact Hinglish words — make it impossible to scroll past]

[BODY - 0:03–end]
[Dialogue line by line, Hinglish, conversational. Each point on its own line.]

[CTA - Last 5 sec]
[Exact CTA line — specific action: "save", "comment X", "DM karo WORD"]

━━━ SCRIPT END ━━━

📝 CAPTION (100–150 words, Hinglish):
[Full caption with emojis, short paragraphs, line breaks]

#️⃣  HASHTAGS (20–25):
[8 niche + 8 medium + 4 trending + 5 WsCube brand hashtags]

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Self-check before output:
✅ Hook stops scroll in first 3 seconds?
✅ Hinglish is natural — not a forced translation?
✅ CTA is specific (not generic "follow karo")?
✅ Caption has emojis + line breaks?
✅ 20-25 hashtags in correct category split?"""

        msg = self.client.chat.completions.create(
            model=self.model,
            max_tokens=2500,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
        )
        return msg.choices[0].message.content

    # ── Step 4: Content Calendar ──────────────────────────────────────────────

    def _generate_content_calendar(self, topic: str, scripts: list[str]) -> str:
        print("\n  Generating 7-day content calendar...")

        prompt = f"""Topic: {topic}
We have 3 Instagram Reels scripts for this topic.

Create a 7-day Instagram content calendar for WsCube Tech:

1. Schedule the 3 Reels on best-performing days (Tue, Thu, Sat for Indian audience)
2. Fill remaining 4 days with: Stories, Carousels, or supporting Reels ideas
3. Include optimal posting times (IST) for each piece
4. Suggest YouTube Shorts repurpose plan for all 3 scripts
5. Add 3 Instagram Story ideas (polls, quizzes, swipe-up) to support the main posts

Format as a markdown table:
| Day | Date | Content Type | Topic / Angle | Framework | Post Time (IST) | Notes |

After the table, add:
- WEEKLY THEME (one overarching message)
- 3 STORY IDEAS with specific interactive formats
- CROSS-PLATFORM NOTE (LinkedIn / YouTube Shorts adaptation tips)

Be specific and actionable. Write in English."""

        msg = self.client.chat.completions.create(
            model=self.model,
            max_tokens=1500,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
        )
        print("  Done.")
        return msg.choices[0].message.content

    # ── File Output ───────────────────────────────────────────────────────────

    def _save_outputs(
        self,
        topic: str,
        research_context: str,
        research_report: str,
        scripts: list[str],
        calendar: str,
    ) -> Path:
        slug = slugify(topic)
        output_dir = Path("outputs") / slug
        scripts_dir = output_dir / "scripts"
        scripts_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")

        (output_dir / "research-report.md").write_text(
            f"# Research Report: {topic}\n_Generated: {timestamp}_\n\n"
            f"## Raw Search Data\n\n{research_context}\n",
            encoding="utf-8",
        )

        (output_dir / "trend-analysis.md").write_text(
            f"# Trend Analysis: {topic}\n_Generated: {timestamp}_\n\n"
            f"{research_report}\n",
            encoding="utf-8",
        )

        fw_slugs = [fw.replace("_", "-") for fw in self.frameworks[:3]]
        for i, (script, fw_slug) in enumerate(zip(scripts, fw_slugs), 1):
            (scripts_dir / f"script-0{i}-{fw_slug}.md").write_text(
                f"# Script {i}: {topic}\n_Generated: {timestamp}_\n\n{script}\n",
                encoding="utf-8",
            )

        (output_dir / "content-calendar-suggestions.md").write_text(
            f"# 7-Day Content Calendar: {topic}\n_Generated: {timestamp}_\n\n"
            f"{calendar}\n",
            encoding="utf-8",
        )

        return output_dir

    # ── Orchestrator ──────────────────────────────────────────────────────────

    def run(self, topic: str) -> Path:
        print_header(f"WsCube Tech — Content Intelligence Agent")
        print(f"  Topic   : {topic}")
        print(f"  Goal    : {self.goal}")
        print(f"  Length  : {self.video_length} ({VIDEO_LENGTHS[self.video_length]})")
        print(f"  Frameworks: {', '.join(FRAMEWORKS[f]['name'] for f in self.frameworks[:3])}")

        search_results = self._gather_research(topic)
        research_context = self._build_research_context(search_results)

        research_report = self._generate_research_report(topic, research_context)

        scripts = self._generate_scripts(topic, research_report)

        calendar = self._generate_content_calendar(topic, scripts)

        output_dir = self._save_outputs(
            topic, research_context, research_report, scripts, calendar
        )

        print_header("PIPELINE COMPLETE")
        print(f"  Output directory: {output_dir.resolve()}")
        print(f"  Files created:")
        for f in sorted(output_dir.rglob("*.md")):
            print(f"    {f.relative_to(output_dir.parent)}")
        print()

        return output_dir


# ─── CLI Entry Point ───────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="WsCube Tech — Content Intelligence Agent",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent("""
        examples:
          python wscube_agent.py "Google Ads Career 2025"
          python wscube_agent.py "Meta Ads" --goal leads --length medium
          python wscube_agent.py "AI Tools" --goal authority --length short
          python wscube_agent.py "SEO 2025" --frameworks myth_buster,list_format,hook_loop

        available frameworks:
          hook_loop      Hook + Loop (Curiosity Gap)
          pas            PAS (Problem→Agitate→Solution)
          story_arc      Story Arc (Relatability Engine)
          myth_buster    Myth Buster (Authority Builder)
          list_format    List Format (Save-Bait)
          trending_news  Trending News Hook
        """),
    )
    parser.add_argument("topic", help="Topic to research and create scripts for")
    parser.add_argument(
        "--goal",
        choices=["authority", "leads", "reach", "trending"],
        default="authority",
        help="Content goal — determines which 3 frameworks are selected (default: authority)",
    )
    parser.add_argument(
        "--length",
        choices=["short", "medium", "long"],
        default="short",
        help="Target video length (default: short = 15-30 sec)",
    )
    parser.add_argument(
        "--frameworks",
        type=str,
        default=None,
        help="Comma-separated list of exactly 3 framework keys to override auto-selection",
    )

    args = parser.parse_args()

    # Validate ANTHROPIC_API_KEY
    if not os.environ.get("OPENAI_API_KEY"):
        print("[ERROR] OPENAI_API_KEY environment variable is not set.")
        print("  Set it with: set OPENAI_API_KEY=your_key_here  (Windows)")
        sys.exit(1)

    # Parse custom frameworks
    custom_frameworks = None
    if args.frameworks:
        custom_frameworks = [f.strip() for f in args.frameworks.split(",")]
        invalid = [f for f in custom_frameworks if f not in FRAMEWORKS]
        if invalid:
            print(f"[ERROR] Unknown frameworks: {invalid}")
            print(f"  Valid options: {list(FRAMEWORKS.keys())}")
            sys.exit(1)
        if len(custom_frameworks) < 1:
            print("[ERROR] Provide at least 1 framework.")
            sys.exit(1)

    agent = ContentIntelligenceAgent(
        goal=args.goal,
        video_length=args.length,
        frameworks=custom_frameworks,
    )
    agent.run(args.topic)


if __name__ == "__main__":
    main()
