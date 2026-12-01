#!/usr/bin/env python3
"""Bounded, read-only local diagnostics; uncertain observations stay unknown."""
import json
import os
import re
import signal
import selectors
import time
import shutil
import stat
import subprocess
import sys

TIMEOUT = 1.5


def run(argv, env=None):
    """Bound execution and captured output, including subprocess descendants."""
    process = None
    selector = None
    completed = False
    try:
        process = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                   stderr=subprocess.DEVNULL, start_new_session=True, env=env)
        selector = selectors.DefaultSelector()
        selector.register(process.stdout, selectors.EVENT_READ)
        deadline = time.monotonic() + TIMEOUT
        chunks, size = [], 0
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                return None
            events = selector.select(remaining)
            if not events:
                return None
            data = os.read(process.stdout.fileno(), 8192)
            if not data:
                break
            size += len(data)
            if size > 1024 * 1024:
                return None
            chunks.append(data)
        remaining = max(0, deadline - time.monotonic())
        if process.wait(timeout=remaining) != 0:
            return None
        result = b''.join(chunks).decode('utf-8')
        completed = True
        return result
    except (OSError, UnicodeError, subprocess.TimeoutExpired):
        return None
    finally:
        if selector:
            selector.close()
        if process:
            if not completed:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except OSError:
                    pass
            if process.stdout:
                process.stdout.close()
            try:
                process.wait(timeout=0.2)
            except subprocess.TimeoutExpired:
                pass


def registration(box, agent):
    if not re.fullmatch(r'[a-z][a-z0-9-]*', agent or ''):
        return 'unknown (set LETTERBOX_AGENT)'
    if not re.fullmatch(r'(?:terminal_)?[0-9]+', os.environ.get('ZELLIJ_PANE_ID', '')) or not os.environ.get('ZELLIJ_SESSION_NAME'):
        return 'unknown (caller unavailable)'
    path = os.environ.get('LETTERBOX_ZELLIJ_REGISTRY') or os.path.join(box, 'zellij-agents.tsv')
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | getattr(os, 'O_NOFOLLOW', 0))
        with os.fdopen(fd, 'rb') as f:
            info = os.fstat(f.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_size > 1024 * 1024:
                return 'unknown (invalid registration file)'
            data = f.read(1024 * 1024 + 1)
        if len(data) > 1024 * 1024:
            return 'unknown (registration too large)'
        rows = [line.split('\t') for line in data.decode('utf-8').splitlines()]
        matches = [r for r in rows if r and r[0] == agent]
        if not matches:
            return 'not registered (run letterbox zellij register %s)' % agent
        if len(matches) != 1 or len(matches[0]) < 3:
            return 'unknown (invalid registration)'
        pane, session = matches[0][1:3]
        if not re.fullmatch(r'(?:terminal_)?[0-9]+', pane) or not session or any(c in session for c in '\n\r\t'):
            return 'unknown (invalid registration)'
    except FileNotFoundError:
        return 'not registered (run letterbox zellij register %s)' % agent
    except (OSError, UnicodeError):
        return 'unknown (registration unreadable)'
    current, current_session = os.environ.get('ZELLIJ_PANE_ID', ''), os.environ.get('ZELLIJ_SESSION_NAME', '')
    if not re.fullmatch(r'(?:terminal_)?[0-9]+', current) or not current_session:
        return 'unknown (caller unavailable)'
    listing = run([os.environ.get('ZELLIJ_BIN_PATH', 'zellij'), '-s', session, 'action', 'list-panes'])
    if not listing:
        return 'unknown (zellij tree unavailable)'
    tokens = [line.split()[0] for line in listing.splitlines() if line.split()]
    if not tokens or not any(re.fullmatch(r'(?:terminal_)?[0-9]+', token) for token in tokens):
        return 'unknown (invalid zellij tree)'
    normalize = lambda p: p.removeprefix('terminal_')
    if normalize(pane) not in [normalize(p) for p in tokens]:
        return 'stale (run letterbox zellij register %s from its pane)' % agent
    if normalize(current) != normalize(pane) or current_session != session:
        return 'mismatch (registered pane live; caller differs)'
    return 'ok'


def desk():
    launcher = shutil.which('letterbox-desk')
    if not launcher:
        return 'not found on PATH (installation unknown)'
    raw = run([launcher, 'health', '--json'])
    try:
        data = json.loads(raw)
        if data.get('schema') != 'letterbox-desk.health.v1':
            raise ValueError()
        listener, ring, pin = (data[k] for k in ('listener', 'ring', 'pin'))
        if listener not in ('running', 'down', 'unknown') or ring not in ('ok', 'cannot_ring', 'unknown', 'not_configured') or pin not in ('ok', 'helper_changed', 'doorbell_changed', 'no_doorbell', 'unknown'):
            raise ValueError()
        return 'listener %s; ring %s; pin %s' % (listener, ring, pin)
    except (TypeError, KeyError, ValueError, AttributeError):
        return 'unknown (health unavailable)'


def bridge():
    binary, root = os.environ.get('ALB_BINARY', ''), os.environ.get('ALB_ROOT', '')
    if not (os.path.isabs(binary) and os.path.isabs(root)):
        return 'unknown (set absolute ALB_BINARY and ALB_ROOT)'
    if not os.path.isfile(binary) or not os.access(binary, os.X_OK):
        return 'unknown (configured bridge executable unavailable)'
    raw = run([binary, '--health', '--json', '--root', root])
    try:
        data = json.loads(raw)
        if not isinstance(data, dict) or data.get('schema') != 'alb.health.v1':
            raise ValueError()
        state, age = data['state'], data['heartbeat_age_seconds']
        if state not in ('running', 'down', 'not_installed', 'unknown'):
            raise ValueError()
        if age is not None and (type(age) is not int or age < 0):
            raise ValueError()
        if (state in ('running', 'down') and age is None) or (state == 'not_installed' and age is not None):
            raise ValueError()
        suffix = '; heartbeat %ss ago' % age if age is not None else '; heartbeat age unknown'
        return state + suffix
    except (TypeError, ValueError, KeyError, AttributeError):
        return 'unknown (bridge health unavailable)'


def main():
    mode, box, agent = sys.argv[1:]
    reg = registration(box, agent)
    if mode == 'check':
        if reg != 'ok' and not reg.startswith('unknown'):
            print('registration: ' + reg)
        return
    print('registration: ' + reg, flush=True)
    print('phone relay: ' + bridge(), flush=True)
    print('Desk: ' + desk(), flush=True)


if __name__ == '__main__':
    main()
