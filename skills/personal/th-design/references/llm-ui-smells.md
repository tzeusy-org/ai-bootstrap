# LLM UI Smells & Anti-Slop Reference

Concrete catalog of AI-generated UI, copy, and interaction smells — distilled
from `birep`'s *LLM UI Smells* guide (including its expanded copy/control
audit). Load this reference when auditing copy, de-slopping a screen, or
running a pre-ship check on LLM-authored UI.

## Core Rule: The Motivated Move

Visual flourish, chrome, and copy exist solely to **orient the user,
communicate state, or guide attention to a high-priority action**. If an
element does not help a user understand what the tool does, where they are,
or what to do next, it is noise.

> **Summary test:** If a design choice only exists to announce that the
> creator knew how to make it, delete it.

### Why models emit slop (the three failure modes)

1. **Distributional convergence** — Unconstrained visual choices regress to
   the statistical average of 2019–2024 Tailwind/Dribbble templates (purple
   gradients, Inter, rounded bordered cards, 3-column feature grids) — or to
   the counter-trend's own statistical average (warm oatmeal + editorial
   serif + terracotta).
2. **RLHF flamboyance** — Quick evaluators reward flashy, busy, enthusiastic
   output over quiet functional restraint, pushing models toward hype verbs,
   decorative badges, and slogan stacks when unsure what a screen does.
3. **Context leakage** — Prompts, tech-stack constraints, data models, and
   server internals bleed directly onto the user-facing canvas.

---

## Language-isms & Copy Smells

Most rejected agent UI fails on **copy and control naming**, not layout, and
recurs across sibling strings on the same screen.

### 1. Performative Marketing Copy ("Study-Group Slop")

Screens read like an insecure startup landing page instead of a working tool.

- **Banned hype vocabulary:** *Elevate, Supercharge, Unleash, Streamline,
  Empower, Unlock, Transform, Seamless, Intuitive, Cutting-edge,
  Next-generation*.
- **Empty syntactical formulas:** *"It's not just a dashboard — it's your
  command center."*
- **Tagline fluff:** *"Experience the power of task management with our
  cutting-edge intuitive interface."*
- **Login / empty-screen slogan stacks:** *"YOUR LANGUAGE SPACE — Thoughtful
  practice. Your pace. Your progress. Sign in to pick up where you left off."*
- **Cheerful filler greetings:** *"Welcome back, Alex! ✨ Ready to unleash
  today's potential?"*

**Fix — literal, plain-spoken nouns and verbs:**
- Bad: *"Supercharge your team's velocity with next-generation issue
  tracking."* → Good: *"Assign bugs, track progress, and ship updates."*
- Bad: *"Welcome back, Alex! ✨ Ready to unleash today's potential?"* → Good:
  *"Projects"* or *"Open Tasks"*.

### 2. Explaining Instead of Naming

The model writes a weak control label, doubts it is clear, and adds a
sentence beside or under it instead of fixing the label.

- **Redundant hint beside a button:** `[Add a reference]` *"Add a reference
  to something whose value you know, then type its value."*
- **Instruction note under a canvas/panel:** *"Only the highlighted area is
  affected. Click a number to type it."*
- **Coaching what the screen already invites:** *"3 results found. Review
  each one before you import them."*
- **Restating a control's own state:** an unticked checkbox followed by
  *"Not included in exports."*
- **Disabled button labeled with an instruction:** `[Select items to import]`
  (greyed out).
- **Roundabout engineer phrasing nobody says aloud:** *"something whose value
  you know"*, *"the thing to compare against"*.

**Fix:**
- Put the meaning in the control's name and **delete** the explanation — do
  not shorten it; a shorter explanation is still an explanation.
  - Bad: `[Add a reference]` + explanatory sentence → Good: `[Add a known
    value]` with no sentence.
- Keep a disabled button's normal verb label (`[Import]`, `[Add items]`),
  never an instruction.
- Read every label aloud as a human would say it; rewrite anything stilted.

### 3. Context Leakage (Screen-Level & Word-Level)

Implementation details, prompt briefs, server internals, or schema names leak
into user-facing copy.

- **Build/stack boasts:** *"Built with Hugo. Written from Neovim."*, *"Built
  with modern React hooks"*.
- **Architecture/constraint leaks:** *"All files processed locally in your
  browser for privacy."* (on an internal utility), *"100% Client-Side
  WebAssembly Processing"*.
