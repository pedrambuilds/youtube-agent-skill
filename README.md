# YouTube agent skill for Claude

Twelve Claude skills that run your YouTube channel with you. Ask it for a
video and it writes the entire script, gives you ten titles using thirty
proven formulas, and makes three thumbnails to test. It also turns every long
video into five Shorts, replies to all your comments, and writes your
description with chapters, so more people find you in search.

Free. No sign-up, no API key. **Nothing goes on YouTube until you say yes:**
the skills write, cut and read; you upload, and replies go up only when you
approve them.

## Install in 30 seconds

1. Open the **Claude desktop app**, choose **Code** and pick any folder.
   (The Code tab needs Claude Pro or higher.)
2. Paste in this link and say **install this skill**:

   ```
   https://github.com/pedrambuilds/youtube-agent-skill
   install this skill
   ```

3. Start a new Code chat and type `/yt-script` with your next video idea.

It has to be the **Code** tab: pasting the link into a normal chat installs
nothing.

### The trick: connect Google Chrome

In Claude, go to **Customize, then Connectors**, and connect to **Google
Chrome** (the Claude in Chrome extension), signed in to your YouTube. Then
say:

> Open my YouTube Studio, find the exact second people stop watching my
> videos, figure out why they left, and fix it in my next script.

Claude goes through your videos' audience retention in Studio, finds the
exact moment viewers click away, reads what you said right then, and writes
the fix into `~/.claude/youtube/retention-notes.md`. `/yt-script` reads that
file before every script. It only reads Studio: it never changes, uploads or
deletes anything, and it never asks for your password.

### Your voice

The first time, give it two or three scripts or transcripts of your own
videos. It saves your voice to `~/.claude/youtube/voice.md` and your channel
to `~/.claude/youtube/channel.md`, and every skill writes like you.

### For Claude: what "install this skill" means

Copy the twelve `skills/yt-*` folders into `~/.claude/skills/`. On a Mac,
Linux, or Windows with Git Bash:

```bash
mkdir -p ~/.claude/skills && d="$(mktemp -d)" && curl -fsSL https://github.com/pedrambuilds/youtube-agent-skill/archive/refs/heads/main.tar.gz | tar -xz -C "$d" && cp -R "$d"/youtube-agent-skill-main/skills/yt-* ~/.claude/skills/ && rm -rf "$d" && ls -d ~/.claude/skills/yt-*
```

That lists twelve folders. Then tell the user the skills show up in a
**new** Code chat, that the scripts need Python 3 (`python3 --version`), that
`/yt-thumb` and `/yt-shorts` need ffmpeg (`ffmpeg -version`; Mac: `brew
install ffmpeg`, Windows: `winget install ffmpeg`), and that `/yt-retention`,
`/yt-reply`, `/yt-stats` and `/yt-plan` need Google Chrome connected under
Customize, then Connectors.

To remove everything: `rm -rf ~/.claude/skills/yt-* ~/.claude/youtube`

**As a plugin**, inside Claude Code:

```
/plugin install youtube-agent --marketplace pedrambuilds/youtube-agent-skill
```

On an older Claude Code: `/plugin marketplace add
pedrambuilds/youtube-agent-skill`, then `/plugin install
youtube-agent@youtube-agent-skill`.

## The twelve

| skill | command | what it does |
| --- | --- | --- |
| Script | `/yt-script` | The entire script in your voice, with timestamps. Reads your retention notes first. |
| Hook | `/yt-hook` | Three openings for the first fifteen seconds, and what's on screen in the first second. |
| Title | `/yt-title` | Ten titles from [thirty proven formulas](skills/yt-title/titles.json), checked the way a phone shows them. |
| Thumbnail | `/yt-thumb` | Three thumbnails to test, made from your own video's sharpest frames. 1280x720, under 2 MB. |
| Shorts | `/yt-shorts` | Five Shorts from every long video: vertical, captions burned in. |
| SEO | `/yt-seo` | Your description with chapters, tags and hashtags, checked against YouTube's rules. |
| Reply | `/yt-reply` | Replies to all your comments in Studio, in your voice. Posts only on your yes. |
| Retention | `/yt-retention` | **The trick.** Finds the exact second people stop watching, and why. |
| Ideas | `/yt-ideas` | Video ideas from what's beating its own channel's numbers in your niche. |
| Stats | `/yt-stats` | Your week in Studio: what moved, what to repeat, what to stop. |
| Plan | `/yt-plan` | Your upload week, timed to when your viewers are on YouTube. |
| Humanizer | `/yt-human` | Takes the AI tells out of anything it writes. |
| Korean channel | `/yt-ko` | Korean-channel mode for the other skills: 25 Korean title formulas, a title check by phone width (Hangul counts double), and a check for Korean AI tells (translationese, stock phrases, repeated endings). |

## Try a script

Every script is plain Python 3 with no installs; it runs on your machine
and sends nothing anywhere. From a copy of this repo, on the sample files in
`examples/`:

```bash
python3 skills/yt-title/titlecheck.py check examples/titles.txt
python3 skills/yt-seo/seocheck.py description examples/description.txt --length 12:48
python3 skills/yt-retention/retention.py drops examples/curve.txt --srt examples/transcript.srt
python3 skills/yt-ideas/outliers.py examples/videos.tsv --top 5
```

```
1. 0:38 to 0:50: 70% to 55% (-15 points, 18.8x the usual slide)
   said: "But before we get into it, a quick story about me and how this
   channel started. Back in 2019 I bought my first camera."
```

That drop is a long intro. The fix goes in your retention notes, and the
next script starts on the first step.

## What it won't do

- **Post for you.** Every skill ends with something to paste or upload, and
  a yes. Replies go up only after you approve them.
- **Make things up.** No invented numbers or results go out under your name.

## License

MIT. See [LICENSE](LICENSE).
