# Patterns

Brainstorming material for the diverge and converge steps: the fidelity
ladder, the gap-to-pattern map, prompts that generate candidates, the cut
tests, and the writers to study. Static guidance; no write-back needed.

## Fidelity ladder

Each rung costs the reader more attention than the one below. Pick the lowest
rung that produces the mental-model change.

| Rung | Form | Reader does | Reach for it when |
|---|---|---|---|
| 0 | Worked example, table, annotated code | Reads | A single concrete instance is the whole insight |
| 1 | Static figure: diagram, annotated screenshot, chart | Looks | Structure or one state is the insight |
| 2 | Frame strip or small multiples | Scans left to right | A process or a parameter sweep fits in 3 to 6 frames |
| 3 | Scrubber or stepper: one control over time or one parameter | Drags or steps | The in-between states matter, or the reader should find a threshold |
| 4 | Live simulation the reader can perturb | Watches, then pokes | Behaviour emerges from many parts or from randomness |
| 5 | Direct manipulation or editable code | Moves the thing, edits the source | The reader's own input is the lesson |
| 6 | Sandbox with every control | Explores freely | End of post only, once each control has been taught |

Rungs 3 and up still need a rung 1 or 2 fallback (core idea 10). Design the
fallback first: if the frame strip already lands the insight, stop there.

## Gap to pattern

| Gap signal in the prose | Pattern | Exemplar | Cheapest form that works |
|---|---|---|---|
| "Imagine", "suppose", "picture" | One concrete scenario drawn out | Alammar's illustrated models | Rung 1 figure of that exact scenario |
| "First… then… eventually" | Stepper over the process | Bostock, Visualizing Algorithms | Rung 2 frame strip |
| "It depends on X", trade-off, tipping point | One slider, consequence visible beside it | Simler, Going Critical | Rung 2 small multiples at three values of X |
| A versus B | Same input through both, side by side, synchronized | Rose, Load Balancing | Two-column rung 1 or 2 |
| Mechanism made of parts | Progressive build-up; each figure adds one part | Ciechanowski, Mechanical Watch | Sequence of rung 1 figures sharing a vocabulary |
| Algorithm description | Tiny instance with internal state exposed | Red Blob Games, A* | Rung 2 trace of one run |
| Feedback loop, emergence, population behaviour | Simulation with visible agents | Case, The Evolution of Trust | Rung 2 snapshots at three times |
| Claim that sounds wrong | Predict, then reveal | Case | Question in prose, answer in a figure below the fold |
| Formula or abstract maths | Linked views; terms colour-matched to parts | Schaedler, Seeing Circles; Olah | Rung 1 with the formula annotated on the picture |
| Benchmark or data claim | Chart of the real numbers | The Pudding | Rung 1 chart using site conventions |
| Architecture or data flow | Follow one concrete request through the diagram | Alammar | Rung 1 diagram; rung 2 if order matters |
| "This property does that" (CSS, API, config) | Before/after toggle or live editable snippet | Comeau, stacking contexts | Two labelled screenshots |
| Geometry, layout, spatial reasoning | Drag the object itself | Red Blob Games, Hexagonal Grids | Rung 1 with the key positions overlaid |
| Scale or magnitude | Proportional comparison on one axis | Ciechanowski, GPS | Rung 1 to-scale bar or strip |
| "For your numbers…" | Reactive document: inputs in the sentence, conclusions recompute | Victor, Explorable Explanations | Rung 0 table for two or three typical readers |
| Jargon or assumed background | Contextual aside at point of use | Victor | Margin note or one-line gloss |
| Closing synthesis | Sandbox combining the taught controls | Rose, Case | Omit; a recap figure is enough |

A gap can take more than one pattern. A mechanism post is usually build-up
(rows 5 and 2) with one threshold slider (row 3) and nothing else.

## Prompts that generate candidates

Ask these of each gap. They are how an agent turns a paragraph into ten
ideas instead of one bar chart.

- What exactly does the reader have to simulate in their head here?
- What is the smallest instance that still shows the behaviour: two servers,
  five nodes, one request?
- What is the one variable whose change tells the story, and what should the
  reader see happen at its extremes?
