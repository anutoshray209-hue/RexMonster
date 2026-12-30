# OpenAI Skydive — study notes (public sources, 2026-12-30)
Clean-room: studied public announcement/help/guides only. No OpenAI code/assets copied.

## What it is
- "Skydive" (not SkyDrive): ChatGPT desktop app feature, launched 2026-12-14 macOS,
  Windows added 2026-12-18. AI sees screen live, clicks/types/navigates apps by voice or text.
- Model: GPT-6.1 Terra. Live desktop video stream + voice as audio (not screenshot loop),
  can start acting while user still speaking. Claimed 17x (Default) / 26x (Fastest) faster
  than prior computer use; up to ~300 clicks/min fastest (vendor claims).
- Overlay graphics: circles buttons, annotates, on-screen text, teach-me mode.
- Plans: Pro ($100/$200/$500) + Business Premium; weekly caps ~5/10/25h; India included,
  EEA/UK/Switzerland excluded for Pro. Plus holiday trial till 2027-01-02.
- Setup permissions: Screen Recording (see), Accessibility/Device Control (click/type),
  Microphone (optional). Shortcut Ctrl+Space (Mac) / Ctrl+Shift+Space (Windows);
  Cmd+D voice/text switch on Mac; action speed Deliberate/Balanced/Fast.
- Stop: Stop button, Esc twice, same shortcut; moving mouse pauses (not guaranteed).
- Safety: pauses before sending messages / permanently deleting; real-time monitors;
  screen video/audio not retained, not trained on (transcript/summary may be kept if flagged).
- Not on mobile/web/Linux. macOS 26+, Windows 10 2004+/11.

## RexMonster mapping (our original version)
| Skydive | RexMonster |
|---|---|
| Voice + text commands | Voice (browser speech) + text, Hindi/English |
| Live screen view | Live screen preview (refreshing frames) |
| Click/type/navigate | Real mouse/keyboard via pyautogui |
| Overlay pointers/teach | Activity log + tap-to-click preview (overlay v2) |
| Stop button / Esc x2 | Big STOP button + Ctrl+C + mouse failsafe corner |
| Pause before risky | Confirm dialog for delete/send/pay/etc. |
| Mac + Windows only, paid Pro | Windows + Linux + macOS + phone remote, free, own API key or manual |
| GPT-6.1 Terra cloud | BYOK OpenAI/Claude/Gemini vision; manual mode no key |
