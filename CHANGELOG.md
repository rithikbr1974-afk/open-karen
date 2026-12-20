# Changelog

## v1.1 - 2026-12-20
- **Karen Desk**, a much faster screen agent: one cached UI Automation query per look (0.1 s), waits for pages to
  finish loading instead of fixed pauses, up to 8 actions per step, and can finish as soon as the expected result
  is on screen. Typical tasks take 3-7 s (a Calculator sum 3 s, a Wikipedia search and answer 6-7 s). Live progress
  on the Island; press Esc or move the mouse to stop it. Screen text is treated as data, never as instructions.
- Reading a web page or document is about 10x faster (one query instead of walking the page).
- Safer confirmations: only a clear "yes" counts; reminders no longer interrupt a spoken yes; tool output can't open
  programs; risky clicks ask first; Win+R style key combos and path tricks are blocked.
- Sturdier: atomic data files, the reminder ticker survives errors, the mic reopens after a device change, faster
  failover between AI providers, crash fixes in the Island.
- PC control starts without an OpenRouter key.
- Setup fixes: installs `uv` itself for a git clone, stops on non-x64 Windows, warns about a missing VC++ runtime,
  handles paths with spaces, reports a failed wizard, accepts any 2-letter country for news.
- Safer public defaults: calls (CallMeBot) off, Cortex off, Tuya starts only once its keys are set, phone tools start
  on first use.

## v1.0 - 2026-12-20
First public release.
