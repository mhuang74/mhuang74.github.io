---
title: "Infinite Worship: making jumps feel intentional on slow worship songs"
author: Michael Huang
pubDatetime: 2026-12-30T00:00:00Z
featured: false
draft: false
tags:
  - building
  - infinite-worship
  - music
description: "Lyric-aligned jumps, a preference for staying in the same song section, a Jump-Back Zone, and faster catalog imports for slow worship songs."
---

Making a song loop forever sounds romantic; but if a jump cuts a lyric line in half and the worship mood gets interrupted right there, it's not romantic anymore. [The first version of Infinite Worship](/posts/infinite-worship) kept a song playing by jumping between similar beats, with a lyric-line filter that stopped some jumps from cutting a sentence in half. Slow worship songs still sounded interrupted. The problem wasn't just the timestamp—a jump has to make sense at both ends, and in the section it lands in, not just near a timestamp.

The beat graph and hard cuts are unchanged. This round changed jump selection, the fullscreen lyric view, and how catalog imports get their beat grid. Simply put: we went from "can I jump here?" to "does this feel intentional?"

<!-- more -->

## Both ends of a jump need to line up

The earlier filter was basically checking "is this jump near a lyric boundary? Cool, ship it." Problem: that still left two ways to mess things up:

- The cut drops you in the middle of a prayer sentence
- You land right after a new line started, so you accidentally play the _previous_ line's tail like you forgot what happened

Now automatic jumps have to make sense at **both** ends. Exit near a lyric line boundary? Check. Land just before a new line starts? Also check. If you can't clear both hurdles, the jump just sits there while playback continues normally.

Slow ballads get a wider landing window because a "beat" on a slow worship song is longer than our old rigid window. The exit side stays tight though—we still want cuts that feel immediate. Instrumental stretches (intro, bridge, outro) still jump freely because no words means no word trauma. Songs without lyrics? Same old rules.

There was also a sneaky bug: the analysis trims leading silence, which means beats and lyric timestamps ended up on slightly different timelines. Imagine trying to sync karaoke lyrics to a song running 0.3 seconds ahead. Suddenly every jump is off by half a line. The player now estimates that offset from the audio itself and uses it when aligning jumps. Your worship experience shouldn't require temporal physics.

A suppressed jump is silent—no popup drama. Playback just moves to the next beat. Manual jumps from the fullscreen view ignore these rules because you're in control.

## Prefer the same section, don't require it

Song sections are labels like "Verse 1" or "Chorus" copied from Stream of Worship when you import a song. Uploaded songs don't have these labels and just jump based on sound alone. Verse 1 and Verse 2 count as the same section type, but a pre-chorus is still different from a chorus.

My first attempt was brutally strict: **only jump between sections of the same type.** No Verse to Chorus! No going back! I ran a simulation with a dozen songs and... anticipated jumps dropped by 95%. Five songs stopped jumping altogether.

Turns out we didn't want a remix, we wanted a really rigid MP3 player disguised as one.

The final rule is a **strong preference**, not a wall. Automatic jumps stay lyric-aligned, and lands in the same section (or same-type section) are _much more likely_. But jumps to other sections are still possible. Because life isn't a single verse on loop, and neither is worship.

Takeaway: metadata should whisper "hey, this would be nice," not scream "I WILL NOT ALLOW IT."

## Repeated landings get old

You know when you're stuck in a song loop and suddenly realize "wait, I've heard this exact stretch three times in a row?" That's landing fatigue, and it's real. Our player now tracks it too.

Every time a beat is used as an automatic landing, it gets a little tired. "I just landed here, give me a break!" So it becomes less likely to be picked again. Manual jumps don't add fatigue because you _want_ to hear this part again. And a restart clears the fatigue counter because fresh start, fresh energy.

**Stretch limit:** The player won't let the same stretch of the song repeat too many times in a row before forcing it to land somewhere else. Your brain's sanity is appreciated.

**Hot loop detection:** This watches the last few minutes of actual playback. If too much of that time was spent in a tiny part of the song, the player says "cool story, but I'm shutting down automatic jumps until you take control." Pausing doesn't count toward this timer because silence isn't a loop. The cutoff lasts until you do a manual jump, seek, restart, stop, or the song hits the end crossfade.

These mechanisms handle two different failure modes:

- **Fatigue:** makes loops less likely to form in the first place
- **Stretch limit + hot loop:** cleans up the mess when you still end up in a tiny loop anyway

It's like having a friend who gently nudges you when you've been staring at the same spot for too long.

## Don't let the song run out

The last stretch before the closing crossfade is the Jump-Back Zone. I first called it the End Zone. Inside the zone, the player tries harder to jump, relaxes the lyric and spacing rules, and sends playback only to earlier beats. If it cannot find an earlier place to land, it lets the song reach the normal crossfade.

