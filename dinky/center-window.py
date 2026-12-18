#!/usr/bin/env python3
"""Recover the focused floating window onto its workspace's display."""
import json
import subprocess

DINKY = '/Applications/dinky.app/Contents/MacOS/dinky'


def main():
    state = json.loads(subprocess.check_output([DINKY, 'debug-state']))
    focused = state.get('focused')
    placement = next((p for p in state['placements'] if p['id'] == focused), None)
    if not placement or not placement['floating']:
        return
    window = next(w for w in state['windows'] if w['id'] == focused)
    display = next((d for d in state['displays']
                    if d['uuid'] == placement['display']), None)
    if display is None:
        display = next((d for d in state['displays']
                        if window['live-space'] in d['spaces']), None)
    if display is None:
        raise RuntimeError('Cannot determine the focused window display')
    x, y, width, height = display['visible-area']
    # Select the focused window rather than window 1 (which can be a different dialog).
    script = '''on run argv
        tell application "System Events"
            tell first application process whose unix id is (item 1 of argv as integer)
                set w to first window whose value of attribute "AXFocused" is true
                set oldSize to size of w
                set newWidth to item 1 of oldSize
                set newHeight to item 2 of oldSize
                set maxWidth to item 4 of argv as integer
                set maxHeight to item 5 of argv as integer
                if newWidth > maxWidth then set newWidth to maxWidth
                if newHeight > maxHeight then set newHeight to maxHeight
                if oldSize is not {newWidth, newHeight} then set size of w to {newWidth, newHeight}
                set actualSize to size of w
                set dx to (maxWidth - item 1 of actualSize) / 2
                set dy to (maxHeight - item 2 of actualSize) / 2
                if dx < 0 then set dx to 0
                if dy < 0 then set dy to 0
                set position of w to {(item 2 of argv as integer) + dx, (item 3 of argv as integer) + dy}
            end tell
        end tell
    end run'''
    subprocess.run(['/usr/bin/osascript', '-e', script, str(window['pid']),
                    str(int(x)), str(int(y)), str(int(width)), str(int(height))], check=True)


if __name__ == '__main__':
    main()
