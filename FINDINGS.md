# DIRECTOR: Findings from getting Kitchenette (D6, Windows, 1998) to run

## Context

Kitchenette is a French TV quiz game made in Director 6 by Le Lab and published by Acclaim (Windows, 1997-98). I have been getting it to run in a personal fork of ScummVM:
https://github.com/jaymanu79/scummvm-kitchenette

**About AI:** most of this work was done with an AI assistant. ScummVM's AI guidelines (AI-GUIDELINES.md) say that code and PRs must be written by humans who know the codebase. I am not a Director engine developer, so **I am not opening a PR**. Instead, here is what we found. Each item gives the symptom, the cause we identified and a link to the commit in the fork. Feel free to reuse the ideas, test them against your own test suite, or ignore them. Most of them probably affect other D5/D6 titles too.

The game is now playable from start to finish in the fork: intro, every appliance, the auction, the Big Kitch, the end screen and the winner certificate.

Fork commits: `https://github.com/jaymanu79/scummvm-kitchenette/commit/<hash>`

---

## 1. D6 score format

**Empty palette channel read as System Mac** (3d08c63d, b5b18ed3)
- In D6 scores, a frame with no palette change stores member -1 of castLib 0.
- This was read as the System Mac palette, which gave wrong colours and an 8-second palette fade.
- The empty marker was only checked when the member field was read. A frame delta that rewrites only castLib slipped through, so the check must be done on the combined value after all main channels are parsed.
- A palette channel with member 0 should also be treated as empty (9b58f418).

**castLib -1 / member 0 in the palette channel is a built-in palette** (9ba3c704)
- This means System Mac, the same convention as in bitmap cast members.
- Without it, the previous palette stays in place (pink title tiles).

**Sprites with castLib -1** (c97bd77e)
- Some D6 scores store castLib -1 for sprites of the movie's internal cast.
- No such cast library exists, so the sprite was not drawn. Mapping it to the internal cast fixes it.

**Score blend only applies with the Blend ink in D6** (eb89a4a8)
- Kitchenette has score sprites with other inks that carry the blend flag and an amount: the credits text (Background Transparent, 255) and four of the Big Kitch clue screens (Copy, 10). Both are drawn opaque in Director.
- ScummVM blended them, so the credits were invisible and the clue screens almost black, hiding their text.
- We first inverted the value (9b58f418), which fixed the credits but not the clue screens. We now ignore the score blend in D6 unless the ink is Blend, or Lingo set the blend.

**puppetTempo in D6** (b5b18ed3)
- From D6 on, score frame rates are stored as tempo 246 plus a cue value.
- A `puppetTempo` frame rate went through the generic branch and was read as "wait for the video in channel N". With no video there, frames were not rate-limited at all.
- We treat `puppetTempo` values up to 120 as a frame rate again.

**Auto-puppet lifetime** (04fb2d9a)
- In D6, a sprite property set from Lingo without `puppetSprite` only lasts until the end of the sprite's span in the score.
- ScummVM kept these sprites forever, with the ink of an earlier scene, so letters were drawn as opaque blocks.

## 2. Palettes

**`puppetPalette` with built-in palette IDs** (9b58f418)
- `puppetPalette(-3)` (grayscale) was looked up as a cast member and did nothing.

**Palette members without cast info** (6b2334a8)
- In D4+, palette members were only registered through `loadCastInfo()`.
- A palette member without an info block was never registered, so frames using it silently kept the previous palette.

**Colour cycling must skip entries 0 and 255** (234be1a2)
- They belong to the system.
- Kitchenette cycles entries 237-255 for its TV snow, and the black corners of the screen flashed white.

**`updateStage` inside `startMovie`** (ae094cc2)
- This shows the first frame of the new movie, so it should also apply that frame's palette.
- Otherwise the new movie is drawn with the previous movie's palette until the first real frame.

**8-bit video under a palette change** (76783ab2)
- An 8-bit SMC QuickTime movie, started on the same frame that switches to the grayscale palette, showed its raw indices with the wrong palette, and the logo came out inverted.
- We map each frame's colours to the closest entries of the current stage palette.

## 3. Timing

**Frame pacing drift** (8c7147b6)
- Each frame was scheduled from the moment its timing was computed, after drawing and waiting for the display, so that time added up: a 20 fps animation ran at about 15 fps.
- We now schedule from the previous deadline when it is less than one frame ago.

**`updateStage` called in tight loops** (9eae0128)
- Kitchenette calls `updateStage` after moving each letter of a title.
- Each call presented the screen and waited for vsync, so a title took 1-2 seconds to slide in.
- We still compose the stage on every call, but present it at most once per 60 Hz refresh.

**Video catch-up after a blocking fade** (f7421a43)
- While a palette fade blocked the score, the movie clock kept running. ScummVM then played the late frames one by one, fast-forwarding the logo video.
- Synced videos now skip late frames, as QuickTime does.

