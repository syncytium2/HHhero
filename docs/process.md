# Process

The running record of decisions and why. Newest last.

## 2026-10-30: born

The owner, in a gaba_excites session, asked for "a focused second app looking
only at the HH equations to allow students to see currents, act/inact curves,
and manipulate HH parameters", optimized for a smartphone, with a lecture
screen as a bonus ("students will likely get both experiences"). Of the many
lessons the 1952 paper holds, the owner chose one to build first: "switching
between the formulations xinf and tau ... toggle the controls/sim between the
two. the rest keep in mind once we get a reviewable tool live." The rest is in
`docs/roadmap.md`.

**A separate repository, not a page inside gaba_excites or a long-lived
branch.** gaba_excites deploys only from `main`, so a branch could not go live
for review; a page inside it would ship whatever was on gaba_excites' `main`
with every HHhero release, and another session was working on that site. The
shared part is small and the 1952 equations do not change, so copying it is
cheap and will not drift. The owner named it HHhero and chose the subdomain
hhhero.tonydefazio.com. Both were checked free first: no GitHub repository of
that name on the account, no DNS record.

**Copied from gaba_excites at 25d74e3**, unchanged:
`src/core/oracle/neuron_hh.json` (NEURON 9.0.2 running its built-in hh
mechanism), `tools/neuron_oracle_hh.py` (which writes it),
`lit/notes/hodgkin1952.md`, the two `lit/sources.json` entries behind them,
the HH gate code as `src/core/reference.ts` (tests only), and LICENSE,
`.gitattributes`, `.gitignore`, `.nvmrc`, `tsconfig.json`. The CSP, the Born
stamp, `_headers` and the deploy runbook follow gaba_excites' pattern, cut down.

**One model, two sets of controls.** x∞ = α/(α+β) and τ = 1/(φ(α+β)) invert
exactly (α = x∞/τ, β = (1 − x∞)/τ), so the switch changes which curves the
student holds, never the model. Considered and set aside for now: making the
x∞/τ view a Boltzmann x∞ with a bell τ fitted to HH. That would change the
model when the switch flips, which is a different lesson ("the modern refit"),
and is on the roadmap.

**The controls.** α/β view: each rate's own constants (A, V0, k) in the form
Hodgkin and Huxley wrote it (linoid, exponential, sigmoid; p. 519). x∞/τ view:
the x∞ midpoint and steepness (pivoting about the midpoint the α/β constants
give), and τ's scale and shift. Each view's edits are kept separately and
applied in a fixed order; at no edit the curves are returned untouched, so the
defaults are the stock model to the bit, not to rounding.

**The notes**, shown when an edit has a simple meaning in the other view:
both rates × c leaves x∞ alone and divides τ by c (what temperature does);
both rates shifted together slide x∞ and τ together; any one α or β constant
moved alone moves both curves; an x∞ edit leaves τ alone and vice versa; τ × c
is α and β × 1/c. Each is a test in `views.test.ts`.

**The simulation.** Voltage clamp is ideal and closed form: at a fixed voltage
each gate relaxes as an exponential, so a step family is a formula and redraws
as fast as a slider moves. Current clamp is NEURON's fixed-step scheme as
gaba_excites runs it: V by backward Euler with the conductances held over the
step, then each gate relaxed exactly at the new V. Measured 2026-10-30 against
NEURON: all 21 sweeps the same spike counts (0 to 280), 912 spikes, worst
error 0.010 ms (one dt). The crossing is interpolated, as NEURON's side is.

**Phone first.** The switch, the plots and the controls are on screen
together at 360×740; the controls panel scrolls on its own. Every button and
slider is at least 44 px (the gate picker and trace tabs 36). Plots are
hand-drawn SVG: a few hundred points each, and owning the drawing makes a
press-and-drag voltage cursor simple (phones have no hover). The stock model
stays in gray under every edited curve.

**Under review, not indexed**: robots.txt disallows all, `X-Robots-Tag:
noindex`, and no sitemap, until the owner approves. Not linked from
gaba_excites.

## 2026-10-30: first deploy, v0.1.1

The owner ran the publish commands from WSL. `gh repo create` had already made
the (empty) repository on an earlier run, and WSL has no `node`, so the deploy
bumped the version and stopped. The bump was undone, `main` pushed, and the
deploy run from Git Bash: v0.1.1, live at hhhero.tonydefazio.workers.dev and
hhhero.tonydefazio.com, both serving the bundle with `X-Robots-Tag: noindex`.
The script's own check of the custom domain was skipped because the
university's DNS still cached the name as nonexistent (it had been looked up
before the record existed); fetched through Cloudflare's edge directly, it
served the deployed bundle. The deploy script now refuses to start without
node and npm, and says to use Git Bash.

