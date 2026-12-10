"""Posting schedule, 10 Dec 2026 to 31 Jan 2027 (South African time).

Run `python3 social/plan/schedule.py` to rebuild calendar.md and tracker.csv from these lists.
The same schedule is in the user's Google Calendar ("📱 POST 5–6pm · ..." events).

Rules (decided with the user on 10 Dec 2026):
- One TikTok a day, posted between 17:00 and 18:00. Instagram Reels gets the same video within the hour.
- Long YouTube uploads go out at 15:00 on Sundays, so they never clash with the TikTok.
- Ideas that don't fit go to BACKLOG. Use them to replace a weak idea or fill a gap.

Pillars: CAREER (Jobmas / grad to hired), VARSITY (first year, res, NSFAS, results),
STUDY (study list, study tips), YOU (story, life, comedy).
"""

import csv
import os

POST_TIME = "17:00-18:00"

# (date, pillar, title, hook, notes). "Script NN" means the script is in scripts.md.
POSTS = [
    # ---- Jobmas until Christmas Eve, with matric/varsity videos on the days in between ----
    ("2026-12-10", "CAREER", "Jobmas Day 6: Your LinkedIn is invisible", "Recruiters searched for you today. You didn't show up.", "Script 01"),
    ("2026-12-11", "CAREER", "Jobmas Day 7: 'Tell me about yourself' in 45 seconds", "Most people fail the interview in the first question.", "Script 02"),
    ("2026-12-12", "CAREER", "Jobmas Day 8: Where internships actually get posted", "The internship you're waiting for was posted 3 weeks ago.", "Script 03"),
    ("2026-12-13", "VARSITY", "Matric results in 30 days: do these 3 things now", "Matric results come out in 30 days. Most of you are not ready.", "Script 04. Sunday"),
    ("2026-12-14", "CAREER", "Jobmas Day 9: What's inside online assessments", "You passed the CV. Now a test decides if a human ever sees you.", "Script 05"),
    ("2026-12-15", "CAREER", "Jobmas Day 10: Stop saying 'I'm a perfectionist'", "'What's your biggest weakness?' and you said perfectionist. Eish.", "Script 06"),
    ("2026-12-16", "CAREER", "Jobmas Day 11: Video interviews: you're looking at the wrong thing", "In a video interview, you're looking at the wrong thing.", "Script 07. Public holiday"),
    ("2026-12-17", "STUDY", "Should the Poverty Study List come back for 2027?", "I need a vote. This decides January.", "Script 08. Pin a comment asking for votes"),
    ("2026-12-18", "CAREER", "Jobmas Day 12: The follow-up email that gets replies", "You did the interview. Then silence. That's on you.", "Script 09"),
    ("2026-12-19", "CAREER", "Jobmas Day 13: Tech grads, your GitHub is your CV", "In tech, they don't read your CV first. They open your GitHub.", "Script 10. Callback to the 31k tech video"),
    ("2026-12-20", "VARSITY", "APS score explained in 60 seconds", "Your APS decides your degree. Do you even know yours?", "Sunday"),
    ("2026-12-21", "CAREER", "Jobmas Day 14: 'What are your salary expectations?'", "Say a number too low and you lose money. Too high, you lose the job.", ""),
    ("2026-12-22", "VARSITY", "How late applications work (and how to find them)", "Didn't apply in time? It's not over yet.", ""),
    ("2026-12-23", "CAREER", "Jobmas Day 15: Your January job-hunt plan (save this)", "January is when the hiring starts. Here's your plan.", "Checklist card, built to be saved"),
    ("2026-12-24", "CAREER", "Jobmas Day 16 finale: every tip in 90 seconds", "16 days of Jobmas in 90 seconds.", "Tease the Poverty Study List 2027"),
    # ---- Festive week: pre-results content ----
    ("2026-12-25", "YOU", "Christmas at home", "Christmas in Venda hits different.", "Short and personal. Film on the day"),
    ("2026-12-26", "YOU", "My 2026 in 60 seconds", "This year I graduated, moved provinces and won a hackathon.", "Story with open loops"),
    ("2026-12-27", "VARSITY", "Bachelor vs diploma vs higher certificate pass", "Your matric certificate says 'pass'. But which one?", "Sunday"),
    ("2026-12-28", "VARSITY", "Didn't pass, or missed the pass you needed? All your options", "Your results aren't out yet. But just in case, here's plan B.", ""),
    ("2026-12-29", "VARSITY", "Remark vs recheck vs viewing your script", "If your mark looks wrong, you have three options.", ""),
    ("2026-12-30", "VARSITY", "Choosing a degree: the question nobody asks", "Everyone asks what you want to study. Wrong question.", ""),
    ("2026-12-31", "STUDY", "Student new year resolutions that actually work", "Your 2026 resolutions failed. Here's why.", ""),
    ("2027-01-01", "STUDY", "Poverty Study List 2027 drops in 10 days", "The Poverty Study List 2027 is coming. Tell me what goes on it.", "Teaser: collect comments"),
    ("2027-01-02", "VARSITY", "Results anxiety: watch this before 12 January", "If your stomach drops every time someone says 'results'...", ""),
    # ---- January: back-to-varsity season (Jan 2026 was your best month: 5.3M views) ----
    ("2027-01-03", "VARSITY", "How to survive varsity: 2027 first-year guide (Part 1)", "A guide for first years, from someone who survived.", "Remake of 3 Jan 2026 (922k). Sunday"),
    ("2027-01-04", "VARSITY", "What to pack for res 2027", "Don't pack for res until you've seen this.", "Remake of the 298k video"),
    ("2027-01-05", "VARSITY", "NSFAS status meanings 2027 explained", "Your NSFAS status says something weird. Here's what it means.", "Remake of the 297k video. Check the status names on the NSFAS portal first"),
    ("2027-01-06", "VARSITY", "Things I wish they told me before university", "Nobody told me this before first year.", "Remake of the 347k video"),
    ("2027-01-07", "STUDY", "Study tips to get distinctions this year", "Distinctions aren't luck. They're a system.", "Remake of the 306k video"),
    ("2027-01-08", "YOU", "Varsity rich kids vs poverty kids", "Rich kid first day vs poverty kid first day.", "Comedy, remake of the 292k format"),
    ("2027-01-09", "VARSITY", "How to survive varsity (Part 2)", "Part 1 was the basics. Part 2 is what they don't tell you.", ""),
    ("2027-01-10", "STUDY", "POVERTY STUDY LIST 2027: Vol. 1", "The Poverty Study List is back.", "Franchise drop. Sunday"),
    ("2027-01-11", "VARSITY", "Results tomorrow: how to get yours + watch this first", "Results come out tomorrow. Here's how to get yours.", "Confirm the release time and channels on education.gov.za"),
    ("2027-01-12", "VARSITY", "RESULTS DAY: do this in the next 24 hours", "Got your results? Don't celebrate yet. Do this.", "Biggest day of the season. Film in the morning, post 5-6pm"),
    ("2027-01-13", "VARSITY", "Didn't get what you wanted? 4 options", "Your results aren't what you wanted. You have 4 options.", ""),
    ("2027-01-14", "VARSITY", "How to read your results statement", "Your results statement has codes. Here's what they mean.", ""),
    ("2027-01-15", "VARSITY", "Late applications: how to find open spaces", "Universities still have space. You just don't know where.", ""),
    ("2027-01-16", "VARSITY", "Remarking: is it worth it?", "Thinking of a remark? Watch this first.", "Check the remark deadline and fee on education.gov.za"),
    ("2027-01-17", "STUDY", "How she got 14 distinctions (collab)", "She got 14 distinctions. I asked her how.", "Collab, remake of the 432k format. Book the guest early. Sunday"),
    ("2027-01-18", "STUDY", "Poverty Study List 2027: Vol. 2", "Vol. 1 broke the internet. Vol. 2.", ""),
    ("2027-01-19", "VARSITY", "What registration day really looks like", "Registration day is chaos. Here's how to survive it.", ""),
    ("2027-01-20", "VARSITY", "First-year budget on R2000", "R2000 for the month. Let's make it work.", "Remake of the R2000 video"),
    ("2027-01-21", "VARSITY", "Moving into res: first-night survival", "Your first night in res. Here's what to do.", ""),
    ("2027-01-22", "STUDY", "5 apps every student needs in 2027", "These 5 apps did more for me than some lecturers.", ""),
    ("2027-01-23", "VARSITY", "First-year mistakes I made", "I made these mistakes so you don't have to.", ""),
    ("2027-01-24", "STUDY", "Poverty Study List 2027: Vol. 3", "Vol. 3. You asked for it.", "Sunday"),
    ("2027-01-25", "STUDY", "How to email a lecturer (template)", "'Hey sir' is not how you email a lecturer.", "Built to be saved"),
    ("2027-01-26", "VARSITY", "How to make friends in the first weeks", "Week one decides who your friends are for 3 years.", ""),
    ("2027-01-27", "VARSITY", "Roommate rules (save this)", "Your roommate can make or break your year.", ""),
    ("2027-01-28", "STUDY", "A study timetable that actually works", "Your timetable fails by week 2. Here's why.", ""),
    ("2027-01-29", "VARSITY", "Book allowance: spend it wisely", "Your book allowance is not a shopping budget.", "Remake of the 589k video"),
    ("2027-01-30", "YOU", "Week 1 chronicles: first years are something else", "First years in week 1, a documentary.", "Comedy"),
    ("2027-01-31", "STUDY", "Poverty Study List 2027: Vol. 4", "Vol. 4. The last one this month.", "Sunday"),
]

