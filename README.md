# 🦖 RexMonster — Computer Agent

**Talk or type. RexMonster sees your screen and does it.**
Our own Skydive-style agent for **Windows + Linux + macOS**, with **phone remote**
on the same Wi-Fi. Free and open source.

## Start
- Windows: double-click `Start-RexMonster-Windows.bat` (Python needed: python.org)
- Linux: `./Start-RexMonster-Linux.sh`
- macOS: double-click `Start-RexMonster-macOS.command`
  (allow Screen Recording + Accessibility for Terminal/Python in System Settings)

It prints two links: one for this computer, one for your phone (same Wi-Fi).
Open, add your OpenAI/Claude/Gemini API key in **AI brain**, then say:
*"Open Chrome and search RexCode"* — or use Manual remote with no key.

## Safety
- Big **STOP** button anytime; mouse slammed to top-left corner also aborts
- Delete/send/pay type commands always ask first
- API key stays on your computer; token-protected local server
- Watch it work — you are responsible for actions on your machine

## Honest limits
- Phone is a remote control for the computer; controlling the phone itself
  needs an Android accessibility app (planned, not in v1)
- Speed depends on your AI model; it is not GPT-6.1 Terra
- Linux Wayland may block synthetic input; X11 works best

MIT License. Original project, not affiliated with OpenAI.