## 2026-10-30: m, h and n together; a protocol strip; zoom; American spelling

The owner, after trying v0.1.1: "add the ability to show m, h, and n on the
same display (clicking toggles on off, not switch between)"; "need an easy
horizontal zoom that works on a phone for second row"; "need a row showing
the protocol in the second row"; and "kill the british spellings everywhere".

- **Gates drawn together.** The m, h, n buttons on the curve card toggle which
  gates are drawn (at least one stays on). The m, h, n chips under the plots
  still choose which gate the sliders edit, and choosing one also draws it.
  With all three on, βm (up to about 28/ms) flattens h and n on a linear axis,
  so the rate and τ plots have a **log** switch (off by default; the floor is
  1e-4). End labels are spread apart so none overlaps (`src/ui/labels.ts`,
  tested). The readout lists every drawn gate at the cursor.
- **Protocol strip.** Above the traces, a thin plot of what the experimenter
  commands: the clamp's voltage steps, or the injected current pulse, on the
  traces' time axis. Not shown with the I–V plot, whose axis is voltage.
- **Zoom.** Pinch the time axis, drag to pan once zoomed, double-tap or the
  caption's Reset zoom to return. The strip and every trace on one
  experiment share one view. The arithmetic is pure and tested
  (`src/ui/zoom.ts`); the screenshot check pinches with synthetic touch
  pointers and checks the axis narrowed, the plots below followed, and the
  reset restored it.
- **American spelling everywhere**: "centre" and "grey" were in the UI and
  comments; now "center" and "gray".

## 2026-10-30: zoom with a mouse

The owner, on the university workstation: "can we detect if we're on a desktop
and there are no gestures? click and drag doesn't zoom". No separate desktop
mode was needed: every pointer event says whether it came from a mouse, a
finger or a pen, so the plot answers each in its own way. With a mouse, drag
across the traces to zoom to the dragged window (a shaded band shows it),
scroll to zoom about the pointer, scroll sideways to pan, double-click to
reset. A trackpad pinch reaches the page as a wheel event with ctrlKey, so it
zooms too. Touch is unchanged. The caption shows the mouse hint when the
device can hover with a fine pointer, and the touch hint otherwise. The
arithmetic is in `src/ui/zoom.ts` (`selectView`, `wheelView`), tested; the
screenshot check drags, double-clicks and scrolls with a real mouse.

Two bugs found on the way, both now fixed. Plots started at a placeholder
width and measured themselves after the first paint, so a drag started in
that moment mapped to the wrong times; they now measure before painting. And
the double-tap timer started at time zero, so a press within 300 ms of the
page loading counted as a double-tap and reset the zoom.

## 2026-10-30: stepping through, for teaching from the front

The owner asked for "presentation mode where you can step through the
protocol with fwd and back button. Similar for spike mode with small steps
sub threshold to show threshold", then "need the protocol mode to be editable
for spike mode". The Step switch over the traces shows one sweep at a time,
with forward and back buttons; earlier sweeps stay faded and the axes stay
where the whole family puts them, so nothing jumps. On the clamp it walks the
voltage steps, and the I–V builds a point at a time. On the action potential
it walks a ladder of pulse amplitudes. By default the ladder is built around
this cell's own threshold, found by bisection: even, round steps below it,
then 1% under and 1% over (all or none), then twice threshold (a shorter
delay). The threshold is named only once a pulse crosses it. The Protocol
panel can replace the ladder with your own: first pulse, step size, number of
pulses. Arrow keys and Page Up/Down step too, which is what a presentation
clicker sends.

What counts as firing: a −20 mV crossing after the pulse starts, with the
peak inward INa larger than the pulse. Without the second condition, a big
enough pulse into a cell with no sodium conductance crosses −20 mV passively
and would be called a spike. Code in `src/core/sim.ts` (`fires`,
`pulseThreshold`, `thresholdLadder`, `evenLadder`); tests in
`src/core/steps.test.ts`; the screenshot check steps both experiments, the
custom ladder and the keys.

## 2026-10-30: the clamp family is editable

Asked for right after stepping went live. Protocol now sets the first step,
the last step and the step spacing as well as the hold and step length. The
first step is kept at or below the last, so the family always has at least
one sweep. The clamp slider is called "step spacing" so that it differs from
the "step size" of your own pulse ladder.

