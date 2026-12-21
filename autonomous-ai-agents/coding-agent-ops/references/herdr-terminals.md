# herdr-core (`hc`): terminals that outlive a shell

herdr-core (`~/.local/bin/herdr-core`, CLI `~/.local/bin/hc`) keeps programs alive in terminals that
survive the caller. On this box a live client shows two processes: `herdr-core serve` and
`herdr-core hold --socket /run/user/<uid>/herdr-core/default.holder.<hash>.sock`; the API socket is
`/run/user/<uid>/herdr-core/default.sock`.

## Commands that answer "what is it running"

```bash
hc ls --all --table        # AGENT, WHERE, STATUS; --all includes finished terminals
hc ls --all --json         # [{address, agent, cwd, state, turn, where}]
hc get <t>                 # one terminal
hc read <t>                # its screen and history
hc wait <t>                # block until it stops working (--output X for a line)
```

`<t>` is an address (`t1`, `t1b`) or a name. Other commands: `attach [t]`, `run [--bg] <cmd|template>
[task]`, `send`, `keys`, `interrupt`, `kill`, `rm`, `label`, `keep`, `put`, `exec`, `file`, `templates`,
`events`, `server status`, `update`, `machine ls`, `connect`, `schema`.

## State file

`~/.local/state/herdr-core/default/terminals.json` maps terminal id → record. Fields worth reading:

- `address` (`t1`), `argv`, `cwd`, `pid`, `state` (`live` / finished), `turn`, `title`
- `labels` — includes `where` (e.g. `faraz / 1`), `herdr.space`, `herdr.tab`
- `foreground` — `{pid, name, argv, cwd}` for what is currently on its screen
- `exit_code`, `signal`, `reason`, `finished_ms`, `restart_after_ms`, `template`, `holder`

## The trap: a herdr terminal is often just a tmux client

`hc ls` shows the row's `agent` (commonly `bash`) and its cwd; it does not name what runs inside that
shell. In the observed case the herdr terminal's `argv` was `/bin/bash` and its `foreground` was
`{name: "tmux: client", argv: ["tmux", "attach"], cwd: "/home/faraz"}` — herdr was holding a bash that
was attached to the tmux `opencode` session, and the opencode TUI (and its session store) lived in tmux.
So: read `foreground.argv`/`foreground.cwd` from `terminals.json`, then inspect the tmux session (or
child processes) it points at. "herdr shows only a bash terminal" is not evidence that no agent is
running.