# Long YouTube uploads (Sundays 15:00): built from the best TikToks of the weeks before.
YOUTUBE = [
    ("2026-12-20", "15:00", "Jobmas: the complete graduate job-hunt guide 2027 (CV, LinkedIn, interviews)"),
    ("2027-01-03", "15:00", "The ultimate first-year guide 2027 (South Africa)"),
    ("2027-01-10", "15:00", "NSFAS status 2027 explained: what every status means"),
    ("2027-01-17", "15:00", "Matric results 2027: all your options (remark, rewrite, late applications, TVET)"),
    ("2027-01-24", "15:00", "Surviving on R2000 a month: first-year budget 2027"),
    ("2027-01-31", "15:00", "How to get distinctions in first year (my system)"),
]

# Filming days: batch-film the posts for the dates listed.
FILMING = [
    ("2026-12-10", "12:00", "14:00", "Scripts 01-03 (posts 10-12 Dec). Send Script 01's clips by 14:30 for today's post"),
    ("2026-12-12", "09:00", "13:00", "Scripts 04-10 (posts 13-19 Dec)"),
    ("2026-12-17", "09:00", "13:00", "Posts 20-27 Dec (APS, salary, late applications, January plan, Jobmas finale, 2026 in 60s, pass types)"),
    ("2026-12-23", "09:00", "13:00", "Posts 28 Dec-2 Jan (results options, remarks, choosing a degree, resolutions, study list teaser, results anxiety)"),
    ("2026-12-28", "09:00", "14:00", "January bank part 1: posts 3-9 Jan"),
    ("2026-12-30", "09:00", "14:00", "January bank part 2: posts 10-18 Jan, incl. Poverty Study List Vol. 1-2"),
    ("2027-01-14", "09:00", "13:00", "Late January: posts 19-31 Jan"),
]