## 2026-10-31: a measuring cursor on the traces; INa and IK together

The owner asked whether a cursor measurement could live on the traces
without interfering with zoom, then: "Build it with a toggle to disable, off
by default." The Cursor button in the caption row turns it on. The gestures
split by movement: a tap or click that barely moves (under 8 px) places the
cursor, a press within 22 px of the cursor line drags it, and every other
gesture zooms and pans as before. The tap also reports the height tapped, so
on a clamp family it picks the sweep drawn nearest the tap; that sweep is
bolded and labeled, and in step mode the cursor reads the current step. One
cursor per experiment, shared by every plot on its time axis, like the zoom.
The reading replaces the caption text, so it costs no height on a phone.

A double-tap (or double-click) now has to be two quick presses in the same
place (within 30 px). Before, any two presses within 300 ms reset the zoom,
which would have fired while measuring at two places in quick succession.

Also: "Enable showing both na and k in vclamp mode (make the buttons toggle
rather than switch). Separate the iv button", and "Na and k buttons would
toggle iv plot view too". INa and IK are now colored toggles like m, h and n
(at least one stays on). They choose the currents on the traces and on the
I–V alike; I–V is its own on/off button beside them.

## 2026-10-31: going back to an earlier version

The owner, now that students use it: "Just in case please add a version
selector so the user can revert to a previous version starting with the last
two versions." Each deploy now also builds the two releases before it from
their own "Release v…" commits (a temporary git worktree under `.versions/`,
gitignored, found by `scripts/earlier-versions.ts`) and serves them at
`/v/<version>/`, each with its own CSP and Born stamp. Rebuilt v0.1.3 and
v0.1.4 came out byte-for-byte the bundles that were deployed. The About
dialog's Versions section links to them; nothing is fetched, the list is
baked in at build. A version served under `/v/` says so in a banner with a
link back to the current one; versions built before this change (v0.1.5 and
earlier) do not have the banner, so the back button or the plain address is
the way back from those. The deploy checks each `/v/<version>/` answers 200
and records them in DEPLOYED.md. To keep more than two, change `KEEP` in
`scripts/earlier-versions.ts`.

Two Git Bash traps on the way: it rewrites an argument like `/v/0.1.4/` into
the Windows drive `v:`, so the build runs with `MSYS_NO_PATHCONV=1`, and with
that set, absolute paths stop being converted, so the build uses relative ones.

## 2026-10-31: the pulses stay put while a slider moves

The owner: dragging a parameter in step mode made the injected-current axis
jump; they want to set a pulse just under threshold, then move a parameter and
watch what it does. The "Around threshold" pulses were rebuilt from the cell's
threshold on every slider move, so the pulse itself changed. Now they are built
from the cell as it was when stepping began (or when "Around threshold" is
picked), and a slider changes only the cell. Once the cell has moved, the step
text drops "1% under threshold" (no longer true) and says where the pulses were
set and where threshold is now, with a Re-center button that rebuilds them
around the new threshold. Your own pulses were already fixed amplitudes.

## 2026-10-31: Focus

The owner asked how to collapse tiles so an instructor can focus on the trace
or the curves, then chose a single Focus button over a collapse chevron on each
card. Focus hides the curves card and the traces take its height: on a phone,
fixed heights that still leave a slider on screen (the screenshot check holds
that); on a wide screen, the window's height, so a projector's whole screen is
traces, less a row when Step is showing. The slider panel never hides, since
the point is to move one and watch. Off by default; remembered per device in
localStorage (`hhhero.focus`), so students see what they saw before, and an
instructor's laptop stays as it was left. Collapsing the simulation card
instead, to make the curves big, is not built; it would be the same mechanism.

## 2026-10-31: the tour, g in voltage clamp, and the link home

The owner asked for a quick tour that demos every feature, then: "Make it so
it adapts to new features automatically." So the tour has no list of
features. Each control carries a caption (`tour()` in `src/ui/Tour.tsx`)
beside its own code, and the tour walks whatever captioned elements are on
screen, in page order, acting by kind: a toggle is pressed and released, a
choice (radio, tab) is made and, at the end, put back, a slider gets five +
and five −. Choices wait until everything else on screen has been seen, so
choosing Action potential brings its own controls into the tour. The
screenshot check runs the whole tour and checks everything is back as it
was, and fails on any visible button without a caption: that is what keeps
"automatically" true. One bug found that way: five − presses in one instant
read the same starting value and moved the slider once, so the presses are
spaced.

