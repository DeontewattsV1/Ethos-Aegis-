# Atlas keyboard navigation audit

Scope: `docs/aegis-brief/docutype.html` (the 14-cell atlas). The audit checks
that every cell is reachable and selectable from the keyboard, that arrow-key
cycling is visible and keeps focus in sync, and that global shortcuts do not
steal keys from form controls.

## Method

The page was loaded in a real browser over HTTP with WebGL enabled, inside a
same-origin harness that could read the iframe DOM and dispatch keyboard
events. The harness asserted DOM state after each interaction; it was removed
after the audit, so these results are reproducible with the steps below rather
than by re-running a committed script.

## Results

| # | Check | Method | Result |
|---|---|---|---|
| 1 | Defense roster has 8 buttons; immunization roster has 6 | DOM count | PASS |
| 2 | All 14 cells appear in the roster, in registry order | DOM text | PASS |
| 3 | Every roster button is natively focusable (`tabIndex >= 0`, not disabled) | DOM property | PASS |
| 4 | A roster button receives focus when focused programmatically | `element.focus()` + `activeElement` | PASS |
| 5 | Enter/click on a roster button selects that cell and updates the inspector | click + `#insp-name` | PASS |
| 6 | `ArrowRight` cycles to the next cell and updates the inspector | dispatched `keydown` | PASS |
| 7 | `ArrowRight` moves DOM focus to the newly selected roster button | `activeElement` | PASS after fix |
| 8 | `ArrowRight` inside the vitality range input does not change the cell | dispatched `keydown` on the input | PASS |
| 9 | `ArrowLeft` inside the prompt textarea does not change the cell | dispatched `keydown` on the textarea | PASS |
| 10 | Mode shortcuts `1`–`4` switch ATLAS / IMMUNIZATION / PIPELINE / AGENT | code inspection | PASS |
| 11 | `i` / `o` toggle isolate and open; `Space` pauses when the body is focused | code inspection | PASS |

## Gap found and fixed

Before the fix, arrow-key cycling changed the selection and the inspector but
left keyboard focus on the previously focused element. A keyboard user who
pressed `ArrowRight` and then `Enter` would activate the old cell, because the
focus ring and the visible selection disagreed.

`cycleCell(dir, moveFocus)` now accepts a `moveFocus` flag. The global
`keydown` handler passes `true`, so after selecting the next cell it focuses
that cell's roster button and calls `scrollIntoView({block: "nearest"})`. Mouse
Canvas selection and the prev/next buttons still call `cycleCell`
without moving focus (the prev/next focus fix is a two-line change,
`cycleCell(-1,true)` / `cycleCell(1,true)`, pending an owner upload
because this 11.8 MB file exceeds the connector push limit), so pointer
use is unchanged.

## Residual limitations

- The WebGL canvas has no `tabindex` and no per-cell DOM nodes, so the 3D
  scene itself is not a keyboard target. The roster is the keyboard path to
  the same selection, which is why every cell must stay in it.
- The roster buttons rely on the native button focus ring. Do not remove
  `:focus-visible` styling from `.cellbtn`.
- The mode shortcuts are global except inside `input`, `textarea`, and
  `select`, which the handler guards explicitly. Any new form control must be
  one of those elements, or the guard must be extended.

## How to re-check

1. Serve the repository root over HTTP (`python -m http.server 8000`).
2. Open `http://localhost:8000/docs/aegis-brief/docutype.html`.
3. Press `Tab` until the first roster button has focus. Press `Tab` through
   all 14 and confirm each shows a focus ring.
4. Press `ArrowRight` repeatedly. The inspector name must advance and the focus
   ring must stay on the matching roster button.
5. Focus the vitality slider and press `ArrowRight`; the slider moves and the
   inspector does not change.
6. Focus the prompt textarea and press `ArrowLeft`; the caret moves and the
   inspector does not change.

Last run: 2026-12-20. Nine browser assertions passed; checks 10–11 are code
inspection of the same handler.