- **Prompt / client-brief / test leaks:** *"One campus. One app."*, *"Real
  services, no mocks."*
- **Server/queue/worker status lines (fake telemetry in prose):** *"Your
  upload is in the queue."*, *"Uploads are not being processed right now."*,
  *"Not processed yet."* Rewording a leak is not removing it — delete
  queue/worker/cache/availability talk and state what is happening to the
  user's thing: *"Reading your photo."*
- **Schema/enum names turned into labels:** `[Save 3 contacts as known
  people]` (leaking `relation: known`) → `[Save 3 contacts]`.
- **Category glosses:** *"Quarterly report (a document)"*, *"Crosscut sled (a
  jig)"*, *"its file"*. Name the thing and link it; drop parentheticals
  saying what kind of thing it is.
- **Unasked provenance:** *"Data fetched on 2026-10-12."*

---

## Visual, Layout & Telemetry Smells

### 4. Monospace "Eyebrows" & Tactical Furniture

- **Smell:** Tiny uppercase, tracking-spaced monospace labels stamped above
  headings or cards: `01 — FUNCTION, NOT FORM // ACTIVE | 37 UNITS`,
  `// SYSTEM STATUS: OPTIMAL`, `// 02 — CONFIGURATION MODULE`.
- **Fix:** Remove the eyebrow when the heading (`Project Settings`) already
  names the section. Reserve monospace tags and indices for genuine terminal
  output, code, or real serial numbers.

### 5. Pulsing Badges & Fake Telemetry

- **Smell:** Pulsing green/blue radar dots or pills on static/normal states:
  `ACTIVE` on a logged-in profile, `VERIFIED` beside an internal logo,
  `LIVE` / `SYNCED` / `SYSTEM READY` on static pages.
- **Fix:** Badges appear only for **exceptional, dynamic, or non-default
  states** (`DISCONNECTED`, `ERROR`, `SYNCING (3 items left)`). Never display
  a badge for perpetual normal state; never pulse/animate unless an active
  in-flight process is running.

### 6. Generic Purple / Aurora Monoculture

- **Smell:** Unprovoked `#6366f1` / `#8b5cf6` indigo/violet buttons, 135°
  diagonal gradients, glassmorphism blur filters, and glowing background
  "aurora" blobs.
- **Fix:** High-contrast neutrals + one deliberate domain/brand accent. Never
  use a gradient where a flat solid color communicates as clearly.

### 7. The Second-Order "Tasteful AI" Trap

- **Smell:** Over-correcting away from Tailwind purple straight into the
  indie-hacker statistical average: warm oatmeal / cream paper (`#FBF9F5`),
  high-contrast editorial serif (`Fraunces`, `Playfair`, `Cormorant`) paired
  with `JetBrains Mono`, terracotta / clay / sage accents, and decorative
  `//` tech headings.
- **Fix:** Match visual language to the actual medium and problem domain — an
  enterprise inventory tracker should not look like a 19th-century apothecary
  catalogue.

### 8. "Fingernail" Cards & Card Inception

- **Smell:** Curved notches or colored pill tabs sticking out of card tops
  ("fingernails"), cards nested inside cards, or wrapping everything in
  `border rounded-xl p-4 shadow-sm` inside a uniform
  `repeat(auto-fit, minmax(280px, 1fr))` grid.
- **Fix:** Separate content with whitespace, divider rules, and typographic
  scale first. Establish asymmetric priority: primary workspace large,
  secondary details compact.

### 9. Decoration on Pictures & Panels

- **Smell:** Overlay "fingernail" tabs on images (*"orbit to inspect"*,
  *"drag to rotate"*), file-format watermarks (`STL`), glow blobs behind
  subjects, auto captions (`FIG 3, DETAIL`), colored-left-edge tinted callout
  boxes, short accent bars above headings, fake macOS three-dot window
  chrome, number badges on photo outlines, or a mostly empty second panel.
- **Fix:** The picture or workspace is the content. Remove decorative chrome;
  if an image can be orbited or dragged, touch/pointer cursor communicates it
  without a floating badge.

### 10. Emoji & Icon Over-Decoration

- **Smell:** Emoji prefixes on headers, nav links, and bullets (`🚀 Fast
  Performance`, `✨ Smart Workflows`, `💡 Pro Tip`).
