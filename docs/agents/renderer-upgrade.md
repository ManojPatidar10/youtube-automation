# Video Engineer: upgrade the renderer for four distinct channels
The renderer at /home/claude/studio/02-engineering/video/ (see ../video.md) works but has one look. Four channel brands now exist: /home/claude/studio/03-channels/ch{1,2,3,4}/brand/ each with brand.md (palette, fonts, motif, scene layouts to use and avoid), theme.json and fonts/.
Do:
1. Load each channel's fonts from its brand fonts/ folder (Martel, Hind, Poppins, Kalam, IBM Plex Sans, and any others named), with Devanagari working.
2. Apply theme.json fully, including chart bars, lines, highlights and caption styling, so no sample-palette colour leaks through.
3. Add the scene types the four brand.md files ask for (for example page-reference stamp, margin note, dot-grid chart, answer-sheet worked solution with step marks, terminal output block, measurement grid), each driven from storyboard JSON. Document every scene type and its fields in video.md.
4. Make the storyboard able to pick a channel (meta.channel: ch1..ch4) so theme and fonts load automatically.
5. Narration: if a scene has an audio file, scene length follows it; captions come from the voice tool's timing JSON (see ../voice.md and tts_sarvam.py output format).
6. Prove it: render a 15-second test per channel, using its own scene types, to /home/claude/studio/02-engineering/video/tests/chN-test.mp4. Extract frames, open them with Read, fix cut-off text, overlaps and boxes-for-Devanagari. Put a 2x2 contact sheet of one frame per channel at tests/four-channels.jpg.
Do not change the storyboard files the Script Writers are writing in 03-channels; if their scenes need a type you have not built, list it in video.md under "Requested scene types".
Save files as you go. Final message back: at most 120 words: what changed, render speed, file paths, what is still weak.
