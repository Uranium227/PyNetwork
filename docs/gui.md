# PySide6 Desktop Interface & Signal Bridge

## Purpose
Render the `PySide6` desktop UI (launcher, host/join controls, invite code display, chat feed, input box) and bridge background client callbacks to Qt signals safely.

## Boundaries & Dependencies
- **UI & Qt layer:** Uses `PySide6` (`QtCore`, `QtWidgets`, `QtGui`), `client.py`, `server.py`, and `encrypter.py`.
- **Keep raw socket loops out of `gui.py`:** `NetworkBridge` should be a thin `QObject` emitting `Signal`s, delegating actual socket work to `ChatClient`.

## Core Responsibilities
- Validate user inputs (username, port including `0`/auto-port support, invite codes or `host:port` fallback) and surface clear UI feedback.
- Switch cleanly between launcher and active chat views on connect/disconnect.
- Update widgets strictly on the Qt main thread via `Signal` connections.

## Edge Cases & Invariants
- Must remain importable and testable under `QT_QPA_PLATFORM=offscreen`.
- Closing the window must cleanly tear down active client/server threads without hanging.
