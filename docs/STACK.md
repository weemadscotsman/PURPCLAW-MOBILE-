# PURP stack delivery

| Surface | Development entry | What to check |
| --- | --- | --- |
| Web | Run `npm ci` then `npm run dev -- --hostname 127.0.0.1 --port 3030` at the desktop repository root | Open the local dashboard and inspect a fresh session |
| Windows | With that server running, run `npm install --prefix apps/desktop` then `npm start --prefix apps/desktop` | Confirm the Electron window loads the local service. Keep the full extracted preview directory together |
| CLI | Run `node bin/purpclaw.js --help` | Verify the command list before connecting a provider |
| TUI | Run `node apps/tui/main.js` | Check the dashboard and session list in an interactive terminal |
| Android | See [PURP Mobile](https://github.com/weemadscotsman/PURPCLAW-MOBILE-) | Test a public preview on a spare device. A preview certificate cannot update a privately signed install |

The [desktop repository](https://github.com/weemadscotsman/purpclaw) hosts the web, CLI, TUI and Windows clients. The Electron shell needs the local web service. This delivery does not certify cross-device memory sync. Keep services bound to loopback unless explicitly secured.

## Changes and releases

PR checks build candidates. Once merged into the default branch, scheduled checks run at 00:17, 06:17, 12:17 and 18:17 UTC. The workflow tracks failed scheduled runs in one issue. A maintainer reviews the diff, tests and device evidence before any release. CI contains no release signing keys and has no publication step. Actions artifacts are short-lived previews.

## A/B checks

The comparison artifact measures **source size** between Git trees. Use `python delivery/ab.py ../baseline ../candidate node bin/purpclaw.js --help` for a paired CLI startup check on two prepared worktrees with matching dependencies. The runner warms each side, alternates execution order and rejects unequal output. For Android record device model, APK hash, thermal state, memory and repeated physical runs separately. Report regressions and failures even if the median improves.

## Screenshots and evidence

Use a fresh profile, empty workspace, synthetic inputs and a test device. Attach reviewed captures of the web dashboard, Windows window, CLI help, TUI dashboard and Android action receipts to the PR. Exclude personal messages, provider credentials, wallet information, notifications, voice recordings and account or device identifiers. No live-user screen capture is required for CI.