**Optional "1990s PC" pacing** (8c7147b6, 9ba3c704)
- This is game-specific and optional.
- Some animations were authored for slow machines: the intermediate `updateStage` steps were meant to be seen, and one score runs at 120 fps.
- The option spreads `updateStage` calls over the frame's idle time and caps the frame rate at 30 fps. It is probably not something you want upstream as is, but it shows the problem.

## 4. Text and fields

**`the height of member` for adjust-to-fit fields** (234be1a2)
- It should return the laid-out text height.
- Kitchenette centres its questions vertically with it, and they were drawn too low.

**The same for fixed fields?** (e0e8fd7e)
- The game also centres fixed-size fields this way, which only works if the value is the text height.
- We limited this to Kitchenette because we could not confirm it is general Director behaviour. It may deserve a check against real Director.

**Styling a word of a field lost spaces and returns** (43926193)
- The style setters replaced the plain text with the widget's wrapped text.
- Spaces at wrap points and the returns disappeared (end credits).
- Related: in MacText, a wrap point that is not a paragraph end or a word continuation implies a space when the text is read back (mactext-canvas.cpp).

**Rich text sprite size on member change** (ce6efffd)
- When a sprite stretched in the score switches member, it keeps its size.
- Rich text cannot be stretched, so the new text was scaled to the old size while Lingo placed it using the member's width.
- We always take the member's size for rich text.

**8-bit rich text with background transparent ink** (c97bd77e)
- The alpha channel was dropped: the transparent area became an opaque block and white text (mapped to the transparent index) vanished.
- We build the 8-bit image from the alpha channel and keep opaque pixels off the transparent index.

**Fields shown by several sprites** (37c2acfc)
- `TextCastMember::setRawText()` only updated the widget of the first channel showing the member, and the glyph mask used for Background Transparent (and the char box mask for Matte and similar inks) also came from that first channel's widget.
- Kitchenette's auction shows each player's remaining money with two sprites of the same field. When the amount changed, the visible sprite kept the old digits but was drawn through the mask of the new ones: the outline of the old digits showed in black.
- We update every channel's widget, and take the mask from the channel's own widget.

## 5. Lingo

**Chunk assignments to a field given by name** (43926193)
- For example, `set the textStyle of word 2 of field "x"`.
- The field reference was converted to a member ID only when it was a number.

**`new(#type, member)` is not implemented** (52b0d96f)
- D5+ `new(#field, member 417 of castLib 1)` creates a cast member. It reached the `new` object method, which left its arguments on the stack: "Builtin 'new' returned extra 2 values".
- Kitchenette's Jojo list has 16 field members and creates more when there are more question series.
- We create fields only, by copying an existing field of the same cast library and clearing its text.

**`clearGlobals` keeps parent script instances** (6e109440)
- `b_clearGlobals` skips factory objects and parent script instances. Kitchenette's "replay" calls `clearGlobals()` to start again, then creates its player list only if the global is VOID: the previous game's players were kept, and entering the new player's name failed in `getAt`.
- We keep the exception for factories (and for script objects before D5), and clear parent script instances from D5 on. We do not know which game needed the exception, so this may deserve a check.

## 6. Cast loading

**External cast lookup** (43926193)
- Kitchenette ships both `generic.dxr` and `generic.cxt`, and the movie references the cast as `generic.cst`.
- The lookup found the movie file first and loaded it in place of the cast.
- We now try cast extensions first: `.cst`, `.cxt`, then `.cct` in D6, before movie extensions.

**Lingo changes to external casts are lost on a movie change** (b235a0b1)
- ScummVM reloads every external cast from disk when the movie changes.
- Director keeps a cast library loaded, with the changes Lingo made to it, when the next movie uses it too.
- Kitchenette writes the winner's name into two fields of `generic.cxt` from the Cuisine movie, then shows them in the generic movie: the certificate showed the placeholder "Joueur2".
- We keep the text of the field members of external casts when the next movie loads the same cast file. A more complete fix would keep the whole cast loaded.

## 7. Xtras and detection

- **Stubs**, generated with `director-generate-xobj-stub.py` (47531fec, 03a4bedb):
  - Miles Sound System Xtra (`mssx32`): WAV playback through the mixer.
  - `Cpuxtra` (Le Lab's own Xtra): `CpuId` returns a Pentium MMX 233.
- **Detection entry** for Kitchenette (French, Windows), plus keymapper actions for the three player buzzers, which are hard-coded to A, N and P in the game (cd8a3afb).

## Still open

- "QUESTION N" title letters still look slightly jerky compared with the original.

Thanks for the Director engine. Without it, this game would simply be lost. I can provide the game data, test builds or traces if any of this is useful.
