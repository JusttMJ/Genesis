# Instagram comment-to-DM automations (FewChat)

FewChat sends a DM when someone comments a keyword on a Reel. Set up on the user's own computer (see "How to set it up" below). In the FewChat console: Automation → New Automation → template **Comment keyword → DM link** → pick the Reel, the keyword and the link → Publish.

Instagram only: TikTok has no comment-to-DM. On TikTok, the comment word is answered with a reply video instead.

## Automations ready to paste

### CODE: the free 4-week coding plan (Script 11)

- **Reel:** "You're learning to code the wrong way"
- **Keyword:** CODE
- **Public reply to the comment:** Sent 📩 check your DMs
- **DM:**

  Here's your free 4-week starter plan 🎮 15 minutes a day:
  Week 1: SQLBolt, short SQL lessons → https://sqlbolt.com
  Week 2: solve a murder with SQL → https://mystery.knightlab.com
  Week 3: Python like a game → https://www.codedex.io
  Week 4: code your character through levels → https://codecombat.com
  All four are free to start. Tell me which one you finish first 👀

- **Follow-up after 24 hours if the link isn't opened** (only on Workers Paid; skip it on the free plan): Did you start Week 1 yet? SQLBolt lesson 1 takes 5 minutes 👉🏾 https://sqlbolt.com

All four sites loaded on 13 Dec 2026. Codédex and CodeCombat have paid extras, so the DM says "free to start".

### DEGREE: Degrees Explained (Days 3+)

- **Reels:** every Degrees Explained episode
- **Keyword:** DEGREE
- **Public reply to the comment:** Sent 📩
- **DM:**

  Which degree should I explain next? Reply with the name and I'll add it to the list 🎓
  Catch up on the series on my page: Day 1 BCom Information Systems, Day 2 Computer Science, Day 3 BCom Accounting.
  Follow so you don't miss the next one 👉🏾 @mulanga__mj

- The replies are the list for future episodes (Days 8–10 come from them).

### Later (not ready yet)

- **TEST** (Jobmas online assessments): needs a set of free practice tests checked by hand before a link goes in a DM.
- **LIST** (Poverty Study List 2027, 10 Jan): the best keyword of all; the DM carries the list itself.

## How to set it up (about 45 minutes, on a computer)

Needs: Node.js (nodejs.org, the LTS button), an Instagram professional account, a Facebook account, and a second Instagram account to test with.

**Running free (the user's choice, 16 Dec 2026):** on Cloudflare's free plan the instant comment → DM still works. What stops working: follow-up DMs, delays over 15 seconds, retries, broadcasts and the missed-message sync. A very busy post can also hit the free database limit, which pauses everything until midnight UTC (02:00 in South Africa). Upgrade to Workers Paid ($5 a month) when a post goes big. ManyChat's free plan is no alternative: 25 active contacts a month.

1. Open Claude Code on the computer (the Claude desktop app, Code tab) in a new empty folder.
2. Type: "Clone https://github.com/jasonc00person/fewchat and set this up." The repository has its own step-by-step runbook (SETUP.md) written for Claude.
3. With Claude in Chrome connected, Claude does Meta's dashboard clicks. The user does only the logins, the Cloudflare Allow, the codes Meta sends, and pastes the App secret into the `.env` file.
4. Test from the second account: a DM, then comment CODE on the Reel.
5. Paste the automations above.