Asked for "an I / g toggle for clamp mode", and to label the clamp tab
"V clamp" (Spike stays: more salient than "I clamp" before students know
voltage from current clamp). g swaps currents for conductances on the traces
and the I–V, which becomes a g–V (peak gNa, gK at the end of the step). To
keep a phone's header on one row, INa and IK became Na and K (they now
choose a channel, current or conductance), and the row's buttons tightened;
the screenshot check now fails if that header wraps.

The required link back to tonydefazio.com, without the usual arrow (the
owner finds it confusing) and without using vertical space: small, under
the HHhero name in the header, which is already as tall as its buttons; and
in About, "By Tony DeFazio".

## 2026-10-31: the 1952 screen

The owner: "a retro mode with green phosphor like old school mode in gaba
excites ... use the original conventions (with a toggle) and enable a student
to recreate each of the original experiments", by a guided walk ending on the
paper's figure or by being asked to recreate a figure. Advice first, then:
"start with the model paper ... Tracing is fine ... Focus on laptop mode."

What was built. A separate screen (`src/ui/Retro.tsx`, the **1952** button on
wide screens, or `#1952`) so nothing changes under students on the main app.
gaba_excites' Old school palette, the traces in phosphor green with a glow.
A sign toggle: the paper's V (displacement from rest, depolarization
negative) and current (inward positive), both stated on p. 505, and −V
plotted upward as the paper does from Fig. 12 on; or modern. A rig with two
drives, the paper's own: a voltage-clamp step, and a "shock" (V displaced
suddenly with the gates at rest, eqn. 26 with no current, p. 522). Steps are
kept as depolarizations, the paper's words, so only display and typing
follow the toggle. Three figures: Fig. 3 (gK families), Fig. 12 (membrane
action potentials), Fig. 19 (gK and h after the spike). Guided walks set the
rig a step at a time; challenges describe the figure and check the rig, and
when met, show the paper's data over the student's.

The paper's data. Fig. 3's smooth curves are not traced: Table 1 gives each
curve's final gK and τn, and eqn. (11) redraws them exactly (drawn over the
scan they land on the printed lines, which also proves the tracing's
calibration). Its circles are traced (`tools/trace/hh1952_fig3.py`, the
armory/no_peak method: calibrate from tick marks, find circles as enclosed
white holes, keep a review overlay out of git). Holes in printed digits
("88", "38", "6") were first read as points; the overlay caught them. The
PDF is the 2006 archive scan, the copy PubMed Central serves free, from the
owner's Dropbox lit folder; unlike Webster 1991 in no_peak, no subscription
terms attach to it. Fig. 12 needs no tracing for its upper family: those
are the paper's calculations, and the model reproduces them (Table 4's
heights to 0.1 mV, 7 mV fires and 6 does not); its recorded lower family is
on the roadmap.

What the model and axon 17 disagree on, said in the guide rather than
hidden: the model's ḡK is Table 3's standard axon, so its large-step gK
curves sit above axon 17's points. A first draft said gK "starts flat"; at
rest n is already 0.32, so the test showed a milder S (the first 0.1 ms at
about half the steepest rate) and the text now says "slowly, then faster".

Owner review of the 1952 screen, 2026-10-31 (on the Mac, not finished).
Fig. 12's guided walk ran one shock ahead of its text: "A 90 mV shock"
showed 90 and 15, and "7 mV" already showed 6. Each step now shows the
shocks it has named and no more, and a test holds every step that opens
with a shock size to show that shock as its smallest trace (it fails on
fedb708). Still open, for the owner to decide: Fig. 3's walk opens on a
25 mV step, which is not one of the paper's twelve (26 is), and calls the
model's current "the raw record", though axon 17 was in choline sea water
and its records had almost no sodium current. The proposal is a 26 mV step
and the words "the model's current, as an axon in normal sea water would
give it". The review of Figs. 3, 12 and 19 is otherwise still to do.
## 2026-11-02: a Why page, for a viewer who arrives knowing nothing

The owner noticed the site had no "what is this" for a naive viewer. The
header's "?" (About) is now a Why button, and its page opens with the
owner's introduction to action potentials from gaba_excites (`/explainer`
there), quoted as written: its first and third paragraphs and its two
footnotes. The second paragraph, about gaba_excites' own cells (pyramidal,
interneuron, GnRH), is left out because HHhero has only the squid axon.
Then "Where this site fits": Hodgkin and Huxley's experiment, the one idea
HHhero is about (a gate as α, β or as x∞, τ), the 1952 screen, gaba_excites
for whole neurons, and Bezanilla's The Nerve Impulse for the biophysics.
The old About (the conversion, the model and its source, the versions)
follows, with GitHub named in full rather than as "source".