# Ideas dropped from the calendar when it moved to one post a day. Swap one in when an idea
# feels weak, or when a topic is trending. (pillar, title, hook)
BACKLOG = [
    ("CAREER", "Rejected? Do this within 24 hours", "The rejection email is not the end. It's a door."),
    ("CAREER", "No reply after 2 weeks? The polite nudge", "Two weeks, no reply. Do you wait or do you nudge?"),
    ("CAREER", "Your first 90 days at a new job", "Getting the job is level one. Here's level two."),
    ("CAREER", "Grad programme vs internship vs learnership", "Three words everyone mixes up, and it's costing you."),
    ("CAREER", "Student side hustles that actually pay", "You're broke in varsity. Fix that."),
    ("CAREER", "Societies: which to join and why they matter for your CV", "The society you join in first year shows up on your CV."),
    ("VARSITY", "Calculate your APS in 60 seconds", "Grab your report. Let's calculate your APS."),
    ("VARSITY", "Res vs private accommodation: the honest truth", "Res or a private place? I've done both."),
    ("VARSITY", "A gap year isn't failure", "If you're not starting varsity this year, listen."),
    ("VARSITY", "TVET or university: which is right for you?", "Everyone says university. But is it right for you?"),
    ("VARSITY", "Results in 2 days: the night-before plan", "In 48 hours you'll know your results. Do this first."),
    ("VARSITY", "Whatever your results say tomorrow, watch this", "Tomorrow a number tries to tell you who you are."),
    ("VARSITY", "Got a bachelor pass? Your next step", "Bachelor pass. Now what?"),
    ("VARSITY", "How I'd upgrade my matric results", "Bad results aren't a life sentence."),
    ("VARSITY", "Things they don't tell you about varsity: money", "Varsity is expensive in ways nobody warns you about."),
    ("VARSITY", "NSFAS said no? What to do next", "NSFAS rejected you. It's not over."),
    ("VARSITY", "How to find your people at varsity", "If you feel alone in varsity, watch this."),
    ("VARSITY", "January recap: did you survive?", "January is done. Let's check on you."),
    ("STUDY", "Laptop or iPad for varsity 2027?", "Don't spend your money until you watch this."),
    ("STUDY", "How to get a 75% average", "A 75% average isn't for geniuses."),
    ("STUDY", "How to read your module outline", "Your module outline tells you how to pass. Nobody reads it."),
    ("STUDY", "Your phone is killing your semester", "Check your screen time. I'll wait."),
    ("STUDY", "How to take notes in lectures", "You're writing everything down. That's the problem."),
    ("YOU", "What I'd tell my first-year self", "If I could go back to first year, I'd say three things."),
    ("YOU", "Varsity students home for December be like", "Students home for December: day 1 vs day 14."),
    ("YOU", "Bunking lectures: the truth", "Bunking feels free in week 1. Week 8 is a different story."),
]


