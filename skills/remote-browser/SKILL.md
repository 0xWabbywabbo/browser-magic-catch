---
name: remote-browser
description: Controls a local browser from a sandboxed remote machine. Use when the agent is running in a sandbox (no GUI) and needs to navigate websites, interact with web pages, fill forms, take screenshots, or expose local dev servers via tunnels.
allowed-tools: Bash(browser-magic-catch:*)
---

# Browser Automation for Sandboxed Agents

This skill is for agents running on **sandboxed remote machines** (cloud VMs, CI, coding agents) that need to control a headless browser.

## Prerequisites

```bash
browser-magic-catch doctor    # Verify installation
```

For setup details, see https://github.com/browser-use/browser-use/blob/main/browser_agent/skill_cli/README.md

## Core Workflow

1. **Navigate**: `browser-magic-catch open <url>` — starts headless browser if needed
2. **Inspect**: `browser-magic-catch state` — returns clickable elements with indices
3. **Interact**: use indices from state (`browser-magic-catch click 5`, `browser-magic-catch input 3 "text"`)
4. **Verify**: `browser-magic-catch state` or `browser-magic-catch screenshot` to confirm
5. **Repeat**: browser stays open between commands
6. **Cleanup**: `browser-magic-catch close` when done

## Browser Modes

```bash
browser-magic-catch open <url>                                    # Default: headless Chromium
browser-magic-catch cloud connect                                 # Provision cloud browser and connect
browser-magic-catch --connect open <url>                          # Auto-discover running Chrome via CDP
browser-magic-catch --cdp-url ws://localhost:9222/... open <url>  # Connect via CDP URL
```

## Commands

```bash
# Navigation
browser-magic-catch open <url>                    # Navigate to URL
browser-magic-catch back                          # Go back in history
browser-magic-catch scroll down                   # Scroll down (--amount N for pixels)
browser-magic-catch scroll up                     # Scroll up
browser-magic-catch tab list                      # List all tabs with lock status
browser-magic-catch tab new [url]                 # Open a new tab (blank or with URL)
browser-magic-catch tab switch <index>            # Switch to tab by index
browser-magic-catch tab close <index> [index...]  # Close one or more tabs

# Page State — always run state first to get element indices
browser-magic-catch state                         # URL, title, clickable elements with indices
browser-magic-catch screenshot [path.png]         # Screenshot (base64 if no path, --full for full page)

# Interactions — use indices from state
browser-magic-catch click <index>                 # Click element by index
browser-magic-catch click <x> <y>                 # Click at pixel coordinates
browser-magic-catch type "text"                   # Type into focused element
browser-magic-catch input <index> "text"          # Click element, then type
browser-magic-catch keys "Enter"                  # Send keyboard keys (also "Control+a", etc.)
browser-magic-catch select <index> "option"       # Select dropdown option
browser-magic-catch upload <index> <path>         # Upload file to file input
browser-magic-catch hover <index>                 # Hover over element
browser-magic-catch dblclick <index>              # Double-click element
browser-magic-catch rightclick <index>            # Right-click element

# Data Extraction
browser-magic-catch eval "js code"                # Execute JavaScript, return result
browser-magic-catch get title                     # Page title
browser-magic-catch get html [--selector "h1"]    # Page HTML (or scoped to selector)
browser-magic-catch get text <index>              # Element text content
browser-magic-catch get value <index>             # Input/textarea value
browser-magic-catch get attributes <index>        # Element attributes
browser-magic-catch get bbox <index>              # Bounding box (x, y, width, height)

# Wait
browser-magic-catch wait selector "css"           # Wait for element (--state visible|hidden|attached|detached, --timeout ms)
browser-magic-catch wait text "text"              # Wait for text to appear

# Cookies
browser-magic-catch cookies get [--url <url>]     # Get cookies (optionally filtered)
browser-magic-catch cookies set <name> <value>    # Set cookie (--domain, --secure, --http-only, --same-site, --expires)
browser-magic-catch cookies clear [--url <url>]   # Clear cookies
browser-magic-catch cookies export <file>         # Export to JSON
browser-magic-catch cookies import <file>         # Import from JSON

# Python — persistent session with browser access
browser-magic-catch python "code"                 # Execute Python (variables persist across calls)
browser-magic-catch python --file script.py       # Run file
browser-magic-catch python --vars                 # Show defined variables
browser-magic-catch python --reset                # Clear namespace

# Session
browser-magic-catch close                         # Close browser and stop daemon
browser-magic-catch sessions                      # List active sessions
browser-magic-catch close --all                   # Close all sessions
```

