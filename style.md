# My editing style

This style comes from six of the user's own TikToks (Dec 2026): five Jobmas career and student videos and one AXE brand deal. Follow it for every edit unless told otherwise. The newest videos (Jobmas Day 4 onwards, and the student-degree video) are the current look; earlier ones are the starting point.

## Format

- Vertical 9:16, 1080×1920 export, 30 fps, 45–75 seconds.
- Selfie-style talking head filmed on a phone: in the car, at home in the kitchen, or outside against a brick wall. Natural daylight. Mostly one take.
- Light cuts that keep the energy: remove dead air, restarts and long breaths, but keep the personality (laughs, "eh?", asides like drinking water).
- Brand deals are vlog-style: walking selfie shots, city B-roll, product close-ups.

## The signature: frosted-glass info cards

The main look is motion-graphics cards that turn what's being said into on-screen information, like a clean app UI or an iOS widget.

- **The card:** a rounded rectangle (about 28 px radius) with a frosted, semi-transparent grey glass fill, a soft background blur, a faint light border and a soft shadow. It sits near the top (roughly the top 15–25% of the frame, above the face) and is about 85% of the frame width. Sometimes it sits lower, over the chest, when the face is high in the frame.
- **The anatomy of a card:**
  - An eyebrow line: a small dot, then tiny monospace uppercase text with wide letter spacing, in a tint colour (e.g. "• WHO READS YOUR CV FIRST?", "• DON'T GRADUATE IN RECORD TIME").
  - An app-style icon chip on the left: a rounded square in a solid colour (pink, blue, purple, orange, green) with a white glyph.
  - A headline in bold white sans-serif (Inter or SF Pro style).
  - An accent phrase in italic serif (Playfair or Instrument Serif style), often in a colour: "You can't make *CVs*", "*Jobmas.*", "*Dog-eat-dog.*", "*overachieve.*", "It's *okay.*".
- **The card builds as you talk:** the card stays and grows. Lines type on or pop in word by word, and new rows are added as each point is made.
  - Checklists with green ✓ and red ✗ badges (Applying ✓ / Getting hired ✓ / You still sitting down ✗).
  - Pill tags in rows (Headings · Structure · Layout).
  - Big stat numbers in blue with a small label underneath (40% of students / 50% four-year degrees).
  - Progress bars that fill (Morning → Midday → 17:57, "100% ✓"; Productivity vs Partying).
  - Mock UI: an email field typing out "hotboy96@gmail.com" with "Waiting for a response…", a document icon with a scanning highlight, a calendar chip "DEC 2026", a "JAN 2027" date badge.
- **Stamp badges:** a slanted, bold, uppercase sticker that slaps onto the card for punchlines ("SKIPPED.", "THEY CHECK.", "DO PROJECTS.", "EH?"). Red or navy fill, white text, slight rotation, pop-in with an overshoot.
- **Reaction pops:** repeated red "NO" pills bursting around the head on "no, no, no, no".
- **Location titles** (vlogs): a huge bold uppercase place name (SANDTON, PRETORIA) on a glass card, with a small italic serif subtitle (Johannesburg, Gauteng) and a home-pin icon chip.
- **Product callouts** (brand deals): thin leader lines from the product to small labels (Copper Santal, Sandalwood, 150 ml, 72H protection), and a serif-italic product name.
- **Motion:** quick and smooth. Cards ease in (scale and fade up, about 0.25 s, ease-out) and change in place rather than cutting away. Ticks pop with a small bounce. Numbers count up. Nothing feels janky or slow.

## Captions

Use the current style (the newest videos):

- Bold white sans-serif with a dark outline or shadow, centred, in the lower-middle of the frame (below the face, around 65–70% down). 2–4 words at a time.
- Word-by-word highlight: the key words in a series accent colour. Blue (#4DA3FF-ish) is current; yellow/amber (#FFC83D-ish) was used for the Jobmas car videos. Pick one per video.
- Keep the speaker's own phrasing, slang and repetition ("Ulele", "you're playing, you're playing").

The older look (Jobmas Day 1–2, for reference only) was a small serif caption, sentence case, black text in a white box.

## Hook and structure

- The first second states the topic on a card immediately ("You're in tech. *Want a job?*", "*Nearly half*", "It's not Vlogmas, *Jobmas.*").
- Series branding: "Jobmas Day N" with a small numbered badge and a "JOBMAS · DAY 4" eyebrow.
- Talk straight to the viewer, half lecture and half hype, with call-and-response ("Your what? Your CV.").
- Callouts for points: "Don't No. 1, No. 2…" builds as a checklist card.
- Follow CTA: a glass card showing **@mulanga_mj** with a yellow **Follow** button that animates to a green **✓ Following** (sometimes with "Notify me"). It appears mid-video at a natural CTA, and again at the end with "Tomorrow: *a very powerful video.*"

## Colour palette

| Use | Colour |
|---|---|
| Card glass | grey/white at about 35–55% opacity, with background blur |
| Text | white; muted grey for secondary text |
| Accent / highlight | blue `#4DA3FF` (current), or yellow `#FFC83D` |
| Good / done | green `#34C759` |
| Bad / warning, stamps | red `#E5484D` |
| Icon chips | pink, purple, orange, green and blue, iOS-style |

## How to build it

Use HyperFrames or Remotion for the cards, captions and stamps over the footage. FFmpeg handles cutting and export, and `tools/transcribe.py` provides word timings so each card row and caption lands exactly on the spoken word. Build the cards as reusable components (GlassCard, Eyebrow, IconChip, CheckRow, StatPill, ProgressBar, Stamp, FollowCard) so every video stays consistent.
