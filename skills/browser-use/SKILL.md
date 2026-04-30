---
name: browser-magic-catch
description: Automates browser interactions for web testing, form filling, screenshots, and data extraction. Use when the user needs to navigate websites, interact with web pages, fill forms, take screenshots, or extract information from web pages.
allowed-tools: Bash(browser-magic-catch:*)
---

# Browser Automation with browser-magic-catch CLI

The `browser-magic-catch` command provides fast, persistent browser automation. A background daemon keeps the browser open across commands, giving ~50ms latency per call.

## Prerequisites

```bash
browser-magic-catch doctor    # Verify installation
```

For setup details, see https://github.com/browser-use/browser-use/blob/main/browser_agent/skill_cli/README.md

## Core Workflow

1. **Navigate**: `browser-magic-catch open <url>` — launches headless browser and opens page
2. **Inspect**: `browser-magic-catch state` — returns clickable elements with indices
3. **Interact**: use indices from state (`browser-magic-catch click 5`, `browser-magic-catch input 3 "text"`)
4. **Verify**: `browser-magic-catch state` or `browser-magic-catch screenshot` to confirm
5. **Repeat**: browser stays open between commands

If a command fails, run `browser-magic-catch close` first to clear any broken session, then retry.

To use the user's existing Chrome (preserves logins/cookies): run `browser-magic-catch connect` first.
To use a cloud browser instead: run `browser-magic-catch cloud connect` first.
After either, commands work the same way.

### If `browser-magic-catch connect` fails

When `browser-magic-catch connect` cannot find a running Chrome with remote debugging, prompt the user with two options:

1. **Use their real Chrome browser** — they need to enable remote debugging first:
   - Open `chrome://inspect/#remote-debugging` in Chrome, or relaunch Chrome with `--remote-debugging-port=9222`
   - Then retry `browser-magic-catch connect`
2. **Use managed Chromium with their Chrome profile** — no Chrome setup needed:
   - Run `browser-magic-catch profile list` to show available profiles
   - Ask which profile they want, then use `browser-magic-catch --profile "ProfileName" open <url>`
   - This launches a separate Chromium instance with their profile data (cookies, logins, extensions)

Let the user choose — don't assume one path over the other.

## Browser Modes

```bash
browser-magic-catch open <url>                         # Default: headless Chromium (no setup needed)
browser-magic-catch --headed open <url>                # Visible window (for debugging)
browser-magic-catch connect                            # Connect to user's Chrome (preserves logins/cookies)
browser-magic-catch cloud connect                      # Cloud browser (zero-config, requires API key)
browser-magic-catch --profile "Default" open <url>     # Real Chrome with specific profile
```

After `connect` or `cloud connect`, all subsequent commands go to that browser — no extra flags needed.

## Commands

```bash
# Navigation
browser-magic-catch open <url>                    # Navigate to URL
browser-magic-catch back                          # Go back in history
browser-magic-catch scroll down                   # Scroll down (--amount N for pixels)
browser-magic-catch scroll up                     # Scroll up
browser-magic-catch tab list                      # List all tabs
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
browser-magic-catch input <index> "text"          # Click element, clear existing text, then type
browser-magic-catch input <index> ""              # Clear a field without typing new text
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

# Session
browser-magic-catch close                         # Close browser and stop daemon
browser-magic-catch sessions                      # List active sessions
browser-magic-catch close --all                   # Close all sessions
```

For advanced browser control (CDP, device emulation, tab activation), see `references/cdp-python.md`.

## Cloud API

```bash
browser-magic-catch cloud connect                 # Provision cloud browser and connect (zero-config)
browser-magic-catch cloud login <api-key>         # Save API key (or set BROWSER_USE_API_KEY)
browser-magic-catch cloud logout                  # Remove API key
browser-magic-catch cloud v2 GET /browsers        # REST passthrough (v2 or v3)
browser-magic-catch cloud v2 POST /tasks '{"task":"...","url":"..."}'
browser-magic-catch cloud v2 poll <task-id>       # Poll task until done
browser-magic-catch cloud v2 --help               # Show API endpoints
```