This is the one place where an automatic jump may skip past a lyric boundary. The zone gives up strict lyric alignment so the remix can stay inside the song instead of ending.

The crossfade itself is the song's ending overlapping back into the start. Its length is adjusted per song so it does not swallow the last good chance to jump back, and it tries to line up with a lyric boundary when it can.

## Put the controls under Advanced

Okay, fine. You want to tweak things. I get it. Some of us live on 45% remix level, others need 80% just to feel human.

**Remix Level** is always visible because it's _The Big Knob_. The other five controls live in the collapsible **Advanced** section. Changes apply live to the playing engine so you can hear the difference immediately. The web player keeps settings for the current session and doesn't persist them across reloads because we're not trying to trap you in your own configuration.

| Control                  | Default | What it changes                                        |
| ------------------------ | ------: | ------------------------------------------------------ |
| Remix Level              |     45% | How often the player tries a normal automatic jump.    |
| Shortest jump            |  2 bars | How far apart the leaving and landing beats must be.   |
| Cross-fade region length |  5 bars | Nominal length of the closing crossfade region.        |
| Jump-Back Zone           |  8 bars | How much of the end is treated as the jump-back zone.  |
| Jump-Back Zone Level     |     90% | How often the player tries to jump while in that zone. |
| Escape Hot Loop After    |   3 min | How much audible playback the hot-loop check looks at. |

Tweak at your own discretion. (Or don't. We won't judge.)

## Sing along mode

Tap the microphone icon labelled **Fullscreen Lyrics** to open the Fullscreen Lyrics & Visualization overlay—the one I call sing-along mode. It only opens while a song is playing.

The ring is built from the song's beats. A moving glow marks the current beat, and a curved arc shows up whenever a jump happens. Beats that keep repeating get bigger and brighter. One lyric line appears at a time, picked from the audio position so it stays right across jumps. The current song section—Chorus, for example—sits above the lyric line; songs without sections show no label. On phones the lyric moves above the ring in portrait and beside it in landscape.

![Fullscreen sing-along mode showing the beat ring, current song section, and active lyric line](/images/infinite-worship-full-screen-mode.png)

Tap a tile on the ring to jump there. Tap the surface to pause or resume, and pause dims the view. Manual jumps ignore the automatic-jump rules.

Showing the lyric is a powerful way to move toward deeper worship. When you can see the current line and section, a jump that lands on a new line and returns to the chorus reads as an intentional reprise, not a skip. The visualization also makes it clear why a jump happened and which beats are repeating.

## Faster catalog imports

Remember when we talked about the analysis taking minutes instead of milliseconds? Well, half of that time was just detecting beats and downbeats. Turns out [Stream of Worship](/) already does that step on a GPU through Modal and stores the resulting beat grid alongside the audio. Nearly every curated catalog song already has one.

So now when you import a song from the catalog, Infinite Worship just **copies the cached grid** instead of re-detecting everything like it's 2010. If the grid is missing or invalid (extremely rare), the worker falls back to the local detector. Because the cached grid is timed against the original recording and our analysis trims leading silence, the worker shifts it to match. It's like taking someone else's GPS route and just nudging it a few meters.

**The numbers** (because we care about your patience):

- 4-minute song: from ~2 minutes → **~1 minute**
- 10-minute song: from ~5 minutes → **under 2 minutes**
- Beat counts: essentially the same (we didn't cheat)
- Tiny caveat: timing differences might shift how beats get grouped, so the percentage of jumpable beats can move slightly

We tried calling Modal directly from Infinite Worship's worker. It failed. Upload and GPU round trip still left analysis slow. Using Stream of Worship's **existing cache** worked because the GPU work had already been done. Sometimes the smartest code is just reusing what someone else already computed.

**For you:** A catalog import becomes ready sooner, and the analysis output is unchanged. You probably won't notice the difference unless you're timing it, but your future self will thank you.

## What I took away

**Hard constraints kill features.** When I made section boundaries mandatory, we lost 95% of jumps. Hard constraints remove the feature, not just the awkward jumps. **Preferences** kept the remix alive while making same-section jumps the likely outcome.

**Lyric lines and section labels are planning inputs, not decoration.** They only help when they line up with the audio timeline, including the leading silence that gets trimmed. Otherwise you're building a house on a foundation that doesn't match the blueprint.

**Showing the lyric line changes how a jump feels.** When people see the current line and section, a boundary-aligned jump reads as an **intentional transition** instead of a glitch. It's a stronger step toward deeper worship than an audio-only loop.

One question stays open: **slow, sparse songs still produce fewer interchangeable beats.** Metadata can improve _which_ jumps get chosen, but it can't invent candidates that don't exist. Some songs just aren't built for infinity, and that's okay.

The app lives at [Infinite Worship](https://infinite-worship.michaelhuang.xyz/), and the source code is in [the repository](https://github.com/mhuang74/infinite-worship).
