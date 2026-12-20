# Contributing to Open Karen

Thanks for helping. Bug reports, ideas, docs and code are all welcome.

## Dev loop
1. Run `SETUP.bat` once (it creates `.venv`, installs packages and models).
2. `START_KAREN.bat` opens the window and the voice. To work without a microphone use
   `.venv\Scripts\python.exe main.py --text` (type instead of talk). Other switches: `--no-ui`, `--mic`, `--devices`.
3. Logs: `logs\karen.log`; PC actions: `logs\pc_actions.log`.

## How abilities work
Every ability is an **MCP server** in `servers/<name>/server.py`, registered in `config.yaml` under `mcp_servers`:

```yaml
mcp_servers:
  mything:
    label: My thing
    command: "{python}"
    args: [servers/mything/server.py]
    lazy: true            # start when a request needs it
    triggers:             # words in a request -> which tools get sent to the AI
      "my_tool_*": [keyword, another keyword]
```

`triggers` map tool-name patterns to words. Karen sends the AI only the tool schemas a request needs, which keeps
answers fast and cheap. Anything that sends, deletes, shuts down or switches a high-power appliance must be added
to the `confirm:` list so she asks "yes or no?" first.

## Style
- Small modules, plain Python, no frameworks (no LangChain and the like). Each part in `core/` is a small, swappable
  class.
- Match the surrounding code. Comments explain *why*, in one line.
- No secrets in the repo: keys belong in `.env`.
- Windows only for now; CPU only (no GPU assumptions).

## Pull requests
Keep them small and focused, say what you tested (a voice or `--text` command is fine), and let CI pass
(compile check, config parse, lint for real errors, secret scan).