## 2026-11-02: public

The owner: "We should be public." The repository already was; the site
was kept out of search engines while under review. Now robots.txt allows
all crawlers, AI ones included (gaba_excites' policy), a sitemap lists the
one page (the 1952 screen is a hash, #1952, not a page of its own), and the
noindex header and meta tag are gone. The earlier versions under /v/ keep
`X-Robots-Tag: noindex`, so a search lands on the current one. Cloudflare's
managed robots.txt and AI-crawler blocking can override the file; check the
zone after the deploy, as no_peak's robots.txt describes.

## 2026-11-02: the 1952 screen hidden for the deploy

The owner asked to deploy before finishing the 1952 review. Live was v0.1.9,
without the 1952 screen, and this deploy also opens the site to search
engines, so the owner chose to hide it: `SHOW_1952 = false` removes the
header button and the Why page's sentence about it. `#1952` still opens the
screen, unlinked, so the owner can review it on the live site. The
screenshot check opens it by that address when there is no button.

## 2026-11-07: the inactivation protocol

The owner: "inactivation protocol missing or not plotted on IV page". It was
missing: the clamp had one protocol, a step family from one holding
potential. Advice given first: build the protocol once in `src/core/sim.ts`
and use it in the main app now; the 1952 screen gets it later as a third
drive on its rig, for Hodgkin & Huxley 1952c's figures, after the open
review of Figs. 3, 12 and 19 and with the PDFs read for figure numbers. The
owner: "Go".

What was built. The clamp protocol has a kind: "steps", as before, or
"inact": hold, a family of prepulses, then one fixed test step. Each kind
keeps its own settings; Protocol picks between them (the pick sits under
the clamp sliders, because above them it pushed the first slider off a
phone screen in Focus). In inactivation the I–V button becomes h–V: each
sweep's peak gNa at the test step over the family's largest (the same as
peak INa over the largest, one driving force), as dots, over the model's
h∞ (h∞ to h's power, if edited) as a line, with the stock cell in gray.

Defaults: prepulses −125 to −25 mV by 10, each 50 ms, test to 0 mV for
10 ms. 50 ms is more than five of h's slowest τ at 6.3 °C (8.6 ms), and h∞
at 0 mV is 0.003, so the test step's peak is set by h at the end of the
prepulse. Tested (`views.test.ts`): for the stock cell the dots are within
0.02 of h∞ at every prepulse (0.013 at worst; at 20 °C, with h², m², and a
quarter of ḡNa too); with τh ×10 the 50 ms prepulse leaves them more than
0.1 apart, and a 500 ms prepulse brings them back. The note under the plot
says exactly that much.

Sampling. Plot draws every sample, so the inactivation sweep samples every
0.02 ms near each command change and through the test step, and about every
0.5 ms late in a prepulse (m has settled; h and n are slow): a 500 ms
prepulse stays under 2500 points. The step family's sampling and values
are unchanged to the bit (checked against the previous `clampFamily`).

One change to the step family's g–V: peak gNa is now read in the step
alone. It was the largest over the whole sweep, so a step below the holding
potential showed the hold's gNa as its peak.

Owner review on the dev site: "K is selected but not shown on inact plot".
h–V drew sodium alone, whatever the toggles said. Now Na and K follow their
toggles there too, and K is gK at the end of the test step over the
largest: within 0.01 of 1 at every prepulse (tested, with several edits),
because IK = ḡK nᵖ (V − EK) has no inactivation gate. The note says so
when K is drawn.

Asked at the same time: the recovery time between sweeps. There is none to
set: every sweep, in both protocols, starts from the steady state at the
holding potential, as if the cell rested indefinitely between sweeps.
Recovery from inactivation (two pulses, a varying interval between them)
is a protocol of its own, not built.
## 2026-11-07: a dev site, for review before a release

Students in Les Satin's ephys class are using the live site; the owner: "we
must not interfere", then asked for "a second dev website so I can review
before deploy". Built: `npm run deploy:dev` (scripts/deploy.sh --dev)
deploys the checked-out branch to a second worker, hhhero-dev, at
hhhero-dev.tonydefazio.workers.dev. It has its own config,
`wrangler.dev.jsonc`, with its own name and no routes, so it cannot reach
the live worker or hhhero.tonydefazio.com. No version bump, no Release
commit, no earlier versions, nothing written to DEPLOYED.md. The page says
"Dev preview of <branch> @ <commit>, for review: not the live site", and
asks not to be indexed three ways (meta tag, X-Robots-Tag on every path,
robots.txt Disallow), so a student's search cannot land on it. Anyone with
the link can open it; Cloudflare Access could put a login in front, set up
in the dashboard if wanted.

The banner is one line, so on a phone the plots and controls stay where
they are. On a wide screen a banner used to land in the page grid's body
row and push the content out of place; the earlier-version banner on /v/
had the same fault. A banner now gets a row of its own.

Considered and set aside: Cloudflare's preview URLs on the live worker
(`preview_urls` is on). They avoid going live too, but every upload gets a
new address, awkward to bookmark or send to a reviewer.

## 2026-11-07: the clamp protocol switch, one tap from the traces

The owner: "In vc mode need an easy access switch to act/inact. Note that
we'll add time dependent inact and recovery eventually." The pick moved
from the Protocol panel to the voltage-clamp card's header, a joined
switch (Act | Inact; Activation | Inactivation on a wide screen) drawn like
the formulation switch so it does not read as a third tab. The Protocol
panel keeps the sliders for whichever protocol is on. On a phone the clamp
header is now two rows by design (the tabs; then the switch and Na, K, g,
I–V), and the screenshot check holds it to two. It had wrapped at 360 px
for a while, unplanned, and the check had been failing on it.

Room: the second row on a 360 px phone has space for about one more short
segment. Onset of inactivation and recovery make four protocols; when they
come, the switch needs its own row or shorter names.
## 2026-11-09: the inactivation paper

The owner found the PDFs of Hodgkin & Huxley 1952a (116:449, currents
carried by sodium and potassium) and 1952d (116:497, the dual effect:
inactivation). Both are now in `lit/sources.json` (DOIs and PMIDs checked
against PubMed) and in `lit/pdf/` on the Mac, uncommitted. 1952d does not
change the model: the model paper's h was fitted to it, and its h∞ and τh
still agree. Its first form of h is a steady-state curve with a time
constant (eqn. 1, a Boltzmann with a 7 mV slope), which is the x∞, τ view
this site is about. The Fig. 19 walk now ends on its two-pulse experiment:
recovery from inactivation measured at τ ≈ 12 ms at 4.5 °C, against the
model's 10.4 ms, with a test. Its other figures (conditioning then test,
the steady-state curve, two pulses) need a clamp of more than one step;
see the roadmap.

## 2026-11-09: vitest 4

`npm audit` reported 6 warnings (3 moderate, 1 high, 2 critical), all from
vitest 2.1.9 and the second Vite (5.4.21, esbuild 0.21.5) it carried for
tests. None shipped: the site is built and served by the app's own Vite
6.4.5. vitest 4.1.12 shares that Vite, so the second copy is gone and the
audit is clean. Only the test runner changed: Vite, esbuild, React, the
React plugin, wrangler and TypeScript are at the same versions, so the
deploy's rebuilds of the earlier releases are unaffected. The suite,
including the NEURON check, passes unchanged.
## 2026-11-09: a protocol builder

The owner, after the inactivation paper: "a general protocol builder (~5
epochs?), rather than 'we're missing one, let's add one'", on the main screen
too, with current clamp and a mode toggle. `src/core/protocol.ts` writes a
protocol as pClamp does: up to five epochs, each a level held for a time,
either of which can change by a fixed amount from sweep to sweep; the first
epoch is the hold. One protocol type serves both modes: a level is a command
potential in voltage clamp and an injected current in current clamp.
Voltage clamp stays a formula (each gate relaxes exactly within an epoch,
from where the last left it), and the stock protocol is the old step family
to the bit; the stock current-clamp protocol is the old pulse to the bit, and
`freeRun` is now a wrapper over the same integrator (`runInjected`), so the
NEURON test still covers it. The I–V reads a chosen epoch and plots it
against whatever changes from sweep to sweep, so the same plot gives h∞
(Inactivation) and recovery (Recovery). Stock protocols: Steps, Inactivation,
Recovery and Tails in voltage clamp; Pulse, Two pulses, Anode break and Long
step in current clamp. Each preset's sentence is tested
(`protocol.test.ts`); Two pulses and Long step were tuned to the model
(at 6.3 °C a second 20 µA/cm² pulse fails until about 13 ms).

On the phone the panel shows one epoch's sliders at a time, picked by its
letter, with the presets and the mode below, so a slider stays on screen
with the traces in Focus. "My own" pulses are gone: a protocol with several
sweeps is stepped sweep by sweep, and with one sweep Step still walks pulses
up to threshold and across it, now by scaling the protocol's pulse (the
epoch furthest from the hold, downward for anode break). The step text says
"Sweep" where it said "Step". Not yet on the 1952 screen.