`cloud connect` provisions a cloud browser with a persistent profile (auto-created on first use), connects via CDP, and prints a live URL. `browser-magic-catch close` disconnects AND stops the cloud browser. For custom browser settings (proxy, timeout, specific profile), use `cloud v2 POST /browsers` directly with the desired parameters.

### Agent Self-Registration

Only use this if you don't already have an API key (check `browser-magic-catch doctor` to see if api_key is set). If already logged in, skip this entirely.

1. `browser-magic-catch cloud signup` — get a challenge
2. Solve the challenge
3. `browser-magic-catch cloud signup --verify <challenge-id> <answer>` — verify and save API key
4. `browser-magic-catch cloud signup --claim` — generate URL for a human to claim the account

## Tunnels

```bash
browser-magic-catch tunnel <port>                 # Start Cloudflare tunnel (idempotent)
browser-magic-catch tunnel list                   # Show active tunnels
browser-magic-catch tunnel stop <port>            # Stop tunnel
browser-magic-catch tunnel stop --all             # Stop all tunnels
```

## Profile Management

```bash
browser-magic-catch profile list                  # List detected browsers and profiles
browser-magic-catch profile sync --all            # Sync profiles to cloud
browser-magic-catch profile update                # Download/update profile-use binary
```

## Command Chaining

Commands can be chained with `&&`. The browser persists via the daemon, so chaining is safe and efficient.

```bash
browser-magic-catch open https://example.com && browser-magic-catch state
browser-magic-catch input 5 "user@example.com" && browser-magic-catch input 6 "password" && browser-magic-catch click 7
```

Chain when you don't need intermediate output. Run separately when you need to parse `state` to discover indices first.

## Common Workflows

### Authenticated Browsing

When a task requires an authenticated site (Gmail, GitHub, internal tools), use Chrome profiles:

```bash
browser-magic-catch profile list                           # Check available profiles
# Ask the user which profile to use, then:
browser-magic-catch --profile "Default" open https://github.com  # Already logged in
```

### Exposing Local Dev Servers

```bash
browser-magic-catch tunnel 3000                            # → https://abc.trycloudflare.com
browser-magic-catch open https://abc.trycloudflare.com     # Browse the tunnel
```

## Multiple Browsers

For subagent workflows or running multiple browsers in parallel, use `--session NAME`. Each session gets its own browser. See `references/multi-session.md`.

## Configuration

```bash
browser-magic-catch config list                            # Show all config values
browser-magic-catch config set cloud_connect_proxy jp      # Set a value
browser-magic-catch config get cloud_connect_proxy         # Get a value
browser-magic-catch config unset cloud_connect_timeout     # Remove a value
browser-magic-catch doctor                                 # Shows config + diagnostics
browser-magic-catch setup                                  # Interactive post-install setup
```

Config stored in `~/.browser-use/config.json`.

## Global Options

| Option | Description |
|--------|-------------|
| `--headed` | Show browser window |
| `--profile [NAME]` | Use real Chrome (bare `--profile` uses "Default") |
| `--cdp-url <url>` | Connect via CDP URL (`http://` or `ws://`) |
| `--session NAME` | Target a named session (default: "default") |
| `--json` | Output as JSON |
| `--mcp` | Run as MCP server via stdin/stdout |

## Tips

1. **Always run `state` first** to see available elements and their indices
2. **Use `--headed` for debugging** to see what the browser is doing
3. **Sessions persist** — browser stays open between commands
4. **CLI aliases**: `bu`, `browser`, and `browseruse` all work
5. **If commands fail**, run `browser-magic-catch close` first, then retry

## Troubleshooting

- **Browser won't start?** `browser-magic-catch close` then `browser-magic-catch --headed open <url>`
- **Element not found?** `browser-magic-catch scroll down` then `browser-magic-catch state`
- **Run diagnostics:** `browser-magic-catch doctor`

## Cleanup

```bash
browser-magic-catch close                         # Close browser session
browser-magic-catch tunnel stop --all             # Stop tunnels (if any)
```
