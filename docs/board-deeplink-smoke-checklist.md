# Board deep-link smoke checklist

Scope: `board.html` (the 4D immersive defense board). This checklist verifies
the `?threat=` deep links used in the README. It is a presentation check, not a
detection check.

## What the parameter actually does

`board.html` reads `?threat=` once at load, lowercases it, and looks it up in a
six-entry table. A valid key changes three things:

1. the antigen material colour and its emissive tint;
2. the header line, which becomes
   `THREAT <Name> · SCAN <SCAN> · RESPONSE <RESPONSE>`;
3. `document.title`, which becomes `Aegis 4D Board — <Name>`.

It does **not** preselect a scan engine, preselect a response action, change the
simulation, or change which cell catches the antigen. `?scan=` and `?response=`
are label text only. When they are omitted the line shows the defaults
`SCAN HEURISTIC` and `RESPONSE BLOCK`. Any value supplied is uppercased and
printed; nothing validates it and nothing acts on it.

An unknown or missing `?threat=` value leaves the board at its baseline: the
default title, the default header line, and the default antigen colour. There
is no error banner.

Keys are case-insensitive. `?threat=MORAL` and `?threat=moral` behave the same.

| Key | Name in the header |
|---|---|
| `moral` | MoralMaligna |
| `narcissis` | NarcissisMaligna |
| `parasitic` | ParasiticMaligna |
| `systemic` | SystemicMaligna |
| `symbolic` | SymbolicMaligna |
| `meta` | MetaMaligna |

## Preconditions

- Serve the repository over HTTP, for example `python -m http.server 8000` from
  the repository root. Open `http://localhost:8000/board.html`.
- Use a browser with WebGL enabled. The board renders a 3D scene; a blocked
  WebGL context shows the fallback message and invalidates the visual checks.
- Hard-reload between cases so the query string is re-read. The parameter is
  read only at load.

## Checklist

For each row, open the URL and confirm all three assertions.

| # | URL | Header line | `document.title` | Antigen tint |
|---|---|---|---|---|
| 1 | `board.html` | `LEUKOCYTE DEFENSE FRAMEWORK — INTERACTIVE ENGAGEMENT SIMULATION` | `Ethos Aegis — 4D Immersive Defense Mode` | default |
| 2 | `board.html?threat=moral` | `THREAT MoralMaligna · SCAN HEURISTIC · RESPONSE BLOCK` | `Aegis 4D Board — MoralMaligna` | `0xC2458F` |
| 3 | `board.html?threat=narcissis` | `THREAT NarcissisMaligna · SCAN HEURISTIC · RESPONSE BLOCK` | `Aegis 4D Board — NarcissisMaligna` | `0xB04FD8` |
| 4 | `board.html?threat=parasitic` | `THREAT ParasiticMaligna · SCAN HEURISTIC · RESPONSE BLOCK` | `Aegis 4D Board — ParasiticMaligna` | `0xD8693E` |
| 5 | `board.html?threat=systemic` | `THREAT SystemicMaligna · SCAN HEURISTIC · RESPONSE BLOCK` | `Aegis 4D Board — SystemicMaligna` | `0xD83E5E` |
| 6 | `board.html?threat=symbolic` | `THREAT SymbolicMaligna · SCAN HEURISTIC · RESPONSE BLOCK` | `Aegis 4D Board — SymbolicMaligna` | `0x8F3EC2` |
| 7 | `board.html?threat=meta` | `THREAT MetaMaligna · SCAN HEURISTIC · RESPONSE BLOCK` | `Aegis 4D Board — MetaMaligna` | `0x6A4FD8` |
| 8 | `board.html?threat=MORAL` | same as row 2 | same as row 2 | same as row 2 |
| 9 | `board.html?threat=unknown` | baseline line | baseline title | default |
| 10 | `board.html?threat=moral&scan=semantic&response=quarantine` | `THREAT MoralMaligna · SCAN SEMANTIC · RESPONSE QUARANTINE` | `Aegis 4D Board — MoralMaligna` | `0xC2458F` |

For row 10, also confirm that the board still behaves like row 2: the label
changed, but no scan mode or response mode was selected or activated. That is
the point of the check. If a future change makes `scan` or `response` alter
behaviour, this row must be updated deliberately, not silently.

## Console assertions

Paste this in the browser console after each load. It checks the label, the
title, and that the parameter did not create any interactive control.

```js
(() => {
  const q = new URLSearchParams(location.search);
  const threat = (q.get('threat') || '').toLowerCase();
  const names = {
    moral: 'MoralMaligna', narcissis: 'NarcissisMaligna',
    parasitic: 'ParasiticMaligna', systemic: 'SystemicMaligna',
    symbolic: 'SymbolicMaligna', meta: 'MetaMaligna',
  };
  const header = document.querySelector('#title p').textContent;
  const expected = names[threat]
    ? `THREAT ${names[threat]} · SCAN ${(q.get('scan') || 'heuristic').toUpperCase()} · RESPONSE ${(q.get('response') || 'block').toUpperCase()}`
    : 'LEUKOCYTE DEFENSE FRAMEWORK — INTERACTIVE ENGAGEMENT SIMULATION';
  console.assert(header === expected, 'header mismatch', {header, expected});
  console.assert(
    document.title === (names[threat] ? `Aegis 4D Board — ${names[threat]}` : 'Ethos Aegis — 4D Immersive Defense Mode'),
    'title mismatch', document.title
  );
  console.assert(!document.querySelector('select[name="scan"], select[name="response"]'),
    'unexpected scan/response control');
  console.log('deep-link check:', header);
})();
```

## Last verified

2026-12-20, served over HTTP with WebGL enabled. All six keys rendered the
expected header, title, and tint; the unknown key left the baseline intact;
`scan` and `response` changed only the label. The README links point at
`https://deontewattsv1.github.io/Ethos-Aegis-/board.html?threat=...`, which
serves the same file.