## 2026-11-09: the two lines joined

Two sessions built protocol work apart: on the mini (7 Nov, branch
`inactivation`: the dev site, the inactivation protocol with h–V, the
Act | Inact switch) and on the Mac (9 Nov: the general protocol builder,
vitest 4, the inactivation paper). The dev site and its rule ("features go
to a branch; main stays what is live") never reached GitHub's main, so the
Mac session pushed its work to main. With the owner's go-ahead, main was put
back to v0.1.10 (5d8b21c), the Mac's work kept as `mac-nov9`, and the two
joined on this branch.

One protocol system, the builder. The 7 Nov inactivation protocol is its
Inactivation preset, sampled the same way (each epoch from its own start,
sparse late in a long prepulse), and a test holds it to sim.ts's
`clampFamily(DEFAULT_INACT)` to the bit, so the 7 Nov tests and notes still
describe what the screen shows. A protocol that sweeps a prepulse ahead of
the measured epoch is drawn as h–V, with the 7 Nov plot and note. The
header's Act | Inact picks the Steps or Inactivation preset; on a phone the
clamp header is two rows, as decided 7 Nov. Changed from 7 Nov: switching
Act and Inact starts the chosen protocol fresh rather than keeping each
one's edits, because a protocol is now one set of epochs. Recovery and
onset of inactivation, which 7 Nov expected to join the switch, are
presets in Protocol.

## 2026-11-11: the time course of inactivation, and the class is over

The owner: "we also need time course of inact. not sure how to organize
this as this is already very busy. maybe the buttons for time course can
flip from act to inact, and same for act/inact curve?" Built as a grid on
the two controls the clamp header already has: Act | Inact picks the
process, and the curve button picks time course (off: the traces) or
voltage dependence (on). Act: the step family, or its I–V. Inact: Onset,
a prepulse to −57 mV held 0 to 50 ms then a test to −21 mV (Hodgkin &
Huxley 1952, J Physiol 116:497, Fig. 1: a small prepulse, so no sodium
current flows during it), or h–V on the 7 Nov prepulse-level protocol. In
Inact the curve button changes the protocol as well as the plot. No new
button; the phone row is unchanged.

On the Onset traces each sweep's test peak is a dot, and a dashed line is
an exponential from the first peak to the last with τh at the prepulse's
potential (6.8 ms at −57 mV, 6.3 °C). The peaks do not sit on h itself:
the prepulse also raises m (m∞ is 0.13 at −57 mV), so every peak after the
first is about 2% larger than h alone gives; their time constant is τh to
three figures. Tested at 6.3 and 20 °C, as currents and conductances:
every dot within 2% of the line. Recovery, which lengthens a gap at rest
ahead of the test, gets the same dots and line, rising, with τh at rest
(within 0.7%).

The owner, the same day: "classroom use is over. we're safe to play in the
real site". The rule that kept main equal to the live site while the class
used it is suspended, so this releases from main.

## 2026-11-11: the experiments, in two pairs

The owner, on v0.1.11: "i don't understand the controls. there's two sets
one at the top and another in the protocols section. what does onset mean?
may reorganize: voltage dependence vs time dependence. voltage dependence
has act and inact. time dependence has inact and recovery". Three things
chose one experiment: the header's Act | Inact, the curve button (which in
Inact also changed the protocol), and the Protocol list; and "Onset" named
nothing a student knows.