The Python `browser` object provides: `browser.url`, `browser.title`, `browser.html`, `browser.goto(url)`, `browser.back()`, `browser.click(index)`, `browser.type(text)`, `browser.input(index, text)`, `browser.keys(keys)`, `browser.upload(index, path)`, `browser.screenshot(path)`, `browser.scroll(direction, amount)`, `browser.wait(seconds)`.

## Tunnels

Expose local dev servers to the browser via Cloudflare tunnels.

```bash
browser-magic-catch tunnel <port>                 # Start tunnel (idempotent)
browser-magic-catch tunnel list                   # Show active tunnels
browser-magic-catch tunnel stop <port>            # Stop tunnel
browser-magic-catch tunnel stop --all             # Stop all tunnels
```

## Command Chaining

Commands can be chained with `&&`. The browser persists via the daemon, so chaining is safe and efficient.

```bash
browser-magic-catch open https://example.com && browser-magic-catch state
browser-magic-catch input 5 "user@example.com" && browser-magic-catch input 6 "password" && browser-magic-catch click 7
```

Chain when you don't need intermediate output. Run separately when you need to parse `state` to discover indices first.

## Common Workflows

### Exposing Local Dev Servers

```bash
python -m http.server 3000 &                      # Start dev server
browser-magic-catch tunnel 3000                            # → https://abc.trycloudflare.com
browser-magic-catch open https://abc.trycloudflare.com     # Browse the tunnel
```

Tunnels are independent of browser sessions and persist across `browser-magic-catch close`.

## Multi-Agent (--connect mode)

Multiple agents can share one browser via `--connect`. Each agent gets its own tab — other agents can't interfere.

**Setup**: Register once, then pass the index with every `--connect` command:

```bash
INDEX=$(browser-magic-catch register)                    # → prints "1"
browser-magic-catch --connect $INDEX open <url>          # Navigate in agent's own tab
browser-magic-catch --connect $INDEX state               # Get state from agent's tab
browser-magic-catch --connect $INDEX click <element>     # Click in agent's tab
```

- **Tab locking**: When an agent mutates a tab (click, type, navigate), that tab is locked to it. Other agents get an error if they try to mutate the same tab.
- **Read-only access**: `state`, `screenshot`, `get`, and `wait` commands work on any tab regardless of locks.
- **Agent sessions expire** after 5 minutes of inactivity. Run `browser-magic-catch register` again to get a new index.

## Global Options

| Option | Description |
|--------|-------------|
| `--headed` | Show browser window |
| `--connect` | Auto-discover running Chrome via CDP |
| `--cdp-url <url>` | Connect via CDP URL (`http://` or `ws://`) |
| `--session NAME` | Target a named session (default: "default") |
| `--json` | Output as JSON |

## Tips

1. **Always run `state` first** to see available elements and their indices
2. **Sessions persist** — browser stays open between commands until you close it
3. **Tunnels are independent** — they persist across `browser-magic-catch close`
4. **`tunnel` is idempotent** — calling again for the same port returns the existing URL

## Troubleshooting

- **Browser won't start?** `browser-magic-catch close` then retry. Run `browser-magic-catch doctor` to check.
- **Element not found?** `browser-magic-catch scroll down` then `browser-magic-catch state`
- **Tunnel not working?** `which cloudflared` to check, `browser-magic-catch tunnel list` to see active tunnels

## Cleanup

```bash
browser-magic-catch close                         # Close browser session
browser-magic-catch tunnel stop --all             # Stop tunnels (if any)
```
