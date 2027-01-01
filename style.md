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
- **Never on the face** (the user's note, Jan 2027): place captions just under the chin, one fixed line per shot, worked out from a face track of the footage (about 1250–1500 px down on 1080×1920). Only a full-frame close-up may put them over the jaw.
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

## Cinematic layer (from a reference reel, Jan 2027)

Studied from a 53-second "best year of my life" recap reel by another creator (`references/ref-a.mp4`, not committed). Take the techniques, never the look wholesale: the glass cards above stay the signature, and this layer adds cinema and sound on top of them.

### What the reference does, second by second

| Time | Picture | Sound |
|---|---|---|
| 0–3 s | Floating photo cards in 3D around the speaker; "2026" in huge glossy blue 3D type; "BEST" behind his head | Soft piano/pad bed under a dry voiceover |
| 3.2 s | "I hit **100K** on Instagram" with a glass follower-count card | Bass impact exactly on "100k" |
| 5–9 s | Glass ticket card ("international"), "collaborated with Apple" logo line | Bed continues, music ducked about 11 dB under the voice |
| 9.6–12.5 s | "But behind all of it" printed onto the desk in perspective | **Music drops out** for the emotional turn |
| 12.8–16 s | "Same room, same timeline": cuts every 0.2 s (desk, timeline, 4AM) | Impact plus a darker pulse starts |
| 18–21 s | Childhood clip with camcorder HUD (PLAY ▶, date) and a white sticker outline | Bed swells in the gap; riser builds |
| 22–27 s | "Situation", "Don't", "**Life** can switch": huge bold words behind the speaker | Riser crests |
| 28–44 s | Travel montage, a cut on every beat or half-beat | **Beat drops on "switch"** (129 BPM), music takes over |
| 45–49 s | 2026 rolls to 2027 like an odometer | Music fades |
| 49.6 s | Big logo and handle end card | Logo hit |

### Rules to take from it

- **Kinetic type with a size hierarchy:** a small light word next to a huge heavy one ("just **Don't**", "when **Life**"), with one accent in the series blue (a gradient or italic). Use it for hero words only, 2–4 times a video. Our cards stay for information.
- **Text behind the subject:** the hero word sits between the footage and a cutout of the speaker, 30–55% covered by the head.
- **Cut on the word and on the beat:** talk sections cut on sentences; montage sections (no talking) cut on every beat, with speed ramps.
- **A music arc, not a loop:** soft bed → drop to near-silence at the turn → riser → beat drop on the payoff line → montage → fade under the end card, then a logo sting.
- **Sound effects, few and exact:** a bass impact on the big number or word, a whoosh on fast card moves or scene changes, a pop on chips and ticks, one riser into one impact per video.
- **Persistent handle watermark:** a small, low-opacity @mulanga_mj in a top corner for the whole video.
- **Texture for old or throwback footage:** camcorder HUD plus a white sticker outline.

### Sound and mastering targets

Measured from the reference: integrated **−13.9 LUFS**, loudness range **5.9 LU** (a tight, compressed mix). The voice sits **about 11 dB over the music** while talking, and the music comes back up **about 11 dB in the gaps** (ducking). The voice is dry (no room echo), warm (strong 80–300 Hz), with a soft top end, and is compressed (a crest factor of about 17 dB).

Our chain for every video:
1. Voice: high-pass at 80 Hz, noise reduction, de-reverb where the room echoes (bathrooms), a small cut around 300–400 Hz for boxiness, a presence lift around 3–5 kHz, a de-esser, then compression (about 3:1) and a limiter.
2. Music: **the user's own videos keep music about 20 dB under the voice while they talk** (the user's note, Jan 2027: at 11–12 dB it buried the message), with a side-chain, a dip around 1–3 kHz, and a small swell in gaps. One track per video, chosen for that video. Sound effects: few and quiet, punctuation only.
3. Sound effects: 3–6 dB over the bed, the transient one frame after the picture.
4. Master: −14 LUFS integrated, true peak −1 dBTP, loudness range under 7 LU.

The user's raw phone audio measured −27 LUFS with a 14 LU range, so it needs about 13 dB of gain and heavy levelling to match.