Now the header alone picks, in the owner's two pairs: voltage dependence,
Act and Inact (the step family and the prepulse family; the I–V / h–V
button shows the curve instead of the traces; Inact opened on h–V until the
owner found that a surprise, so now only the button turns the curve on), and
time dependence, Inact and Recovery (the time course drawn on the traces,
so no curve button). The lit one is the protocol as it stands: an edit under
Protocol unlights all four. Protocol lists only what the header does not
(Tails, and the current-clamp protocols). The preset "Onset" is "Inactivation
vs time"; its id stays `onset`.

The phone header stays two rows, which the fit checks require: the trace
buttons (Na, K, g, curve) moved up beside the tabs, 319 of 326 px, and the
experiments take the second row (CSS order, not DOM order, so the tour and
the keyboard still go tabs, Step, experiments, traces). Wide, one row, with
the pair labels shortened to Voltage and Time so Focus still fits 900 px.


## The page opens on the spike (2026-11-23)

The owner: "i'd like the app to open in spike mode, with the 9 pulses coming
automatically about 0.5 sec apart. the default window length in spike mode
should be 30 ms".

The page now opens on Spike with Step on and plays the stock ladder, one pulse
every 500 ms, stopping on the ninth. The first touch, click, key or wheel ends
the playing, so it never moves a trace under someone's finger; with reduced
motion it does not play. The stock Pulse is 30 ms instead of 40: its threshold
and every spike time on the ladder are the same at both lengths. The other
current-clamp protocols keep their own lengths.

