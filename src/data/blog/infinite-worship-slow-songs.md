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

[The first version of Infinite Worship](/posts/infinite-worship) kept a song playing by jumping between similar beats, and its lyric-line filter stopped some jumps from cutting a sentence in half. Slow worship songs still sounded interrupted. A jump has to make sense at both ends, and in the section it lands in, not just near a timestamp.

The beat graph and hard cuts are unchanged. This round changed jump selection, the fullscreen lyric view, and how catalog imports get their beat grid.

<!-- more -->

## Both ends of a jump need to line up

The earlier filter only checked whether a jump was near a lyric line boundary. That left two ways to break a line: the cut could fall mid-sentence, or the landing could start just after a new line began and play the previous line's tail. Automatic jumps now have to make sense at both ends. The cut happens near a lyric line boundary, and the landing beat starts just before a new line.

Slow songs get a wider landing window because a beat on a slow ballad is longer than the old fixed window. The exit side stays tight so cuts still sound immediate. Instrumental stretches, like an intro, a mid-song break, or the outro, still jump freely. Songs without lyrics behave as before.

One missing piece made lyric timing unreliable. The analysis trims leading silence, so beats and lyric timestamps sat on slightly different timelines. The player now estimates that offset from the audio itself and uses it when aligning jumps.

A suppressed jump is silent. Playback simply moves to the next beat. Manual jumps from the fullscreen view ignore these rules.

## Prefer the same section, don't require it

Song Sections are labelled time ranges copied from Stream of Worship at import, such as Verse 1 or Chorus. Uploaded songs have none. Labels of the same kind count as the same section type, so Verse 1 and Verse 2 belong together, while a pre-chorus still differs from a chorus.

My first attempt made sections a hard rule: only jump at section boundaries. In a simulation over a dozen imported songs, expected jumps fell by about 95 percent and five songs stopped jumping altogether. That was too strict. It removed the remix, not just the awkward jumps.

The final rule is a strong preference. Automatic jumps still stay lyric-aligned, and a landing is much more likely when it stays in the same section or lands in another section of the same type. Jumps to other sections are still possible, so the song can keep moving. Songs without sections, and manual jumps, are unchanged.

The takeaway: metadata works as a preference, not a gate. Same-section jumps become the likely outcome without killing the jump energy.

## Repeated landings get old

Landing fatigue discounts repeats. Every time a beat is used as an automatic landing, it becomes less likely to be picked again. Manual jumps do not add to that fatigue, and a restart clears it.

The player also limits how many times the same stretch of the song can repeat in a row before it must land somewhere else.

Hot loop detection watches the last few minutes of audible playback. If most of that time has been spent inside a small part of the song, the player treats playback as stuck in a hot loop and stops automatic jumps. Pausing does not count the paused time. The cutoff lasts until a manual jump, seek, restart, stop, or the end crossfade. That stops automatic jumps entirely rather than just lowering the chance.

All of this exists for two different failures. Discounting repeated landings makes a loop less likely in the first place. The stretch limit and hot-loop cutoff handle the case where playback still settles into a tiny loop.

## Don't let the song run out

The last stretch of the song before the closing crossfade is the Jump-Back Zone. I first called it the End Zone. Inside the zone, the player tries harder to jump, relaxes the lyric and spacing rules, and sends playback only to earlier beats. If it cannot find an earlier place to land, it lets the song reach the normal crossfade.

This is the one place where an automatic jump may skip past a lyric boundary. The zone gives up strict lyric alignment so the remix can stay inside the song instead of ending.

The crossfade itself is the end of the song that overlaps back into the start. Its length is adjusted per song so it does not swallow the last good chance to jump back, and it tries to line up with a lyric boundary when it can.

## Put the controls under Advanced

Remix Level is always visible. The other five controls live in the collapsible Advanced section. Changes apply live to the playing engine. The web player keeps settings for the current session and does not persist them across reloads.

| Control                  | Default | What it changes                                        |
| ------------------------ | ------: | ------------------------------------------------------ |
| Remix Level              |     45% | How often the player tries a normal automatic jump.    |
| Shortest jump            |  2 bars | How far apart the leaving and landing beats must be.   |
| Cross-fade region length |  5 bars | Nominal length of the closing crossfade region.        |
| Jump-Back Zone           |  8 bars | How much of the end is treated as the jump-back zone.  |
| Jump-Back Zone Level     |     90% | How often the player tries to jump while in that zone. |
| Escape Hot Loop After    |   3 min | How much audible playback the hot-loop check looks at. |

## Sing along mode

A microphone icon labelled Fullscreen Lyrics opens the Fullscreen Lyrics & Visualization overlay, which I call sing-along mode. It opens only while a song is playing.

The ring is built from the song's beats. A moving glow marks the current beat, and a curved arc appears when a jump happens. Beats that keep repeating grow and brighten. One lyric line appears at a time, chosen from the audio position so it stays right across jumps. The current song section, such as Chorus, sits above the lyric line; songs without sections show no label. On phones the lyric moves above the ring in portrait and beside it in landscape.

![Fullscreen sing-along mode showing the beat ring, current song section, and active lyric line](/images/infinite-worship-full-screen-mode.png)

Tap a tile on the ring to jump there. Tap the surface to pause or resume, and pause dims the view. Manual jumps bypass the automatic-jump rules.

Showing the lyric is a powerful way to move toward deeper worship. When someone can see the current line and section, a jump that lands on a new line and returns to the chorus reads as an intentional reprise, not a skip. The visualization also makes it clear why a jump happened and which beats are repeating.

## Faster catalog imports

Analysis used to spend about half its time detecting beats and downbeats. Stream of Worship already does that step on a GPU through Modal and stores the resulting beat grid alongside the audio. Nearly every curated catalog song already has one.

When a song is imported, Infinite Worship now copies that cached grid and uses it instead of running its own detector. If the grid is missing or invalid, the worker falls back to the local detector. Because the cached grid is timed against the original recording and analysis trims leading silence, the worker shifts it to match.

Timing, broadly: in benchmarks, projected analysis time roughly halved for a four-minute song, from about two minutes to about one, and ten-minute songs dropped from roughly five minutes to under two. Beat counts stayed essentially the same. One caveat: tiny timing differences can shift how beats are grouped, so the share of jumpable beats can move slightly.

Calling Modal directly from Infinite Worship's worker was tried and did not pay off. The upload and GPU round trip still left analysis slow. Reusing Stream of Worship's existing cache was faster because the GPU work had already been done.

The reader-facing effect: a catalog import becomes ready sooner, and the analysis output is unchanged.

## What I took away

Hard constraints can kill the feature. Limiting jumps to section boundaries removed almost all of them. Preferences kept the remix alive while making same-section jumps most likely.

Lyric lines and section labels are planning inputs, not decoration. They only help when they line up with the audio timeline, including the leading silence the analysis removes.

Showing the lyric line changes how a jump feels. Seeing the current line and section turns a boundary-aligned jump into an intentional transition, which is a stronger step toward deeper worship than an audio-only loop.

One question stays open. Slow, sparse songs still produce fewer interchangeable beats. Metadata improves which jumps get chosen, but it cannot invent candidates that do not exist.

The app is at [Infinite Worship](https://infinite-worship.michaelhuang.xyz/), and the source is in [the repository](https://github.com/mhuang74/infinite-worship).
