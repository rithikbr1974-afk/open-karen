# Karen's Cortex (experimental, off by default)

A small local network that listens to what Karen hears and tries to tell speech meant for her from TV, other people
and her own voice. It is brain-inspired in structure only (it is not a neuron-level simulation). Everything runs on
your PC.

**Off by default.** Turn it on with `cortex: enabled: true` in `config.yaml`. While it is on, Karen transcribes
speech she overhears *locally* (never sent to any cloud service) and keeps it so you can ask "what did she say
earlier?". Overheard text is kept for `text_hours` (default 24 h); short audio clips and numbers for `days`
(default 14), capped at `audio_mb`. Tools: `heard`, `hearing_status` and `delete_heard` (asks first).

| Part | File | Job |
|---|---|---|
| Senses | `core/cortex/senses.py` | local voice embedding, word embedding, live-vs-speaker acoustics |
| Memory | `core/cortex/memory.py` | sparse codes plus a Hopfield-style recall of what was heard |
| Attention | `core/cortex/attention.py` | "was this said to me?" (numpy, ~1.5 ms a decision) |

`attention: shadow` (the default) only shows what it would decide; Karen still answers. `on` makes her stay quiet
when she is unsure the speech was for her; `off` disables it. To train it on your own requests see
`scripts/train_cortex.py` (log -> label -> train).