The owner, on the dev site: "current/density y-axis should be fixed. also
default into focus mode". The current axis now spans the stock spike and every
pulse the protocol can show, so it holds still while the pulses step; it grows
only if an edited cell's current would leave it. Focus is on unless a device
turned it off, under a new storage key so a choice saved when Focus started off
does not carry over. The tour lifts Focus while it runs, because the curve
controls it must show are hidden in Focus, and restores it afterward.

The owner: "maybe ghost the currents too like Vm". The I view now keeps the
earlier sweeps' INa and IK, faded in their own colors, behind the current one,
as the V plot does.

The owner, on the fixed current axis: "now it looks like there's no current
until the spike", asking for a toggleable, autoscaling inset, and then: "do not
change the main view. this is an addon", with Vm and Im on a double y axis. The
Inset button, off by default, floats one plot over the late, flat part of the
main traces. Vm is on the left, net ionic current (INa + IK + IL) on the right,
rest lined up with the baseline current. Both axes fit the largest pulse that
does not fire, and hold from pulse to pulse so the growth toward threshold
shows; a spike runs off them. Im leaves out the capacitive current, because the
total membrane current only mirrors the injected pulse.

## Released (2026-12-08)

The owner: "release the spike work, keep 1952 hidden". The spike opening, the
fixed and ghosted currents, Focus by default and the inset went live as one
release, fast-forwarded from `open-in-spike`; `SHOW_1952` stays false. The two
questions left open on the dev site (should Step turn off when leaving Spike for
V clamp; should the g view get the fixed axis and ghosts) are still open.

## American spelling, checked on the write (2026-12-08)

The owner's rule is American English in everything new. A rule a session must
remember is not a control, so the estate's hook is vendored here:
`tools/spelling/american_on_write.py`, wired in `.claude/settings.json` before
every Write, Edit and Bash call. It refuses only a write that adds a British
spelling; existing text, data files and quoted words keep theirs.

## Step off on leaving the spike; g like I (2026-12-08)

The owner answered the two questions left open: "yes step turns off on
transition. yes g gets both".

Leaving Spike for V clamp, from the header or from V clamp in the Protocol
panel, now turns Step off, so the clamp opens on its whole family. This is a
deliberate exception to one control, one effect, by the owner's choice. Going
back to Spike does not turn Step on. The tour's own press of V clamp leaves
Step alone, as its press of Focus is not the reader's choice.

The g view now has what the I view has: a conductance axis that spans the
stock spike and every pulse the protocol can show, so it holds still while the
pulses step, and the earlier pulses' gNa and gK faded behind the current one.
The screenshot check holds both, and checks that Step is off after the switch.

## The 1952 review resumes: Fig. 3 at 26 mV (2026-12-08)

Asked whether to take the open proposal (Fig. 3's walk on a 26 mV step, one
of the paper's twelve, instead of 25, and "the model's current, as an axon in
normal sea water would give it" instead of "the raw record") and to fix three
display faults seen in the wide screenshots, the owner said "go ahead".

Fig. 3's walk and the start rig now use 26 mV, and the tests behind the walk's
sentences hold them at 26. The display: the steps field wraps, so the paper's
twelve steps all show (the screenshot check fails if the field hides any); end
labels on the 1952 screen are spread 15 px apart, not 12, for its larger
glowing font (`labelGap` on Plot; the main app keeps 12); and they carry an
outline in the screen's own black, so a label over a trace stays readable.

On this branch `SHOW_1952` is true, for the owner to walk Figs. 3, 12 and 19
on the dev site. It goes live only on the owner's go after that review.