def main():
    here = os.path.dirname(os.path.abspath(__file__))

    with open(os.path.join(here, "calendar.md"), "w") as f:
        f.write("# Posting calendar, 10 Dec 2026 to 31 Jan 2027\n\n")
        f.write("One TikTok a day, posted between 17:00 and 18:00 South African time. "
                "Post to TikTok first, then the same video to Instagram Reels within the hour.\n")
        f.write("Long YouTube uploads go out at 15:00 on Sundays. The same schedule is in your Google Calendar.\n")
        f.write("Generated by `schedule.py`; edit that file, not this one.\n")
        month = None
        for date, pillar, title, hook, notes in POSTS:
            if date[:7] != month:
                month = date[:7]
                f.write(f"\n## {'December 2026' if month == '2026-12' else 'January 2027'}\n\n")
                f.write("| Date | Pillar | Video | Hook (first line) | Notes |\n|---|---|---|---|---|\n")
            f.write(f"| {date} | {pillar} | {title} | {hook} | {notes} |\n")
        f.write("\n## Long YouTube uploads\n\n| Date | Time | Video |\n|---|---|---|\n")
        for date, time, title in YOUTUBE:
            f.write(f"| {date} | {time} | {title} |\n")
        f.write("\n## Filming days\n\n| Date | Time | What |\n|---|---|---|\n")
        for date, start, end, what in FILMING:
            f.write(f"| {date} | {start}-{end} | {what} |\n")
        f.write("\n## Backlog\n\nSpare ideas. Swap one in when a planned idea feels weak or a topic is trending.\n\n")
        f.write("| Pillar | Video | Hook (first line) |\n|---|---|---|\n")
        for pillar, title, hook in BACKLOG:
            f.write(f"| {pillar} | {title} | {hook} |\n")

    with open(os.path.join(here, "tracker.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date", "time", "pillar", "video", "posted", "views_24h", "views_7d", "avg_watch_s",
                    "watched_full_pct", "likes", "comments", "shares", "saves", "new_followers", "notes"])
        for date, pillar, title, _, _ in POSTS:
            w.writerow([date, POST_TIME, pillar, title] + [""] * 11)

    print(f"{len(POSTS)} posts, {len(YOUTUBE)} YouTube uploads, {len(FILMING)} filming days, {len(BACKLOG)} backlog ideas")


if __name__ == "__main__":
    main()