- What does the naive approach get visibly wrong on that instance?
- What would a reader guess before seeing it, and is the guess wrong?
- What internal state is the prose narrating that a figure could just show?
- Which two things are being compared, and can they run on identical input?
- Is there a second representation (code, equation, timeline, sound) that
  should move with the first?
- Does the post's own code, benchmark, or data already contain the figure?
- What would this look like as a comic strip of four frames?

Then vary the form: the same insight as a diagram, as a frame strip, as a
scrubber, as a simulation. Keep at least one candidate per gap that needs no
JavaScript.

## Cut tests

A candidate survives only if all hold.

- **Model change:** you can write the before and after belief in one line
  each, and they differ.
- **Resting state:** the figure makes its point on load, before any input.
- **One idea:** it needs one caption sentence, not a legend and a paragraph.
- **Meaningful control:** every control maps to a variable the prose names,
  and moving it changes what the reader concludes, not just what they see.
- **Lowest rung:** the rung below would lose the insight. Say what it loses.
- **Truthful:** computed from a real model or real data, or labelled
  illustrative, with simplifications stated.
- **Removal:** deleting it would make the post harder to understand, not
  merely plainer.

Common failures to cut on sight: the generic dashboard, the decorative hero
animation, a slider that only resizes something, interaction required to see
the point, a control per parameter because the parameters exist, a second
palette, a chart of numbers nobody measured.

## Study list

Read the piece, not the homepage, when a pattern needs a reference point.

- Bret Victor: [Explorable Explanations](https://worrydream.com/ExplorableExplanations/),
  [Up and Down the Ladder of Abstraction](https://worrydream.com/LadderOfAbstraction/).
  Active reading, reactive documents, concrete-to-abstract.
- Bartosz Ciechanowski: [Mechanical Watch](https://ciechanow.ski/mechanical-watch/),
  [GPS](https://ciechanow.ski/gps/). Build-up from one part; one slider per
  figure; colour-matched prose.
- Sam Rose: [Load Balancing](https://samwho.dev/load-balancing/),
  [Memory Allocation](https://samwho.dev/memory-allocation/). Naive version
  fails first; simulations that run at rest; playground last.
- Red Blob Games: [A*](https://www.redblobgames.com/pathfinding/a-star/introduction.html),
  [Hexagonal Grids](https://www.redblobgames.com/grids/hexagons/). Many small
  diagrams, direct manipulation, exposed algorithm state. The site also
  publishes how its diagrams are made.
- Nicky Case: [The Evolution of Trust](https://ncase.me/trust/). Play before
  explanation; prediction; guided steps before the sandbox.
- Jack Schaedler: [Seeing Circles, Sines, and Signals](https://jackschaedler.github.io/circles-sines-signals/).
  Linked visual, audio, and mathematical views.
- Josh W. Comeau: [What the Heck, z-index?](https://www.joshwcomeau.com/css/stacking-contexts/).
  Inline editable demos; accessible motion.
- Mike Bostock: [Visualizing Algorithms](https://bost.ocks.org/mike/algorithms/).
  Process over output; traces of a whole run.
- Kevin Simler: [Going Critical](https://meltingasphalt.com/interactive/going-critical/).
  One-slider simulations that let the reader find a threshold.
- Distill: [Communicating with Interactive Articles](https://distill.pub/2020/communicating-with-interactive-articles/).
  What interaction buys and what it costs readers and authors.
- Static masters: [Julia Evans](https://jvns.ca/), [Jay Alammar](https://jalammar.github.io/),
  [Chris Olah](https://colah.github.io/), [Maggie Appleton](https://maggieappleton.com/).
  Proof that a drawn concrete example often beats a widget.
- More: [Amelia Wattenberger](https://wattenberger.com/), [Alex Harri](https://alexharri.com/blog),
  [Maxime Heckel](https://blog.maximeheckel.com/), [Steven Wittens](https://acko.net/),
  [Aatish Bhatia](https://aatishb.com/), [The Pudding](https://pudding.cool/),
  [Parametric Press](https://parametric.press/), [Explained Visually](https://setosa.io/ev/),
  [explorabl.es](https://explorabl.es/).