- **Fix:** No emojis in UI controls, headings, or nav. When an icon genuinely
  adds clarity, use one consistent single-weight icon set (Lucide, Phosphor,
  Heroicons).

---

## Interaction Machinery Smells

### 11. Machinery Between the Person and the Value

- **Smell:**
  - A `[Set size]` / `[Edit amount]` button that opens a mode with
    instructions, fields, and Save/Cancel when the value is already on
    screen.
  - One-shot magic-value shortcut buttons (`[Make it 1920 px]`).
  - Rows of sentence-fragment choices (*"apply to the top · bottom · both
    sides"*) instead of clicking/dragging directly on the figure.
  - Undraggable points/handles on a drawing.
  - Separate user intents merged into one dialog behind pills, tabs, or a
    checkbox solely because they share backend code.
  - Text links stuffed into an icon/tile rail.
  - The same label repeated on every row (`Amount`, `Amount`, `Amount`) when
    the column header or unit already says it.
  - Removing a visible control nobody objected to in favor of an invisible
    gesture (no affordance ≠ simplification).
- **Fix:** Make displayed values editable where they sit (typing over the
  number is the edit); manipulate points/edges directly on the drawing; give
  each user intent its own entry point; keep icon rails icon-only; state
  row-wide labels once at the column/unit level.

---

## Filmmaker's Rulebook: Quick Checklist

| Check | Pass Condition | Red Flag |
|---|---|---|
| **Motivation** | Every animation, gradient, and border communicates state or hierarchy. | "It looked too plain without it." |
| **Eyebrows** | Monospace tags/numbers only for terminal output, code, or real serial IDs. | `01 // OVERVIEW - ACTIVE` above an H2. |
| **Telemetry** | Badges/pills only for dynamic, critical, or non-default states. | Pulsing green dots on static things; `Verified` on internal apps. |
| **Leakage** | Copy discusses the user's task, not stack, prompt, queue, or schema. | *"Processed client-side"*, *"in the queue"*, *"as known people"*, *"(a document)"*. |
| **Copy voice** | Direct, plain-spoken functional nouns and verbs. | *Elevate, Unleash, Supercharge, Seamless, Intuitive, Empower*. |
| **Explanations** | Controls are named clearly; zero hint lines restating buttons. | Sentence under a button; *"Click a number to type it"*; disabled `[Select items to import]`. |
| **Containers** | Whitespace, dividers, and type contrast structure the layout. | 12 identical rounded bordered cards in a rigid grid; nested cards. |
| **Picture/panel chrome** | Clean media and panels with no gratuitous overlays. | *"Drag to rotate"* tabs, fake 3-dot window bars, left-stripe tinted callouts. |
| **Iconography** | Consistent single-weight icons with functional meaning. | Emojis (`✨`, `🚀`, `🔥`) on headers, buttons, or nav. |
| **Aesthetic fit** | Visual language matches the medium and problem domain. | Default purple/aurora OR oatmeal + Fraunces + terracotta + `//` everywhere. |
| **Machinery** | Values edit in place; handles drag; one entry point per intent. | `[Set size]` modes, `[Make it 1920 px]`, pills merging unrelated tools, repeated row labels. |

---

## The String Audit (Run Before Shipping or Screenshotting)

Run unprompted whenever a change adds or edits user-facing copy or controls:

1. **Inventory the full surface, not just the edited line** — List every
   visible string the change adds or touches, *plus* its siblings on the same
   screen and flow (or the feature's i18n catalog section).
2. **Deletion test** — For each string, ask: *if I delete it, does the user
   lose anything they cannot get from the controls themselves?* Hints, notes,
   captions, intros, and system-status lines fail this test far more often
   than they pass. Delete — don't trim.
3. **Four checks on every string that survives:**
   - About the user's task in their words? (No stack, prompt, schema,
     category glosses, or queue/worker state.)
   - Would a person say it out loud? (No *"something whose"*, no stilted
     constructions, no startup hype.)
   - Said once? (No label repeated per row, no sentence restating a control,
     no hint restating a button.)
   - Button label = verb phrase for what happens, unchanged when disabled?
4. **Machinery check** — For each control: is there a mode, Save/Cancel, or
   button sitting in front of a value that could be edited directly where it
   is shown?
5. **Whole-frame pass & sibling sweep** — Inspect the entire frame at real
   viewport size. Whenever the audit catches one smell, assume more of the
   same class exist nearby and sweep the screen before finishing.
