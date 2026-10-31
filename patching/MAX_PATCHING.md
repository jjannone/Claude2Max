# Max Patching Reference

> For an overview of the functional roles a Max patch is built from — which kind of object does which job — see `patching/PATCH_ANATOMY.md`. This file is the principles and the pitfalls; that one is the map.

**Read this file before constructing or editing any patch.** It contains all patching principles, presentation guidelines, documentation rules, and common pitfalls.

---

## An Identifier Scoped to a Container Carries Its Container — Binding Rule {!core}

When an identifier is unique only *within* some container, any structure that
holds identifiers from more than one container must key on **container plus
identifier**, never the identifier alone. A flat map keyed on the bare name
silently merges entries that were never the same thing, and it merges them
without complaining — the write succeeds, the count comes out plausible, and
the damage is somewhere else in the file.

That silence is the whole danger. An operation like this reports how much it
did, not whether it was right, so "restored 183 boxes" reads as success whether
the 183 went to their own boxes or to strangers'.

**In Max, a box id is scoped to its own patcher.** `obj-5` exists in the root,
in every tab, and in every subpatcher, and those are different boxes. So
anything that walks nested patchers and remembers boxes — a differ, a restore,
a merge, a comparison against another version of the same file — keys them by
their path: the chain of boxes that contains them, plus the id.

For instance: restoring a help file's layout from its committed copy, keyed by
id alone, wrote one tab's geometry into another tab's boxes. It reported 183
boxes restored and looked like it had worked; `butter_comment.maxhelp` went
from 0 overlapping boxes to 53. Re-keyed by path, the same restore put 181
boxes back and returned the file to 0. (2026-09-22.)

The same scoping holds for everything else Max keeps per patcher rather than
per patch — a scripting name (`varname`), a `pattr` name, a `pv` variable — and
the rule covers those as it covers ids, because the property that matters is
the scope, not which kind of name it is. It is the mirror image of *Every
Global Name Inside a Copied Thing Is Per-Instance* in `CLAUDE.md`: that rule is
about a name that reaches further than intended, this one about a name treated
as if it reached further than it does.

**The recognition signal** is building a dict, set or lookup keyed by an
identifier inside a function that also recurses into nested scopes. At that
moment, ask whether two containers could hand you the same key — and if they
could, put the path in it.

**A companion habit, which is what actually caught this one:** verify a bulk
edit by measuring a property of the result, not by reading the count the edit
reports about itself. Overlapping-box count before and against the committed
version was the measurement here; a diff, a checksum, or a test would serve the
same purpose. A number the operation prints about its own work cannot tell you
the work was correct.

## A Stack of Bound Controls Is One Block, Not a List — Binding Rule {!layout}

When several controls bound to the same object are stacked in a column — a run
of `attrui`, a set of number boxes, anything the operator reads down — lay them
out as one solid block: **each row sits 1 pixel below the last.** One pixel is a
hairline — enough that two rows do not fuse into one shape, far too little to
read as a gap. Anything more is a visual separator, and the eye uses a separator
to group things whether or not a grouping was meant, so an evenly-spaced column
silently says "these are unrelated items in a list" about controls that are one
surface. Space belongs *between* groups, where it marks a real boundary, and a
header comment names what each block is (see *Group Bound Controls by Function,
With Headers*).

That also gives a layout pass a rule for telling the two apart: a gap **larger
than one row** is deliberate and is left alone; anything smaller is closed to
1 pixel.

For instance, the `attrui` columns in `butter_keys.maxhelp` were on a 28-pixel
pitch with boxes 22 pixels tall, so six pixels of patcher showed between every
row. They are now 1 pixel apart in four labelled blocks, and each tab's
attributes read as the control panel they are. (John, 2026-09-22.)

The recognition signal: writing a `y` step for a column that is larger than the
box height. That is the moment to ask whether the extra pixels are marking a
boundary or just habit.

## Many Cords to One Place Share One Path — Binding Rule {!layout}

When a block of controls all feeds the same destination, do not let the cords
fan out individually. **Route them along a shared trunk so they read as one
segmented cord**: give every patchline the same elbow points, so the long run is
a single line with a short stub off each control, instead of N diagonals crossing
the same space. One connection is being made — one control surface driving one
object — and the drawing should say that once rather than N times.

**The route is three straight segments, never a diagonal.** Each cord leaves its
outlet going straight **up or straight down** to a shared height, turns once and
runs **straight horizontal** to a point **directly above the destination inlet**,
then drops straight in. Because a column of controls shares one x, every
vertical stub lies on the same line and every horizontal run lies on the same
line, so the whole bundle draws as one segmented cord with the controls hanging
off it.

In a `.maxpat` this is the patchline's `midpoints` field, a flat list of elbow
points `[x1, y1, x2, y2, …]` (C74's own `jit.mo.func.maxhelp` and
`jit.mo.fieldmask.maxhelp` use it). The two bends are
`[columnX + 3, runY, inletX + 3, runY]` — a port sits about 3 pixels in from its
box's left edge, and `runY` a dozen pixels above the destination. 55 cords across
six tabs of `butter_keys.maxhelp` are routed this way; `tools/attrui_layout.py`
applies both this and the 1-pixel stacking to any patch. (John, 2026-09-22.)

The general principle outlives the mechanism: **when one relationship is drawn
many times, draw it once.** The recognition signal is a fan of cords leaving
adjacent boxes for the same inlet.

**The same holds when the destination is a send.** A group of nearby boxes
feeding one `s NAME` shares **one** `s NAME`, reached by one routed path. One
`s NAME` under each box is the same relationship drawn N times, just with boxes
instead of cords. Repeat a sender only for sources in *different places* in the
patch (see *A send/receive name is a channel, not a wire*). The test is whether
the sources sit together: together, one send; apart, one send each.

**Related short messages sit side by side in a row, not stacked.** `first`,
`next`, `prev` and `last` are one idea, and a row of four small boxes reads as
one control. Each cord drops a short way to a shared horizontal run under the
row, then runs along it to a point above the send and drops in. Only the
direction differs from the column case: the stubs are vertical and the run is
horizontal. Stack messages in a column when each one is long, or when each one
is its own idea. (John, 2026-09-24, with an MCT of exactly that row feeding one
`[s TO_TABLE_COLL]`.)

## Neighbours That Feed One Receive Share One Send — Binding Rule {!layout}

Boxes that sit close together and all reach the same `r NAME` go through **one**
`s NAME`, placed under them and reached by one routed path. Never give each of
them its own `s NAME`. Several senders to one name draw the same relationship
again for every box, and they fill the space under the group with boxes that say
nothing new. A second sender belongs only to a source somewhere else in the patch,
where a cord to the first one would cross the patch (*A send/receive name is a
channel, not a wire*). The test is distance: together, one send; apart, one send
each. This is the paragraph above, *The same holds when the destination is a
send*, given its own heading so it is found.

For instance: the `butter_keys` help file gave each colour chip's `prepend` its
own `s COLORS_TAB`, eight of them, because the chip-layout rule (rule 17 under
*Help Files*) said so for one day. They are now one `s COLORS_TAB` under the
column. The same was true of `DOTS_TAB`, `LOOK_TAB` and `PADS_TAB`. (John,
2026-10-04: "this should already be a rule".) The recognition signal: typing
an `s NAME` whose name is already on a box within a hand's width.

## Always Verify Against Max Documentation — Never Guess

Max is not consistent in its terminology, implementation, or formatting. Attribute names, types, value ranges, and defaults vary unpredictably between objects and even between related objects in the same family. What works for `jit.gl.text3d` may not work for `jit.gl.text`. An attribute that takes a symbol in one object takes an int in another. A value that seems obvious (`align center`) may be silently ignored because the type is wrong (`align 1`). There is no reliable pattern to reason from — the only safe source is the documentation for that exact object.

**Before using any Max object — including its attributes and messages** — look it up in the Max installation's reference files. This applies to the object itself, not just its attributes. Familiar-sounding names (`max`, `min`, `clip`) can refer to completely different things in Max than you expect.

**Step 1 — Verify the object exists and does what you want.** Use `REFPAGE_CACHE.lookup(name)`:
- If it returns `None`: the object does not exist. Stop. Find the correct object name.
- If it returns inlet/outlet counts that don't match your expectation: wrong object. Check the digest.
- Then read the `<digest>` from the refpage XML to confirm the object's purpose matches your intent.

```python
from spec2maxpat import REFPAGE_CACHE
import xml.etree.ElementTree as ET

r = REFPAGE_CACHE.lookup('clip')          # check exists + I/O counts
path = REFPAGE_CACHE._find_xml('clip')
digest = ET.parse(path).getroot().find('digest')
print(digest.text)                         # "Limit numbers to a range" — correct
```

**Step 2 — Verify attributes.** For every attribute you intend to use, answer all of the following from the documentation before writing code:

- **Does this attribute exist on this exact object?** (not a similar object, not a related family)
- **What is its type?** (`int`, `float`, `symbol`, `list` — this determines how to send it)
- **What are the valid values?** (enum integers? float range? specific symbols?)
- **What is the default?** (so you know what "no change" looks like)
- **Is it settable via message, or only at object creation via `@attr`?**
- **Are there any known silent-failure modes?** (wrong type → ignored with no error)

**Where to look** — all of these are in the Max installation at `/Applications/Max.app/Contents/Resources/C74/docs/refpages/`:
- `jit-ref/jit.gl.text.maxref.xml` — Jitter GL objects
- `max-ref/<object>.maxref.xml` — core Max objects
- `msp-ref/<object>.maxref.xml` — MSP signal objects
- Help patches: `/Applications/Max.app/Contents/Resources/C74/help/`
- Snippets: `/Applications/Max.app/Contents/Resources/C74/snippets/`

Use `grep` to search these files directly. A 30-second grep is always faster than three rounds of wrong guesses.

---

## Reasoning About Max — From Specific to General

When learning something specific about Max, immediately ask: **what category does this belong to, and does the property apply to all members of that category?**

Max has two distinct contexts that look similar but behave differently:

| Context | Format | Examples |
|---|---|---|
| **Stored attribute** (.maxpat JSON) | `[x, y, w, h]` | `patching_rect`, `presentation_rect` |
| **Runtime message / response** | `[x1, y1, x2, y2]` (two corners) | `getrect` response, `window_rect` notification |

The mistake to avoid: learning something about a runtime message and applying it to a stored attribute (or vice versa). These are different categories and the property does not transfer between them.

**General rule**: whenever you encounter a new Max attribute or message involving geometry, first determine which category it belongs to, then apply the property for that category — not the other one.

In the rare case where a specific instance violates a category rule, **document the exception explicitly** — name the object/attribute, state the rule it breaks, and note any known reason. An undocumented exception will be re-learned as a surprise every time.

This pattern of reasoning applies broadly in Max patching:
- Outlet indices are **0-based from the left** — true for all objects universally; no need to verify per object.
- `trigger` fires **right-to-left** — true for all `trigger` objects; if you know it for one, you know it for all.
- jit.gl objects share a **named render context** — if two objects share a context name, they render in the same world; apply this transitively when reasoning about visibility and draw order.

---

## Max .maxpat Internals {!core}

- **Z-order**: In the `boxes` array, **earlier items draw in front and take the click**; later items sit behind. To put an object visually on top of others — a transparent button over a comment — declare it *before* them. Max writes the file the same way: a newly made box is in front, and Max saves it at the start of the list. Panels are kept behind by `background: 1` (the background layer) and by the converter placing every panel last. Tested in Max by John, 2026-10-04 (`patches/max-behavior-tests/`, tab 1): of two overlapping panels and two overlapping buttons, the one listed first drew in front in both views and got every click in the overlap. This bullet said the opposite from 2026-09-09 until then. That flip rested on the shootout title buttons, which took clicks only after being moved behind their comments, and on a panel declared after its controls that painted over them. The buttons are explained by comments: a comment in a locked patch lets clicks through (John, 2026-10-04), so a button under one still gets the click, and the first failure had some other cause. The panel has not been explained.
- **@bubbleside** (comment bubble arrows): `0=top, 1=left, 2=bottom, 3=right`. The arrow appears on that side of the comment, pointing outward. Use `"bubble_bgcolor"` (not `"bgcolor"`) for bubble background color.

---

## Patcher Tabs — Several Patches in One Window {!core}

Max can show subpatchers as tabs of their parent window. It is a patcher-level feature, not an object, and it is how every Cycling '74 help file is built (the `basic` and `?` tabs of `metro.maxhelp` are two `p` boxes in the help file's root). The mechanics, read from shipped files and the `thispatcher` refpage (2026-09-12):

- **A `p` box becomes a tab when its inner patcher dict carries `showontab: 1`.** The tab's title is the subpatcher's name, the text after `p`; a name with spaces is quoted, `p "1 Key sends"`, exactly as `p "all messages"` in `jit.avc.maxhelp`. Tabs appear in box order.
- **The root patcher carries `showontab` and `showrootpatcherontab`.** With `showrootpatcherontab: 0` the parent itself is not a tab and the window shows only the subpatcher tabs; help files ship both keys at 0 on the root. Set `showrootpatcherontab: 1` when the parent has content of its own to show.
- **Each tab is an ordinary patcher**, with its own patching view, presentation view, `openinpresentation`, rect, and lock state. A tab that opens in presentation shows its controls; unlock and leave presentation to see its wiring.
- **`thispatcher setactivetab <name>`** switches to the tab whose subpatcher has that name (refpage: "the active tab may be changed by passing the setactivetab message followed by the name of the subpatcher as displayed on the tab itself").
- **In a Claude2Max spec** the keys travel in `patcher_extras`: `"patcher_extras": {"showontab": 1}` on a `p` box's `patcher` sub-spec, and `{"showontab": 0, "showrootpatcherontab": 0}` on the root. `convert` writes them; `sync` mirrors them back, on the root and inside each nested sub-spec. A tab subpatcher with no `inlet` / `outlet` boxes should declare `"inlets": 0, "outlets": 0, "outlettype": []`, or the converter gives the `p` box one of each.
- **The window opens at the ROOT patcher's size, so the root must be as big as the largest tab.** Every tab is drawn in that one window; a root smaller than a tab opens that tab cut off, however carefully the tab itself was sized. Cycling '74's help files make the root exactly as wide as their tabs and 26 px taller, for the tab bar (`metro`, `umenu`, `kslider`, `mtof`, `jit.cellblock`, measured 2026-09-24). In a spec that is the root's `width` and `height`: the largest tab's width, and its height plus 26. The verifier reports a smaller root as `tab-window-too-small`. For instance, every Butter_tools help file shipped with a 700 × 400-ish root around 1000-wide tabs and opened too small, until John said so (2026-09-24). The same holds for any patch: it opens at the size stored in it, so size that to what the reader must see first.
- **Not the same thing as the `tab` / `live.tab` objects.** Those are selectors inside one view. The rule that separates the two is `CLAUDE.md` > *Several Views in One Window: Patcher Tabs, Not bpatchers*.

For instance: `what_is_midi_for_max.maxpat` (John's Brooklyn College MIDI examples) is a root with ten `p "<n> <name>"` boxes, each inner patcher `showontab: 1`, root `showrootpatcherontab: 0`; opening it shows a ten-tab window and nothing else.

## Help Files — How a Help File Teaches {!core}

A help file teaches by being used, not by being read. The reader clicks, watches what changes, and learns the object from the object itself. Every rule about help files follows from that. These principles come from John's corrections, collected here (John, 2026-10-03). Points 4 and 5 are read from the shape of Max's own 973 help files. Cycling '74 has not been found stating them as an aim.

1. **The patch is its own documentation.** What the words say, the boxes show. An attribute named in a comment gets an `attrui` (`CLAUDE.md` > *If You Mention an Attribute, Show It*). A value that flows passes through a display on the cord, so the reader watches the data instead of trusting a description (*Put the Display in the Path*).
2. **Learning by clicking.** A control whose setting has a visible effect shows it the moment it is clicked; a demo that works off-screen teaches the reader that the object is broken. Some important settings change nothing on screen, and they are shown all the same, with a label that says what they change (*Demos, Help Files, and Test Patches Must Demonstrate Functionality Visibly*).
3. **The object teaches itself.** Show what the object does through its own arguments, attributes and messages. Every helper box is one more thing to learn that is not the object (*Don't Add an Object That Duplicates What an Object Already in the Patch Does*).
4. **Related things together.** `basic` comes first and shows the object with little around it. After that, a tab holds a whole area of the object, with the functions that belong together side by side, rather than one small idea per tab.
5. **Explanation lives in one place.** Short notes sit beside the boxes they describe. The full description goes in the refpage, which the help file's header reads.
6. **Order and grouping are part of the lesson.** Controls are grouped by what they affect, under a header (*Group Bound Controls by Function, With Headers*). A list keeps the same order and numbers everywhere it appears (*Every Copy of a List Shows the Same Order and the Same Numbering*).
7. **Plain words, in Max's own vocabulary.** Flow words are Max's (*Describe Flow in the Target Environment's Own Directional Vocabulary*). Code style marks only what the reader could type (*Code Style Marks What the Reader Could Type*).

### The Form of a Help File — Binding Rules {!core}

These came from a review of the eleven Butter_tools help files against Max's 973 (2026-10-02), approved by John on 2026-10-03. Each of John's earlier help-file corrections had been fixed one at a time after he opened the file; these rules aim to get the form right before that.

1. **Start from the host's own template.** When an application ships a template for a kind of file, begin there. Max ships `C74/help/resources/template.maxhelp` and the scripts it uses. Measured over Max's help files: the root holds `js helpstarter <name>` (934 of 973) and a `jsui` running `helpname.js` with `jsarguments` `<name>`, which draws the title. The first tab is `p basic` (varname `basic_tab`), which opens with a `jsui` running `helpdetails.js` that draws the refpage's digest and description. The last tab is `p ?` (varname `q_tab`), left empty in the file. Tabs between are lowercase and unnumbered (`appearance`, `mc`, `advanced`). **Butter_tools help files keep that form but draw the header with `butter_comment`** instead of `helpname.js` / `helpdetails.js`: the object's name as a heading and its digest and description below (rule 10).
2. **Refpage before help file.** `helpdetails.js` and `helpargs.js` read the object's refpage through `max.getrefdict`, and the converter and verifier read it too. So the description is written first in `<name>.maxref.xml`, and the tools read it there. An object with no refpage gets one before its help file is made. A `butter_comment` header cannot read the refpage, so its text is typed in, copied from the refpage's digest and description; when one changes, change the other in the same edit.
3. **Fewer, fuller tabs; keep related functions together.** Group everything that belongs to one area of the object on one tab: a set message with its clear, a colour with the attribute it colours, a value with the queries that read it. Do not split closely associated functions to meet a box count, and do not give a tab to something another tab already shows. A tab may hold far more than Max's median of 13 boxes; the limit is a laptop screen (about 1000 × 800), and the layout must stay readable. A tab that cannot be laid out readably in 800 px may grow taller, up to 1000, and the reader scrolls; that is better than cramming it or splitting what belongs together (John, 2026-10-04, for the crowded tabs that rule 21 left). (John, 2026-10-03, after the first remake gave butter_keys 21 tabs: "don't be this limited per page — you are producing too many tabs and splitting closely associated functions.")
4. **Short comments beside the boxes; prose goes in the refpage.** Max's tabs carry a median of 16 words of comment. A comment names what a box does or what to try. Why it works that way belongs in the refpage.
5. **`basic` is the object working with the least around it.** One instance, its inputs above, its output visible below, and something happens on the first click.
6. **One skeleton for every first draft.** A builder makes the template form, so every help file starts the same. After the first draft, the help file is edited and synced like any patch (`CLAUDE.md` > *Never Use `convert` Unless It Is Specifically Needed*).
7. **A help file is a draft until John has opened it.** Hand it over with a click list for each tab: each control, and what should visibly change.
8. **Check what can be checked without Max.** The verifier's `help_file_form` rule checks any patch whose tabs include `basic`: `basic` first and `?` last, lowercase unnumbered tab names, a header at the top left of every tab, no tab wider than 1000 or taller than 1000 (rule 3 says when one may pass 800). It also stops asking help-file tabs for a presentation view, since they are read in the patching view as Max's are. For Butter_tools, `tools/help_form.py` reports after each build which refpage attributes and messages no tab shows, and names a missing refpage.
9. **The help-file rules live in this section.** A new rule about help files goes here, or is linked from here.
10. **Longer text is a `butter_comment`; short labels stay `comment`.** In a Butter_tools help file, the header, any comment longer than a short line, any comment on several lines, and any comment that needs formatting inside it (code style, bold, a list) is a `butter_comment`, written in Butter Markdown (`Butter_tools/docs/BUTTER_MARKDOWN.md`). A one-line label beside a box stays a plain `comment`. (John, 2026-10-03.)
11. **Every attribute and message an object has is shown somewhere in its help file**, even where Max's own help files leave some out. Group them by what they do. Anything that fits no group goes on a last topic tab named `other`, before `?`. An attribute that holds a list (one value per node, say) gets an `attrui` too, so the reader can see it change. (John, 2026-10-03.)
12. **An outlet that can send a series of messages also feeds a `print`**, even if it does not always send one. A readout shows only the last message, so a reply to `bang` or `getnode` that comes out as many lines looks like one. Wire that outlet to a named `print` as well, and say in the label that the full list is in the Max Console. Values that always arrive together print as one line: for instance pitch and velocity go through a `join` (pitch to the left inlet, which fires last) into one `print`, so the Console reads as the music and takes half the lines. When the outlet runs by itself (a clock, a playing video), put a `b.gate` in front of the print, opened by a `toggle` that loads off and is labelled "print to the Max Console", so the Console does not fill the moment the help file opens. **The gate is Max's own `gate`.** A one-outlet gate opened by a toggle is all the job needs, and a wrapper doing a plain object's work is one more thing to learn that is not the object (rule 3 above, *The object teaches itself*). The general form: use the plain Max object wherever its plain behaviour is all that is needed, and bring in a `b.` wrapper only where its extras are the lesson. Until 2026-10-30 this rule said the opposite, a `b.gate` wherever one exists, so the package would show its own objects working; John reversed it ("don't use b.gate for a simple (1 outlet) gate"). `gate` is 54 px wide, so its data inlet is 44.5 px in. (John, 2026-10-03; the gate added the same day after the butter_chop and jit.butter_crop remakes would have flooded the Console; `b.gate` 2026-10-04 to 2026-10-30.)
13. **Every tab with a `print` has a utilities corner.** In the tab's lower right corner, as far into the corner as the boxes and cords allow, 10 px from both edges. When content already fills the corner, the tab grows (up to 800 px) so the panel sits under it, rather than moving up beside it; only when that is not enough does it move left. On a background panel: a `utilities` heading and a `; max clearmaxwindow` message box, with no label: the message says what it does. A message box starts a new line after every semicolon, so it is two lines tall (Max's userguide, *Controlling Max with Messages*, lists `clearmaxwindow` as "Clear the Max Console"). No `button` in front of it: a message box is clickable in a locked patch. More utilities will be added to the same corner. (John, 2026-10-03; "as far into the corner" 2026-10-04.) For Butter_tools, `help_form.utilities_corners` places it on the saved file, after the cords are laid out, so it can avoid them too.
14. **Background panels only where a tab cannot be read without them.** Most tabs need none; the utilities corner has its own. Where a tab holds several areas that spacing and headings cannot separate, a panel behind each shows where one ends and the next begins. Each panel is on the background layer (`background: 1`) and the tab's background is locked (`bglocked: 1`), so a panel never gets in the way of editing (*Presentation panels live in the background layer*, below). Use one only where it helps the reader find their way; a simple tab needs none. (John, 2026-10-03.)
15. **Columns of controls are stacked and routed as one path.** A column of `attrui` or message boxes feeding one object sits 1 px apart, and its cords share one routed path into the object (*A Stack of Bound Controls Is One Block, Not a List* and *Many Cords to One Place Share One Path*, above). For Butter_tools, `help_form.build` runs `tools/attrui_layout.py --messages` after every build. (John, 2026-10-03, after the remakes dropped the routing the first-draft builder had done.)

16. **Space separates groups of messages.** Messages that do one job sit together, and a gap separates one group from the next, so the reader sees where a group ends without reading every box. A row that holds several messages side by side gets more space under it than a single message does: its cords run along that space to the column's line (`tools/attrui_layout.py`, `UNDER_ROW`). (John, 2026-10-04.)
17. **A colour is set with a `b.colorpicker` chip, laid out as a tight column.** Wherever a help file sets a colour, a chip shows the colour and opens the colour window. With `compatibility 0` it sends r g b a, 0.-1., into `prepend <colour message>` and on to the object. A message box with typed numbers is kept only where the exact values are the lesson, for instance a "back to the defaults" message. **Each chip sits right beside its `prepend`, 2 px to its left, as one row, and the rows stack 1 px apart.** The cord from a chip to its `prepend` is hidden: the chip's outlet is at its bottom left, so that cord could only loop back up into the inlet beside it, and chip and `prepend` read as one control. This is the one cord a help file hides (`CLAUDE.md` > *Never Hide Patchcords or Boxes*). **The `prepend`s share one `s` under the column**, and their cords drop straight down the column's line into it, never one `s` per row (*Neighbours That Feed One Receive Share One Send*, above). Where the right side of a tab is crowded, put the column under the `attrui` column, with space above it. For Butter_tools, `help_form.build` runs `tools/chip_layout.py`, which also fixes a saved help file. (John, 2026-10-04, replacing the same day's layout of a chip above its `prepend` and an `s` per column.)
18. **No message box repeats what an `attrui` already does.** When an `attrui` sets every value an attribute can take, message boxes that set the same values add boxes and teach nothing more. For instance, `showslidervalues 0` to `4` beside the `showslidervalues` `attrui`. Keep a message box only for what the `attrui` cannot show: a message that is not an attribute, or a form of the value the `attrui` does not offer. (John, 2026-10-04.)
19. **Show each thing once, and show what makes each form different.** When two messages or controls can do the same thing, a demo of that shared thing shows it once. Each further demo shows what only that form can do. For instance, `on 1` and `1 1` both open outlet 1 on `b.gate`, so showing both teaches nothing twice. What only `on` does is take several outlets or a range (`on 2-4`), and what only the two-number list does is take its state as data, so a toggle into `prepend 4` drives outlet 4. Rule 18 is one case of this. (John, 2026-10-04.)

20. **Cords are white at 20% opacity, set once for each patcher.** Every patcher in a help file, the root and each tab and subpatcher, carries `patchlinecolor 1. 1. 1. 0.2` (the patcher refpage: "Sets the default color for patch cords"), so every cord, including one added later by hand, takes it, and no cord carries a colour of its own. Max's own templates (`templates/*.maxpat`) save it on the patcher the same way. Whether MSP and Jitter cords follow it has not been checked in Max. `help_form.color_control_cords` sets it after every build and removes any per-cord colour. (John, 2026-10-04: first white at 80% opacity on each cord, then 20% opacity as one patcher setting.)

21. **Labels on a jagged stack go to its left, right-justified.** A stack is a column of boxes on one left edge that feed one inlet. It is jagged when its boxes differ in width. Labels on the right of a jagged stack start at a different x on every row and read as a ragged list. On the left, with `textjustification 2`, all as wide as the widest and ending 8 px before the column, they line up on one edge, beside the box each one names. A stack whose boxes share one width (a column of `attrui`) keeps its labels on the right. Width is measured in the font the comment is drawn in, not estimated. For instance, butter_table's `cellblock` tab: `selmode`, `select 0 3`, `1 5`, `dump`, `clear 2 1` and `set 2 1 5 out of 19-tET` with their labels on the left. When a tab has no room on the left because another column sits beside the stack, that column moves under the demos and the tab grows taller (rule 3); a group that fits beside the stack once its labels are on the left can stay beside it. For Butter_tools, `tools/jagged_labels.py` moves the labels, `tools/move_under.py` moves the other column, and `tools/attrui_layout.py` keeps a left label with its row when it restacks a column. (John, 2026-10-04, with two screenshots of that tab.)

22. **Long text gets room.** A message box that holds a sentence runs as far right as the tab allows: to 20 px from the tab's edge, or 8 px before a box to its right. It then wraps to as few lines as it can, so the reader sees the text, not a narrow block of it. A message that already fits on one line keeps its width. An `attrui` whose value is text (an attribute of type symbol in the refpage, such as the text itself, a font name or a send name) is widened the same way, so its value can be read. Long messages also get space between them: a message box of more than one line, or one wider than 300 px, sits 8 px from the box above and below it instead of 1 px, because each is its own thing to read, not one row of a control surface (rule 15). For Butter_tools, `tools/wide_messages.py` widens the boxes and sets their height from the lines their text wraps to, measured in the box's own font; `tools/attrui_layout.py` (`TEXT_GAP`, `LONG_LINE`) sets the space. (John, 2026-10-04, on the butter_comment help file. The 8 px beside a wide one-line message extends what he asked for multi-line ones.)

23. **A candycane stack starts with colour 1.** Where a help file sets the colours an object cycles through (`candicane2` to `candicane8` on `multislider`, and the same on any object that copies it), the stack starts with a chip for colour 1, under that object's own name for it, even when the same chip already appears elsewhere on the tab. For instance butter_arpui's colour 1 is `fgcolor`, so its `look` tab has an `fgcolor` chip beside the other colours and a second one at the head of the step colours. Without it the stack reads as 2 to 8, and the reader has to guess where the first colour is set. On `multislider` itself colour 1 is `slidercolor`: its refpage lists `candicane2` to `candicane8` and no `candicane1`. Do not add a `candicane1` message to an object; name colour 1 as the object already does. (John, 2026-10-04.)

24. **A box in a saved file takes the form Max itself saves, never the name you would type.** A package's `init` file turns a typed name into an object (`max definesubstitution b.gate v8ui @filename b.gate.js @border 0`, `max define butter_presetfit v8 butter_presetfit.js`), and that substitution runs when the name is typed into a box, not when a file loads. So a saved object box whose text is the bare package name says "No such object" the moment the file opens, while the same name typed in a new patch works, and the two look identical in the Console. Write the box as Max saves it: a `v8ui` box with `filename` (and `border 0`) for a `definesubstitution` name, and `v8 <file>.js` as the box text for a `define` name. Max's own files do this: every `b.gate` in a help file John has saved in Max is a `v8ui` box, and Jitter Tools saves its `max define jit.fx.pattern` as `v8 jit.fx.pattern.js`, never as the name. For Butter_tools, `help_form.print_gate` writes the `v8ui` form, and a scan of the package on 2026-10-29 rewrote the bare names in `butter_scalesearch.maxhelp`, `butter_table.maxhelp` and `butter.pcm~.maxhelp`. (John, 2026-10-29, after `butter_presetfit.maxhelp` opened with `b.gate` and `butter_presetfit` both missing.) The recognition signal: writing a package object's typed name as the `text` of a `newobj` in a spec or a `.maxpat`.
25. **The first tab is the simplest page, and on it every cord is seen on its own.** The `basic` tab is where a reader meets the object, so it holds one plain use and nothing else: the object, what feeds it, what it feeds, and a few bubble comments saying what to expect. Its cords are drawn straight from outlet to inlet, each visible by itself: no shared segmented path, no `s` / `r`, no column routed as one line, no report block or print gate (the Console gets what the object posts). Boxes stacked into one inlet are staggered a little, about 20 px, so their cords do not lie on one another. The routing that tidies the other tabs (`attrui_layout`, `elbow_cords`) leaves this tab alone. The other tabs keep the stacked columns and routed paths of rules 15 and 17, because they show many controls and the lined-up cords are what keep them readable. For instance: `butter.presetfit.maxhelp`'s basic tab, after John's own test patch (2026-10-30): the presets file straight into a `preset` on the left, the same file through `butter.presetfit` on the right, four dials under the preset, three bubble comments. (John, 2026-10-30: "very simple and clear, no overlapping cords".) The recognition signal: a basic tab with a routed cord, a send, or a readout column.

The other rules that bind a help file, collected for reference: the window opens at the root's size (*Patcher Tabs — Several Patches in One Window*, above); demos must address what is drawn; controls are grouped under headers; an attribute that is mentioned is shown; text contrasts with its canvas (*An object that draws its own text takes its colour from the patch, not from a constant*, under *Presentation View Design Principles*); a `preset` binds by message after load (`CLAUDE.md` > *Link Objects by Name After the Patch Has Loaded*).

### An Object's Top-Level Mode Is on Every Tab — Binding Rule {!core}

Some objects have a mode that changes what everything else on the object does. When an object has one, every tab of its help file shows that mode and lets the reader change it, usually with an `attrui` cabled to the object. A tab that only works in one mode says so in its header, and still carries the control to switch out of that mode. (John, 2026-10-03.)

The reason: a reader who arrives at a tab in the wrong mode sees controls that do nothing, and nothing on screen says why. Showing the mode on every tab makes the state visible where the reader is looking. Letting them switch out of it lets them see what the mode does by comparing it with the others, and stops a tab from leaving the object stuck.

For instance: `kslider`'s `mode` is Monophonic, Polyphonic or Touchscreen (refpage). A tab on held chords sets Polyphonic, says "Polyphonic mode" in its header, and keeps the `mode` `attrui` so the reader can drop back to Monophonic and watch the chord collapse to one key. `filtergraph~`'s `edit_mode` picks lowpass, highpass, bandpass and the rest (refpage); every tab shows it, and a shelving-filter tab names the shelf modes and still lets the reader pick another type.

These two are examples, not the list. The rule covers any object with a mode of this kind. The recognition signal: an attribute or message whose value changes what the object's other controls mean.

## Max Patching Principles {!core}

Design-level principles derived from real patch evolution — patterns that recur across patches and should be applied proactively.

### Ramp audio changes always; ramp visual changes unless a cut is meant
**Audio:** ramp every change to a level or other audio setting, even by a few milliseconds. A sudden jump in a signal makes an audible click; `matrix~`'s refpage says its connections "can include a ramp time to avoid clicks." **If the object already ramps, use its ramp and add none of your own** (John, 2026-10-04). `gain~` and `live.gain~` ramp to each new value over their ramp time, `selector~` crossfades when `ramptime` is above 0, and `matrix~` ramps each connection. A `line~` in front of one of these is a second ramp doing the first one's job (see `CLAUDE.md` > *Prefer an Object's Own Attribute Over an Adapter Chain*). Use `line~` where nothing downstream ramps, for instance into a `*~`.

**Video and graphics:** ramp a change between two states unless a hard cut is what the piece wants, because a cut is a legitimate choice in video. Use `line 0.` for Jitter and GL float values, and `bline` for bounded ranges. For instance, "fade to black" as `== 0` → `$1 1000` → `line 0.` → the colour message, instead of a direct toggle. (John chose this split on 2026-10-04; the rule used to say any hard cut "reads as a bug".)

### Decouple human-readable labels from internal values
Controls should output human-readable labels that get translated to internal values downstream, never the reverse. This applies to any selection UI — buttons, menus, toggles. For instance: quick-select buttons output `live`, `2sec`, `4sec`; a `route` or `coll` downstream maps those to the numeric indices the rest of the patch needs. This lets you rename or reorder options without rewiring.

### Make selection state visible at the control, not just in the data
When a group of controls are mutually exclusive, the active one should be visually distinguished without relying on the user to track state mentally. In Max, `spray N` fans a signal to N outlets; send distinct `bgcolor` messages to each button — active gets highlight color, others get default. This is the idiomatic pattern for radio-button feedback.

### Set draw order explicitly — never rely on implicit ordering
Any time multiple visual elements occupy the same space, assign their render order explicitly rather than relying on patcher box order or arrival time. In Max/Jitter, `@layer` sets GL draw order: layers draw from low to high, so background objects get the lower number and foreground objects a higher one. But `@layer` works only on objects with `@depth_enable 0`. Depth testing is on by default on every GL object and overrides the layer value. So each layered object needs both attributes, `@layer N @depth_enable 0` (`jit.gl.layer` already loads with depth testing off). Box position in the patch does not determine what renders in front. (Source: Max's userguide, *Depth Testing and Layering*; details in the Jitter compositing pitfall below.)

### Always provide a generative fallback for external media inputs
Any input that requires external media (camera, movie file, image) should have a generative fallback — `jit.noise`, a blank `jit.matrix`, or a `loadbang`-initialized default — so the patch produces visible, non-crashing output when no external source is connected. This is essential for testing and for graceful live performance recovery.

### Prefer objects designed for interactive use in live contexts
When choosing between objects with overlapping capabilities, prefer the one designed for the actual use context. For media playback in live or semi-live settings, `jit.playlist` (drag-and-drop loading, queuing, loop control) is a better fit than `jit.movie` (programmatic control). The more interactive-ready object saves wiring and handles edge cases the simpler one requires you to patch around.

### Group objects by what they act on, not by what they do
Objects that all operate on the same data belong together — in the same subpatcher or spatial cluster — even if their individual operations differ. For instance: crop, zoom, rotation, and offset all transform the same matrix; they belong in `p TRANSFORM`, not scattered across the top level. The organizing question is "what does this touch?" not "what kind of operation is this?" This makes signal flow readable and makes functional units easy to bypass or isolate.

### Every control must initialize to a known state on patch load
A control with nothing feeding it reopens at its own default, not at the value it had when the patch was saved, and it sends nothing at load. A `number` set to 7, a `flonum` at 3.5, a `live.dial` at half, a `umenu` on its third item and a `toggle` turned on, with Max's default settings, all came back at 0, 0., 0., the first item and off after a save and reopen (John, in Max, 2026-10-04, `patches/max-behavior-tests/`, tab 5). So its state is known, not undefined. What can go wrong is that the control shows its default while the objects it feeds hold something else, because nothing was sent. This section used to call an uninitialized control "a source of undefined state"; that was wrong. Two exceptions keep a value across a save. First, some objects save what they hold with the patch: `playlist~` and `jit.playlist` keep their clips, `filtergraph~` keeps its filter, `itable` keeps its table, `function` keeps its breakpoints, and `textedit` keeps its text (John, 2026-10-04). Content and value are separate: a `umenu` keeps its items, but its selection goes back to item 0. Keeping a value is not sending it: a `textedit` shows its saved text at load but sends nothing until Enter (see `CLAUDE.md` > *Don't Use `[textedit]` for Set-Once Configuration*). These are for instance, not the whole list: objects that hold content, not a single value, are the ones to suspect. Check any other object's refpage and help file before relying on it. Second, any object in parameter mode can store a start value: the parameters refpage says that with **Initial Enable** checked "the UI object can store an initialization value", set by **Initial**. Without it, a `live.dial` reopened at 0 like the rest.

So give a control a `loadmess` (or `loadbang` → `message`) when the patch should start at a value other than the control's default, or when something downstream must receive the starting value at load.

It is not owed when the control's default is the right start and nothing downstream needs it sent. A toggle that should start off needs no `loadmess 0`: a toggle starts off and sends nothing until it is clicked. A number box whose only destination already holds the value as a creation argument (`[+ 12]`, `[metro 250]`) needs no `loadmess` either; the argument is the initial state, and the box exists to change it later. Adding an init object in those cases duplicates behavior the patch already has (see `CLAUDE.md` > *Don't Add an Object That Duplicates What an Object Already in the Patch Does*). The verifier's `control-init-on-load` style note skips both cases (since 2026-09-16); where it still fires, treat it as a prompt to check, not as an order to add a `loadmess`.

---

### Signals sum at an inlet — do not add `+~` to mix them — Binding Rule {!core}

Every signal cord that lands on the same signal inlet is added there. The `+~` refpage states it for its own inlets — "All signal inputs to a single inlet are summed" — and it holds for every MSP object, including `s~`, `*~`, `selector~` inputs, `dac~` / `ezdac~` and `record~`. So a `+~` whose only job is to combine two or more signals before the next object is an extra box, an extra cord, and a wrong lesson for a student (that mixing needs an object). Run the cords straight into the destination. Keep `+~` for what it does that summing at an inlet cannot: adding a constant (`+~ 0.5`), or a sum the patch needs as its own named signal for more than one destination. This is the signal-rate case of *Don't Add an Object That Duplicates What an Object Already in the Patch Does* (CLAUDE.md). For instance: reverb-shootout's source bus uses seven `+~` boxes (`sumA_L/R`, `sumB_L/R`, `mono_sum`, `outL/R`) to combine the player, the live input and the test signals, and the wet and dry paths — every one can go, with the cords landing on `s~ SRC_L` / `s~ SRC_R`, `*~ 0.5` and `live.gain~` directly. (John, 2026-09-08.)

### Live input always has a mute, and it loads muted — Binding Rule {!core}

Any patch that takes sound from a microphone or line input (`ezadc~`, `adc~`, `mc.adc~`) gives that input its own mute in the presentation — a `toggle` labelled *live in* driving a `*~` (0 / 1) or a `gate~` on the input's signal — and the mute is **closed when the patch opens**. `ezadc~`'s own button is not a mute: it switches the whole DSP chain on and off, and once audio is on the microphone is live, into whatever the patch does with it — reverb tails, feedback into a room, a recording. An open microphone with no switch is the one thing a student cannot see coming and cannot undo quickly. The default is muted because the operator can always open it deliberately; the reverse costs a feedback howl. Initialise it the way every control is initialised — the toggle starts at 0 and a `loadmess 0` is not needed (*Don't Add an Object That Duplicates…*). Mark it in the presentation next to the input object. For instance: reverb-shootout's `ezadc~` sums straight onto the source bus, so the room's microphone is in the reverb the moment DSP starts. (John, 2026-09-08.)

## Max Patching Knowledge

- **Sub-Hz `cycle~` is the canonical slow LFO.** `cycle~` accepts arbitrary float frequencies down through fractional Hz: `cycle~ 0.11` (one cycle every ~9 seconds), `cycle~ 0.31` (~3 s). No need to pre-scale, build LFO-from-`line~` chains, or reach for `phasor~ + lookup~`. Useful for very slow modulation of volume, filter cutoff, panning. Keep `cycle~` (signal-rate) when modulating a signal-rate parameter; only step down to control-rate (`cycle~ 0.11 → snapshot~ 50`) when feeding a control-only destination. (Source: `!SHAKE!` (Vinczius), 2026-05-03 c74 projects analysis.)
- **For perceptually-linear amplitude fades, use a dB-mapped slider with a `select 0 → 0.` short-circuit at the silence end.** A linear slider mapped to amplitude sounds drastic at the bottom and underwhelming at the top — human loudness is closer to logarithmic. The cookbook pattern: `slider 0..-60 → dbtoa → number/line~ → *~`, with a `sel -60 → 0.` branch that forces literal silence at the bottom (because `dbtoa(-60dB)` ≈ 0.001, audibly soft but never zero). For a one-object replacement, **`gain~` does all of this internally** (dB-mapped UI + interpolation + true-silence handling) and is the right answer for any volume control unless you specifically need raw `*~` access. (Source: Max Cookbook MSP envelope chunk.)
- **The poly~-ready abstraction template uses BOTH `inlet`/`outlet` AND `in N` / `out~ N` / `in~ N`** — the same patch then works as a regular subpatch (loaded via `p`) OR as a `poly~` voice without modification. A `p` parent reads the `inlet`/`outlet` boxes; a `poly~` parent reads the `in`/`out`/`in~`/`out~` boxes. Wire both to whatever serves the same data inside the abstraction so either parent receives the same behavior. Equally important: every `inlet`/`outlet` carries an explicit `comment="(<type>) <description>"` attribute (e.g. `comment="(float) peak amplitude"`, `comment="(signal) FM tone"`) which surfaces as a tooltip in the parent's Inspector. (Confirms the existing CLAUDE.md inlet/outlet labeling rule as standard Max practice. Source: Max Cookbook `subpatch-suitable-use-poly` / `FMsynth~.maxpat`.)
- Use `loadmess` → `unpack` to distribute multiple init values to separate controls on patch load.
- When a source produces stereo output, preserve both channels through the entire chain to `dac~`/`ezdac~`. Don't merge to mono. `live.gain~` handles stereo natively (2 signal inlets, 2 signal outlets).
- **Every patch or snippet that plays audio has a `live.gain~` just before the output.** The reader needs to set the volume before anything reaches their speakers, and the meter shows whether sound is coming out at all. That holds for a two-box example as much as for a finished patch. By default make it a long horizontal one: `orientation` 1 (the refpage's "Horizontal") and about 300 × 47 px, where the meter is easy to read and the fader has room for fine moves. C74's own help file draws horizontal ones 211 × 47. (John, 2026-09-27.)
- Set patcher `width` and `height` large enough to contain all objects without scrolling, including info comments. Leave margin below the lowest object. **It is the view the patch opens in that must fit.** A patch with any presented box opens in presentation (the converter sets `openinpresentation` then), so its window is sized to the presented boxes and its patching view may scroll; a patch with none opens in patching view, and that is what must fit. The verifier's `box-off-canvas` reports one finding per patch with the window size the view actually needs — a WARNING when the operator's presentation is cut off, STYLE for the patching view. *For instance:* on 2026-09-16 every effect shootout opened in a window shorter than its presentation — `reverb-shootout` is 1444 × 852 around a presentation 1183 px tall, so its last 22 boxes sat below the fold.

  **In a tabbed patch the view that opens is a TAB, so the root's own boxes are the wrong thing to measure.** The window is the root patcher's `rect`, and the tabs draw inside it — a root sized to fit its own handful of boxes opens a window too small for every tab in it. Size the root from the tallest tab (plus the tab strip, about 34 px), capped at a height that still opens whole on the smallest screen the patch is for; the one or two longest tabs then scroll, which is what C74 does too — `metro.maxhelp` is root 573 × 510 around tabs of 484, and `butter_keys.maxhelp` root 700 × 560 around tabs up to 814. **The verifier does not catch this**: `box-off-canvas` measures each patcher against its own boxes, and a root whose nine boxes fit its rect is reported clean however tall its tabs are. *For instance:* `butter_comment.maxhelp` opened 207 px tall — the height of its header, tab row and index comment — while its tabs ran from 450 to 1243 px, so every tab showed a header and the top of one demo. (2026-09-22.)
- `dialog` object (text-input prompt): `inlets=2, outlets=3`. Outlet 0 outputs the entered text as a symbol. Use `route symbol` after it to filter for the symbol type; then `prepend parsetarget` (or similar) to route to a v8 handler.
- **`playlist~` is a UI object, not a `newobj` — `maxclass: "playlist~"`, 1 inlet, 5 outlets.** In a spec write `"type": "playlist~"` and nothing else: since 2026-09-15 neither its ports nor its size need an override. The converter reads 1 inlet, 5 outlets and `outlettype: ["signal", "signal", "signal", "", "dictionary"]` from `playlist~.maxhelp` (`SPEC_REFERENCE.md` > *UI classes: where the converter gets ports*), and an explicit `size` is no longer required — since 2026-09-15 the converter reads 350 × 240 from `playlist~.maxhelp` when the spec gives none (`SPEC_REFERENCE.md` > *UI classes: where the converter gets default size*); give one only to override that. Outlets 0–1 are the two audio channels (stereo by default — `@channelcount` sets how many, and changing it clears the clip list), outlet 2 is a signal carrying the playback position (its integer part is the index of the playing clip), outlet 3 emits `start N <clipname>` / `done N <clipname>`, and outlet 4 emits a dictionary in response to `getcontent`. Because it is a UI object it draws a waveform per clip and **accepts dragged audio files directly** — put it in the presentation view so the operator can drop files on it. Messages: `append <path> [<slot>]` adds a file (a bare `append` with no args opens a file chooser when clicked in a locked patcher), `clear` removes every clip, `remove <n>` removes one, `next` plays the next clip. **`int` indexes clips from 1, and `0` stops playback** — so a random clip picker is `random <n>` → `+ 1`, and a stop affordance sends `0`. (Verified against `msp-ref/playlist~.maxref.xml` and 34 `playlist~` boxes across Max's shipped help patches, all unanimous on 1 inlet / 5 outlets. An earlier version of this bullet said `outlets=3 (sig audio, sig position, int state)`, and `SPEC_REFERENCE.md`'s commonly-wrong-outlet-count table listed 3 as correct with 5 as the mistake — both were backwards.)
- `umenu` items in `.maxpat` format are stored as a flat token array with `","` as item separators: `["item", "one", ",", "item", "two"]`. Set via `attrs: {"items": [...]}` in the spec.
- **Prefer `jit.world` over `jit.gl.render` + `jit.window` for video/GL display.** `jit.gl.render` + `jit.window` is semi-deprecated. Use `jit.world @floating 1` (or add `@title "..."` / size args) to create a self-contained render context and display window. Send a `jit_matrix` directly to `jit.world`'s inlet to display it — no `jit.gl.layer` or explicit render-trigger chain needed for simple matrix display. For GL compositing with `jit.gl.layer`, create the context by naming it: `jit.world ctx @floating 1`, then `jit.gl.layer ctx` will render into it automatically. Spec with `inlets: 1, outlets: 1, outlettype: ["bang"]`.
- `jit.world` window size: send `getrect` to inlet 0; response `rect x1 y1 x2 y2` (two corners, not x/y/w/h) comes out the **rightmost outlet** (not outlet 0). Spec the object with 3 outlets (`outlettype: ["", "bang", ""]`); connect outlet 2 to a `route rect` to filter the response. Compute width = x2−x1, height = y2−y1.
- **`record~` always restarts at the buffer head when toggled — for circular overdub, drive `count~` + `poke~` from `groove~`'s sync output instead.** A common live-looper attempt wires `record~` to a `groove~`-played buffer expecting overdub to write at the current playhead. Each `record~ 1` resets to sample 0; mid-loop overdub becomes destructive. The fix is to make `count~` (configured with the buffer's sample-length) the master write-clock driven by `groove~`'s sync, with `poke~` as the writer — `count~` has no internal "should I restart?" state, so the write index follows playback exactly. (Source: Cycling '74 forum, "Circular looper overdub with record~ always resets to beginning".)
- **Canonical full-feature live-looper architecture: `accum 1 → wrap 0 length` cycling index in `gen~`, with fades on the audio inputs (not on indices) for click-free record/overdub.** Build the cycling sample index inside `gen~`. Use `splat~` for interpolated writing and `wave~` for reading. The non-obvious move is to place fade-in/out envelopes on the **input audio** to record/overdub, not on the buffer indices or read/write positions — this avoids click artifacts more cleanly than crossfading sample-index logic. For undo, maintain a parallel buffer and copy in chunks (not in one shot) to avoid CPU spikes. (Source: Cycling '74 forum, "Live Looping in 2025 - Object suggestions for a novice".)
- **For variable-speed `groove~` playback, smooth the rate-control signal with `slide~` rather than `rampsmooth~`.** `rampsmooth~` produces edge-artifact discontinuities near zero-speed transitions; `slide~`'s gradual smoothing avoids them. The shape: `controller → zmap -60 60 -3 3 → slide~ 100 → groove~ rate-input` (zmap clips and rescales, slide~ provides asymmetric attack/release). The distinction generalises beyond `groove~` to any signal-driving control where direction-reversal smoothness matters. (Source: Cycling '74 forum, "vinyl scratch, help with eliminating clicks?".)
- **`phasor~ → delta~ → <~ 0` is the canonical signal-rate "fire once per cycle" trigger.** `delta~` outputs the per-sample difference; on a `phasor~` this is small-positive most samples but *negative* at the wrap-point. `<~ 0` produces a one-sample pulse exactly at the wrap — no scheduler jitter, no `sel` chain. The companion `edge~` does the same job for any `<~`/`>~` source. (Source: Cycling '74 forum, "phasor~ > function sequencer question".)
- **Smoothed preset interpolation via `function → buffer~ → play~`**: store the interpolation curve as `function` breakpoints, `dump` → `peek~` populates a named `buffer~`, then trigger `start 0 $1 N` on `play~` for variable-speed playback. Gives sample-accurate, click-free preset transitions with arbitrary curve shapes (linear, S-curve, sigmoid) — more flexible than `line~` for anything other than linear ramps. Use `sampstoms~` to convert buffer length back to ms when changing the domain. (Source: Cycling '74 forum, "Smoothed Preset Interpolation with line envelope".)
- **Mass-spring-damper physical modelling via `jit.phys.body` + `jit.phys.barslide` + `jit.phys.spring`: N bodies + N-1 springs = N-mode resonant string/bar.** The position output of each `jit.phys.body` feeds a `live.gain~` for audification. `resetquat 0 0 0.7071 0.7071` rotates the barslide constraint 90° (default is vertical); `loadmess 50` / `loadmess 0.9` set spring-strength and damping respectively. (Source: Cycling '74 forum, "Mass-Spring-Damper Model".)
- **`uzi N 0 → peek~ NAME → if $f1 >= $f2 then $f1` is the canonical non-realtime buffer scan for min/max/peak detection.** `uzi N 0` walks every sample index 0..N-1; `peek~` reads the corresponding sample; a running comparator accumulates the maximum. Use for buffer normalization, peak detection, and RMS computation outside the realtime path. The same pattern works inside `gen~` via a `for` loop in a `codebox`. (Source: Cycling '74 forum, "How to find minimum and maximum values in a buffer".)
- **`cpuclock → - 0.` is the canonical Max pattern for measuring elapsed wall-clock time between two events.** `cpuclock` outputs the current time in high-precision milliseconds; subtracting two snapshots gives the interval. Cleaner form: `t f → cpuclock → - $1` for explicit before/after capture. Use `mstosamps~` to convert to samples. Useful for performance profiling, beat-tracking, and swing-quantization. (Source: Cycling '74 forum, "Report Elapsed Sample Time Between Two Events".)

### Jitter / GL knowledge

- **Two `jit.matrix NAME` boxes with the same name share a single memory allocation** — Jitter's `pv`/`v` equivalent for matrices. One subpatcher writes into a named matrix; another reads from it without any patchcord between them. Crucial for scrolling buffers (write to cell 0 here, read the entire matrix elsewhere), record/playback (one writer, multiple readers), and any "global matrix" shared across subpatchers. Naming convention follows the project's ALL CAPS rule: `jit.matrix SCROLLME 1 float32 100`. (Source: Max Cookbook, `bidirectional-jitmatrix-scroll`.)
- **`jit.matrix` is a general-purpose multi-dimensional data buffer — it is not video-only.** Plane = "channel" or "axis" (planes 0/1/2 for x/y/z is canonical), `dim_x` × `dim_y` = "length" × "row-count" or whatever 2D structure fits the problem. Read/write with `setcell` messages; bulk-read columns via `jit.submatrix` + `jit.spill`. Cookbook stores 18 xyz GL points × 1800 frames in a single `jit.matrix 3 char 18 1800` and plays them back with `srcdimstart 0 N, srcdimend 17 N` to step through frames. Faster and more memory-efficient than `coll`/`zl`/JS arrays for large numeric datasets (sequencer state, particle systems, FFT bins).
- **Cheap blur via downsample-then-upsample-with-interp**: `jit.matrix 4 char 16 12 → jit.window @interp 1`. Massively cheaper than a Gaussian or convolution. Send the source through a tiny destination matrix (16×12 in the cookbook example), then let the display window or a downstream `jit.matrix @interp 1` upsample back to full size with bilinear interpolation. The downsampling discards detail; the interpolation blurs it back to fill the original area. Tunable: smaller intermediate matrix = stronger blur. (Source: Max Cookbook video patterns.)
- **`jit.catch~ @mode 0` (default) emits irregular matrix `dim`** that overrides downstream graph settings (visible as flickering or sudden resolution changes in `jit.gl.graph` / oscilloscope visualizers). Use **`@mode 2 @framesize N`** for a stable, predictable matrix size per output. (Source: Cycling '74 forum.)
- **Order-Independent Transparency in Max 9 requires `jit.gl.pbr` attached to *every* transparent shape AND `@transparency 1` on `jit.world`.** Only one of the two is not enough; OIT is the union of the per-shape PBR pass and the world-level transparency flag. Without both, transparent shapes z-fight or render in the wrong order. (Source: Cycling '74 forum.)
- **Full PBR transparent-render stack (Max 8.3+):** `jit.gl.pbr @gamma_correction 0` on every transparent shape + `jit.world @transparency 1` + `jit.gl.skybox @gamma_correction 0` + `jit.gl.environment @file <hdr>.exr` for image-based lighting + `jit.gl.pass @fxname gamma @quality hi` as the final post-process. Without `@gamma_correction 0` on each shape, gamma double-corrects and colors are wrong. `@locklook 1 @tripod 1` on `jit.gl.camera` keeps the view-target stable while orbiting. (Source: Cycling '74 forum, "Max 8.3 Jitter Features".)
- **Shadows on `jit.gl.multiple` only work when `jit.gl.material` is connected DIRECTLY to the multiple, not through a `jit.gl.node`.** Wiring through a `jit.gl.node` silently drops the shadow attribute. Counter-intuitive — most students expect that anything node-routable is materially equivalent — but here it isn't. (Source: Cycling '74 forum.)
- **`jit.gl.multiple` ignores per-instance alpha when `@lighting_enable 1`.** The default lighting shader doesn't sample the per-instance alpha attribute. The canonical fix is a custom shader (`multshade.jxs` or similar) that reads `vertex.color.a` from the per-instance attribute stream. The workaround is feature-stack-specific — there is no universal drop-in patch; whatever else you're using on the same `jit.gl.multiple` (textures, normal maps, shadows) determines what the shader has to declare. (Source: Cycling '74 forum.)
- **For instanced GPU rendering with multiple `jit.gl.buffer`s, the working pattern is one buffer per *named inlet* of `jit.gl.mesh`, NOT multiple buffers on the same inlet.** Each inlet declares its attribute (`position`, `normal`, `color`, custom...); each `jit.gl.buffer` outputs to one inlet. Trying to multiplex multiple buffers onto one inlet either produces undefined data or silently drops all but the last. Output cadence between buffers must be round-robin per frame. (Source: Cycling '74 forum.)
- **Texture patchcords are not connections — they are attribute-set operations on the receiving object's `texture` attribute, and the attribute persists after the cord is deleted.** Removing the cord does not unset the attribute; the receiving object continues to render the last-received texture. To clear, ACTIVELY replace it: connect a different texture source (or an empty `jit.matrix` / `jit.gl.texture`) to overwrite the attribute. Symptom: "I deleted the connection but the effect is still there" — that's a stale texture attribute, not a residual cord. (Source: Cycling '74 forum, "Vsynth Package".)
- **The canonical Jitter layer-compositing trio: `@layer N` on each renderable, `@depth_enable 0` on each of those same objects, and `@blend_enable 1` for transparency.** All three are attributes of the GL object itself, not of `jit.world` (whose refpage lists no `depth_enable`). Layers draw from low to high, so a higher number lands on top, and objects that share a layer have no guaranteed order. Depth testing is on by default on every GL object and overrides the layer value, which is why an object left at `@depth_enable 1` stacks unpredictably. Without `@blend_enable 1`, transparency keys give hard edges instead of compositing. `jit.gl.layer` already loads with `depth_enable 0` and `blend_enable 1` (Max's `transform-defaults.json`), so it needs only `@layer`. (Sources: Max's userguide topic *Depth Testing and Layering* (`jitter/depth_layer_blend`) and the GL attribute refpage `jit.group-gl.maxref.xml`; first raised on the Cycling '74 forum, "Overlay one videoplane on another". Corrected 2026-10-03: this rule used to put `@depth_enable 0` on the rendering context.) **Max 9.2 adds `alpha_mode` to every GL object** (`jit.group-gl.maxref.xml`): it blends the alpha channel separately from colour, with `link` (the default, follows `blend_mode`), `max`, `add`, `replace` and `ignore`. Jitter Tools ships `patchers/examples/glcore/alpha.mode.blending.maxpat` as the example. Not yet run in Max here.
- **Jitter GL position uses normalised coordinates with `±2` spanning the visible window — NOT pixels, and NOT `±1`.** A `@pos 1 0 0` is half-screen to the right; `@pos 2 0 0` is at the right edge. Pixel-distance math requires pre-scaling: `pixel_offset / (window_width / 2)` gives the normalised offset. The `±2` range is the source of "my object is in the wrong place" misalignment when porting from pixel-coordinate systems. (Source: Cycling '74 forum, "Attaching two screens like layers".)
- **`jit.glue` (and any matrix-combining `jit.*` object: `jit.pack`, `jit.unpack`, `jit.scissors`) requires both matching `dim` AND matching plane count across all input matrices.** Mismatched plane counts (e.g. 1-plane and 3-plane mixed) silently produce wrong output rather than emitting an error. Standardise inputs through fixed-spec `jit.matrix N <type> <dim>` chains before any combine operation. (Source: Cycling '74 forum, "Q: Different FFT spectrum - jit.matrix, jit.glue, jit.world".)
- **Connect `jit.gl.material` to `jit.gl.multiple` / `jit.gl.gridshape` to enable shader-based rendering — current NVIDIA / AMD drivers no longer optimise the deprecated fixed-function OpenGL pipeline.** Counter-intuitive symptom: integrated graphics outperforming discrete NVIDIA on Jitter geometry tests because the drivers de-prioritise fixed-function. Adding a single `jit.gl.material` (default settings are fine) routes the render through the shader pipeline drivers actively optimise. Mandatory for any performance-sensitive `jit.gl.*` geometry chain. (Source: Cycling '74 forum, "Benchmarking Jitter's CPU/GPU performance on your computer", Rob Ramirez (C74).)
- **Whether a `jit.gl.*` object accepts `jit_matrix` on its left inlet is a per-object property — check the refpage's `<jittermethod name="jit_matrix" />` before wiring a matrix into it.** Some GL objects (`jit.gl.videoplane`, `jit.gl.mesh`, `jit.gl.cornerpin`, `jit.gl.layer`) accept a `jit_matrix` directly on their left inlet and auto-convert it into an internal texture; others require an explicit named texture set via `@texturename` and fed by a separate `jit.gl.texture` upstream. The two patterns are NOT interchangeable, and you can't tell from the object's name which it accepts. The reliable check is one grep: `grep 'jittermethod name="jit_matrix"' /Applications/Max.app/Contents/Resources/C74/docs/refpages/jit-ref/<obj>.maxref.xml`. If the line is present, drop the intermediate `jit.gl.texture` — feeding the matrix straight in is simpler AND lets `@interp` on the destination govern sampling without a second filter pass. Without this check, the common failure mode is leaving a `jit.gl.texture` in the chain "to be safe" — which adds a hidden upload step and can re-interp the data before it reaches the consumer. *For instance:* `jit.gl.cornerpin` has the method, so `[v8] → [jit.matrix upscaler] → [jit.gl.cornerpin]` is correct; the otherwise-intuitive `[…] → [jit.gl.texture @name foo] → [jit.gl.cornerpin @texturename foo]` is one box too many.
- **For a small source matrix that must render with crisp pixel edges across a large `jit.world`, insert a fixed-dim `jit.matrix @adapt 0 @interp 0` upscaler before the GL consumer.** The naive chain `[small matrix] → [jit.gl.cornerpin] → [jit.world]` produces soft band/cell edges even with `@interp 0` on the cornerpin, because the matrix-to-texture upload happens at the source resolution and GL's bilinear sampling kicks in when the small texture is mapped onto the window quad. Adding a nearest-neighbor upscale to a near-display resolution preempts that: send the small source through `[jit.matrix N type 1 1080 @adapt 0 @interp 0]` (or `1920 1080` for 2D content) so the texture upload happens at display res with pixel-doubled edges, and the GL consumer then samples a texture that's already pixel-aligned to the screen. `@adapt 0` is critical — without it, the upscaler shrinks to match the input dim and the whole purpose collapses. `@interp 0` selects nearest-neighbor for the resize. *For instance:* IMMER v3's bands video runs `[v8 paints 1×480 char] → [jit.matrix 3 char 1 1080 @adapt 0 @interp 0] → [jit.gl.cornerpin @interp 0] → [jit.world]` — without the upscaler, band edges blur over 2–3 screen pixels at 1080p output.
- **`jit.world @enable` defaults to 0 — set `@enable 1` as a creation attribute.** Without an explicit enable, `jit.world` instantiates as a dark, frozen context: attached `jit.gl.*` objects with `@automatic 1` never get banged, and the operator sees nothing. `@sync 1` / `@fps 30` are not substitutes — they control HOW it renders, not WHETHER. The right idiom is a creation attribute on the world, as in the standard form below (*Every `jit.world` starts from one standard form*). Don't bootstrap with a `loadbang → 1` chain — that's plumbing for a problem the attribute already solves, and it leaves the patch in a "looks fine but renders nothing" state if loadbang fires before the world is fully constructed. If the operator needs runtime on/off control, add a separate `[toggle]` wired to the world's left inlet for live overrides — but the default-on belongs in the object box. Confirmed by `jit.world.maxref.xml`: `enable ... Enable automatic rendering (default = 0)`. The same `default = 0` applies to `jit.gl.render` — `jit.world` is just the wrapper.

### Every `jit.world` starts from one standard form — Binding Rule {!jitter}

The render window should be predictable and easy to handle. It has a name, it runs as soon as the patch opens, it stays in front of the patch, it clears to black, its edges are smoothed, and it opens in a fixed place. The patch can also show or hide it. So every `jit.world` is written as:

`jit.world <NAME> @enable 1 @floating 1 @erase_color 0 0 0 1 @fsaa 1 @windowposition 850 450`

with an `attrui` for `visible` wired into its left inlet. `<NAME>` is a placeholder: give the context an ALL CAPS name that fits the patch, such as `jit.world SCROLL` (see *Naming Convention* in `CLAUDE.md`). Change another value only for a stated reason, for instance a second screen or a projector, and say what the reason is.

Every attribute name was checked against `jit.world.maxref.xml` (2026-09-30). `@enable 1` is the one the bullet above explains: without it the world renders nothing. The `attrui` also satisfies *If You Mention an Attribute, Show It*, and it is the plain way to get the window back when it is closed or hidden. (John, 2026-09-30.)

### Shrink the input before an effect whose work grows with the frame size — Binding Rule {!jitter}

Some video effects do an amount of work per frame that grows with the image, not just per pixel: a pass per pixel column, a kernel that reads a large area around every pixel, a readback to the CPU. At full HD they can take the whole frame budget, and the patch slows down with no error. So before such an effect, shrink its input, then let the result scale back up at the display. If the object has its own setting for the resolution it works at, use that instead of adding an object (for instance `indimscale` on the `jit.fx.ge.*` effects).

Do not rely on the object's output `dim` / `adapt`. Those set the size of what comes out, not the size the object works at. For instance: `jit.fx.pixelsorting` and `jit.fx.bsort` run one full pass per pixel column every frame (`code/fx/js/jit.fx.pixelsorting.js`, `Math.min(fdbkTex.dim[…], max_iterations)`), and their working texture takes its size from the input, so `@dim` on the object changes nothing. The video shootouts put `jit.gl.texture @adapt 0 @dim 320 180` in front of them, the same idiom Vizzie's own SLIDR uses to rescale its input (`jit.gl.texture @adapt 0 @type char @dim 1280 720`). `jit.fx.cf.kuwahara` gets 640 × 360 for its large kernel, and the CPU objects in `video-cpu-shootout` all work on a 640 × 360 `jit.matrix`. (John, 2026-09-26.)

The recognition signal: an effect whose script or shader loops over the image's width or height, or whose kernel size is an attribute. That is the moment to ask what resolution it actually needs.

---

<!-- The four sections below came from the Max userguide crawl (2026-09-15), promoted from
     scans/userguide/userguide_insights.md. Source of record for each is that file. -->

## Patcher Lifecycle

Init and teardown happen in well-defined phases. Knowing the order is the difference between robust load-time logic and intermittent bugs that only show up on slower machines or larger patches. (Source: C74 userguide § Patcher Lifecycle.)

### Eight-phase init order at patch open

When Max opens a patcher, every object goes through eight phases in this order:

1. **Object initialization** — every object is constructed. Some objects do synchronous work here (`buffer~ FOO somefile.wav` loads the file synchronously at this stage; later `replace` messages are async).
2. **Patchcord connection** — patchcords are reconnected. Crucially, **any message an object tries to send during phase 1 may not route as expected**, because cords don't yet exist.
3. **Parameter initialization** — objects with Parameter Mode enabled set themselves to their initial values and emit them.
4. **`pattr` restoration** — `pattr` objects with `@autorestore` enabled restore their last-saved value and emit it.
5. **`loadbang` and `loadmess`** — fire only now, after all the above.
6. **`live.thisdevice`** — fires after `loadbang` (M4L-specific; in a regular patcher, equivalent to `loadbang` but later in the sequence).
7. **Window activity** — window appears, `active` objects emit; `patcherargs` initial output is deferred to here.
8. **`dspstate~` and DSP graph** — DSP graph is built; `dspstate~` emits sample rate, DSP on/off, etc. **`dspstate~` is the only reliable "DSP is ready" signal** — by `loadbang` time, DSP isn't built yet.

**Subpatchers init before their parents within each phase.** A `loadbang` in a subpatcher fires before a `loadbang` in the parent. But a `buffer~` (object init, phase 1) in the parent loads before any `loadbang` (phase 5) anywhere — phase order trumps depth.

### `closebang` in subpatchers fires only on direct close

Closing a parent window does **not** fire `closebang` in subpatchers — only manually closing the subpatcher window does. Cleanup logic that lives in a subpatcher and assumes "patch is closing → I run" will silently not fire. Put `closebang` at the top level, or use `freebang` (which fires on every object's free, regardless of how it got freed) for guaranteed teardown.

---

## Scheduler and Priority

Every event in Max is either high-priority (handled by the scheduler at a specific time) or low-priority (queued FIFO). The split is invisible at the box level most of the time — but it determines what happens under load, when threads are split, and when backlog can crash the application. (Source: C74 userguide § Scheduler and Priority.)

### Two priority lanes

- **High-priority (scheduler) events** carry timing information — MIDI input, `metro`, audio-driven events. Handled by Max's scheduler at the requested time.
- **Low-priority (queue) events** are everything else — UI, file I/O, drawing, screen redraw, dialogs.

**Overdrive** runs the two on separate threads (better timing accuracy for high-priority; worse interactivity if low-priority is starved). Default off — turn on for MIDI/audio work, leave off for Jitter (GL drawing needs to share thread with patcher logic). **The debugging features only work with Overdrive disabled.**

**Scheduler in Audio Interrupt (SIAI)** runs the high-priority scheduler inside the audio thread, advancing scheduler time with DSP time. Best timing accuracy w.r.t. the audio sample counter; worst w.r.t. real-world clock. Use when audio↔event sync matters; disable when external-hardware sync matters.

### Message propagation is depth-first

Within one event, Max walks the patcher graph depth-first: a path is followed to its terminal node before adjacent paths receive any message. This is what makes `trigger`'s right-to-left ordering deterministic, and why a `t b b` fires its right outlet before its left.

### Stack overflow on infinite message loops — break with `pipe`/`delay`/`deferlow`

Max **does not catch message-graph cycles at compile time** — only DSP cycles. A feedback loop in messages will recurse until stack overflow, at which point Max disables outputs and posts an error. Break the cycle with:

- `pipe N` or `delay N` — schedule a high-priority deferred event (back into the scheduler later).
- `deferlow` — schedule a low-priority event (back of the queue).

Each turns "send-and-recurse" into "send-and-yield".

### `defer` vs `deferlow` — order semantics

- **`defer`**: front of the low-priority queue; if already running in low priority, passes through unchanged. Can reverse the order of a sequence because it's LIFO into the front.
- **`deferlow`**: back of the low-priority queue; always defers, even from low priority. Preserves order.

**Use `deferlow` when order matters.** Use `defer` only when "now-ish" deferral with no order requirement is fine.

### Backlog hazard — high-rate source into always-low-priority sink

Some objects always execute at low priority regardless of how the triggering message arrived: `buffer~` (file ops), file-reading objects, drawing/UI, `v8`/`js`, dialog launchers. Connecting a high-rate source to one of these creates **event backlog** — events pile up faster than the queue can drain, eventually crashing Max.

The canonical fix is **data rate reduction** with `speedlim`, `qlim`, or `onebang`. For instance: `snapshot~ → speedlim 20 → v8` caps the v8 input at 50 Hz regardless of how fast `snapshot~` produces. Always insert one of these on a connection from a fast source to a `v8`/`js`/file-I/O sink — the bug is silent until the patch crashes after running for a while.

---

## Polyphony

Max has multiple polyphony solutions and they are not equivalent — pick by what you need. (Source: C74 userguide § Polyphony.)

### Three approaches — decision matrix

| Approach | Use when |
|---|---|
| `ddg.mono` | You want monophonic output from polyphonic input (last-key-priority) |
| `poly` | You need MIDI voice routing only — no per-voice DSP instances |
| `poly~` | You need both voice routing AND independent DSP per voice (loaded abstraction × N) |
| `mc.noteallocator~` / `mc.voiceallocator~` | MC-style polyphony without `poly~`'s subpatcher model |

The most common production pattern is `poly~` — its abstraction-per-voice model is the cleanest way to scale a synth voice to N copies.

### `poly~` abstraction inlets/outlets — `in N`/`out N`, not `inlet`/`outlet`

Inside a `poly~` abstraction, declare I/O with `in N` / `out N` / `in~ N` / `out~ N` instead of `inlet`/`outlet`. **The argument is the index, not the position.** Multiple `in N` boxes with the same index share that inlet (multi-receive at one inlet). Left-to-right placement does not matter.

This contrasts with regular abstractions and subpatchers, where `inlet`/`outlet` order is determined by left-to-right placement and silently breaks if you swap them.

### Mute via `thispoly~` is mandatory for any sustaining-voice synth

When a `poly~` voice is muted, Max skips DSP for that voice's signal-rate objects (messages still flow). For an N-voice synth where most voices are idle most of the time, this is the difference between viable and unviable.

Inside the abstraction, send `thispoly~`:

- A `1` to mark busy
- A `0` to mark free
- A signal — non-zero = busy, zero = free

**The canonical idiom is `adsr~` → `thispoly~`** because `adsr~` automatically sends mute/unmute messages too. This single connection covers both busy state and DSP muting in one wiring. Use it unless you have a specific reason not to.

---

## Abstractions, Subpatchers, bpatchers

Three flavors of "patcher inside a patcher", each with different lifetime, state, and parameterization rules. (Source: C74 userguide § Abstractions / Subpatchers / bpatchers.)

### Abstraction vs subpatcher

- **Abstraction**: external `.maxpat` file referenced by name. **Editing the file modifies every instance.** Loaded by Max when a `newobj` named like the file is created and the file is on the search path.
- **Subpatcher** (`p` / `patcher`): contents embedded inline in the parent patcher. **Each instance is independent** — editing one does not affect others. Lives in the parent's JSON.

The trade-off: abstractions give you DRY and shared updates; subpatchers give you isolated state and no external dependencies.

### `#0-NAME` for per-instance `send`/`receive`

Inside an abstraction, `#0` (only when at the start of a word) gets replaced with a number unique to that abstraction instance. **Use `#0-NAME` for `send`/`receive` symbols inside an abstraction** to keep instances from sharing a bus.

For instance: `send #0-TRIGGER` and `receive #0-TRIGGER` inside an abstraction give per-instance trigger buses with no manual numbering. This pairs with the project's ALL-CAPS naming rule: when defining a `send`/`receive` bus inside an abstraction, prefix with `#0-` so each instance gets its own copy.

### Encapsulation resets internal state — common gotcha

When you select a group of objects and press ⌘-Shift-E (Ctrl-Shift-E) to encapsulate, Max **copies** the selected objects into a new subpatcher and **deletes** the originals. The new objects are fresh — their internal state is back to initial values.

If you encapsulated a `delay` line that was holding a queued event, that event is gone. If you encapsulated a `coll` with table data, the data is gone unless persisted via `read`. **Save state externally before encapsulating anything that holds runtime state.**

### bpatcher presentation view — `@openinpresentation` on the *contained* patcher

This is a common point of confusion: to make a bpatcher display the contained patcher's presentation view, set `@openinpresentation 1` **on the contained patcher** (via its Patcher Inspector), **not on the bpatcher object itself**. Setting it on the bpatcher silently does nothing.

Likewise, `@offset x y` (used to shift the displayed origin for tabbed displays or paged controls) **must be sent to a `thispatcher` inside the embedded patcher** — the bpatcher object doesn't accept the message directly.

---

---

## Patching Layout — Avoiding Cord Tangles {!layout}

When an object fans out to multiple destinations — for instance, both a processing chain and a display box — check whether placing all destinations at the same y-position will cause cords to cross. If so, stagger the destinations vertically so each incoming cord has a clear path. This is a case-by-case judgment based on the specific layout.

### Boxes in the patching view do not overlap

A box drawn over another hides the other's text, and a cord into a covered inlet can be neither seen nor clicked. The reader of the patching view — the student learning the patch, or whoever edits it next — then has to drag boxes apart to find out what is there. So **no two boxes in the patching view intersect**, beyond the one pixel Max's rounding produces on save. This is the patching-view twin of the presentation rule that every row needs its own vertical budget, and the verifier checks both: `presentation-overlap` for the operator's view, `patching-overlap` for this one.

Three things overlap on purpose and are exempt: a backdrop (`panel`, `fpic`) that sits behind boxes by design; a transparent `button` laid over the comment it makes clickable; and a box that is hidden because code owns its visibility (a tutorial highlight or annotation — see *Never Hide Patchcords or Boxes* in `CLAUDE.md`). *For instance:* the drift-sequencer patches on 2026-09-16 carried 15–17 overlaps each, mostly a label comment and its control 2–7 px into each other, and one `loadmess` running 20 px under the `v8` beside it.

### Plan every width for a monospace font

Size boxes and leave gaps as if every box and comment is drawn in a monospace font, whatever font the patch asks for. The reader's Max may be set to one, and a monospace font is the widest text Max is likely to draw. Space planned for a narrower font turns into overlaps on that reader's screen: labels run into boxes, and boxes run into the comments beside them. Nothing in the file says so, because the file only records the widths that were planned.

For instance, a `groove~` snippet on 2026-09-27 was laid out with the converter's estimate of 7 px per character. In John's Max it drew at about 9.5 px per character plus 8 px of padding. So a `loadmess` box ran over the start of the comment beside it, and so did a `join`. Plan for about **10 px per character plus 10 px**, and leave at least 15 px between a box and the comment next to it. The recognition signal: placing a comment right after a box's estimated width. (John, 2026-09-27.)

### Size a number box to the widest value it will show

A number box that cuts off its value hides the one thing it is there to show. Give each `number`, `flonum` and `live.numbox` room for its widest expected value at the monospace width above. For instance, a `flonum` holding `2000.` or `0.005` needs about 70 px, not its 50 px default. The recognition signal: leaving a number box at its default size without asking what range it will display. (John, 2026-09-27.)

### In the patching view, a label goes to the right of its box

Put the comment that labels a box on the box's **right**, on the same row. Cords leave from the bottom of a box and enter at the top, so the space above and below is where cords run. A label placed there sits in their path, and the cords end up drawn through its text. To the right is out of the way. This is the patching-view twin of *Label placement* in the presentation section. For instance: the `groove~` snippet above put `speed`, `loop start ms` and the other labels above their `flonum`s, and the cords from the `unjoin` ran through the text. John moved each label to the right of its box. A row of controls, each followed by its label, is fine when they share one purpose. (John, 2026-09-27.)

### No cord runs through a comment or a box — Binding Rule {!core}

A cord drawn across a comment strikes through its words, and a cord across a box looks like a connection to it. Route every cord clear of every comment and every box it does not connect, and not right against one either: leave about 6 px, so a line never hugs an object's edge. A cord that turns along the top of the box it feeds needs room between that box and whatever sits above it. (John, 2026-10-04, on a cord squeezed between `r BUTTONS_TAB` and the keyboard under it.) When a cord would cross one, move the comment or the box, or route the cord around it. A routed column of controls is the usual offender: its shared line runs down the left edge of the column, so a heading inside the column sits in its path, and `tools/attrui_layout.py` sets such headings in, clear of the line. Check after routing, not before, and check the cords as Max draws them, bends included. The verifier's `cord-crosses-unrelated-box` cannot do this: the spec does not keep a cord's midpoints, so it judges a straight box between the cord's two ends, and it lets a column's line pass the column's own headings. For Butter_tools help files, `help_form.cords_through_boxes` reads the saved patch, follows every cord through its midpoints and names each box or comment it crosses; `help_form.build` runs it after routing. For instance, the remade `butter_keys` help file had its column lines through the group headings and a `mode` note, and cords bending into the keyboard along its left edge. (John, 2026-10-03, who expected a rule for this to exist already. Before this one, only the snippet checklist in `CLAUDE.md` and the label-placement rule above touched it.)

**Two places where a cord may run through a box.** Both are boxes that read as one control with the cord's own ends, so the line does not suggest a connection that is not there. (John, 2026-10-04.)

- **A stacked column.** A column of `attrui` or message boxes that all feed one inlet shares one line down its left edge (*Many Cords to One Place Share One Path*), and that line passes behind the boxes of its own column by design.
- **A box set right beside an end of the cord.** For instance, a `b.colorpicker` chip sits 2 px left of the `prepend` it feeds, and the two are one row. A cord that reaches the `prepend` may cross the chip. The test is that the box touches an end of the cord on the same row, a few pixels away at most.

Everywhere else the rule holds: a cord that runs through or against any other box is bent around it. For Butter_tools help files, `help_form.build` runs `tools/elbow_cords.py` after the column and chip layout, which gives each such cord a right-angle route, and `help_form.cord_exempt` holds both exceptions for the checker and for the re-routing alike.

### A cord runs straight unless it has to bend — Binding Rule {!core}

A cord between two boxes that could line up should be a straight vertical line. Place the destination's inlet directly under the source's outlet: move a box sideways, or resize it, so the port falls where the cord needs it. A cord that wobbles across a gap it did not need suggests a connection that is more complicated than it is, and several wobbling cords next to each other are hard to follow. For instance: in the `butter_keys` help file, the velocity number box sat left of `join`'s right inlet, so its cord swung across. Moving the number box right and making `join` narrower put the inlet under the outlet, and the cord runs straight. (John, 2026-10-04.) The recognition signal: a cord whose two ends are a few pixels apart sideways, where moving or resizing one box would line them up.

### Give every port room

A box must be at least 24 + 15 × N px wide, where N is the larger of its inlet and outlet counts. Narrower than that, the ports crowd together and cords are hard to tell apart. For instance, `[t b b b]` has 3 outlets, so it needs at least 69 px. Max centres the first and last ports 9.5 px in from the box's edges (from 7,095 cords in files Max 9 saved; John, 2026-10-04). It covers object boxes (`newobj`) only; message boxes and UI objects keep their own sizes. `convert` enforces it on every object box it writes, widening even a spec `size` that is too small. When editing an existing patch, widen any narrow object box you come across, but do not sweep patches looking for them. `sync` records a narrow saved box's real width, so the next convert widens it, and the verifier's `box-too-narrow` style note reports a narrow `size` when the spec declares the port counts. Rule and scope confirmed by John on 2026-09-16.

### Keep boxes on the grid the patch already uses

When most boxes of a patch sit on a grid — Max's own default is 15 px, and the converter's layout lands on 5 — the few that do not are almost always slips: a box nudged by hand, or pasted and never snapped. They read as misaligned without anyone being able to say why. So **a box follows the grid the rest of the patch is on**. The verifier's `off-grid` check finds that grid for itself: it tries 15, 10 and 5 px, coarsest first, and accepts one when at least 80% of at least five positioned boxes sit on it. A patch laid out freehand fits no grid, and the check says nothing about it.

**Comments are exempt.** A label is deliberately offset from its control to compensate for its text padding, and that offset is an observed-good pattern the rule must not undo (*Modify, Don't Rebuild* in `CLAUDE.md`). Rule confirmed by John on 2026-09-16, when `c2m_layout.py`'s checks were folded into the verifier.

### Leave enough vertical space under a box for its cords to read as cords

A cord needs visible length. When a box sits almost flush under the one that feeds it, the cord between them collapses to a few pixels: you cannot see which outlet it leaves or which inlet it enters, you cannot click it to select or delete it, and a reader scanning the patch sees two stacked boxes with no visible relationship. The connection is technically drawn and practically invisible.

**Leave roughly 30px of clear space between the bottom of a box and the top of the box it feeds** — the converter's own auto-layout uses a 55px row pitch, which is about 33px of gap for a standard 22px-tall box. Give more where several cords converge on one destination, where a cord crosses from one functional region to another, or where the source box is tall (a `live.gain~`, a `playlist~`, a `panel`), since a tall box makes a short gap look tighter than it is.

For instance: `[live.gain~]` (30px tall) at y=728 with `[s~ MIX_L]` / `[s~ MIX_R]` at y=772 leaves 14px — the two cords out of the gain are barely visible as cords. Moving the `s~` row well below the gain's patching rect makes both readable at a glance.

**This matters more now than it used to.** Under the retired hide-plumbing rule, a cramped region could be tidied by hiding its cords. Every cord is visible now, so the layout is the only tool left — spacing is not cosmetic, it is what makes the visible graph legible. See *Never Hide Patchcords or Boxes* in `CLAUDE.md`.

**A straight vertical drop inside a column is the exception.** When two boxes are stacked with their left edges aligned and the cord runs straight down from outlet 0 to inlet 0, the cord reads as "this feeds that" at any length, and a compact column is easier to follow than one spread out to make each cord long. The ~30 px clearance is for cords that travel sideways. The verifier's `cord-too-short` check exempts aligned drops. For instance: John's parameter columns in reverb-shootout (2026-09-08) stack an init message, a `flonum` and a parameter message 8 px apart, one column per parameter.

### Lay fan-out destinations out right-to-left, in execution order

Max fires a `trigger`'s outlets **right to left**, and likewise fires multiple cords leaving a single outlet right to left. Place the destinations so their left-to-right position on screen matches that order: **the destination that fires first sits furthest right.** Then the cords fan out without crossing, and the crossing pattern stops lying about the order.

This is purely a readability rule — the patch behaves identically either way — but the failure it prevents is real. A reader who sees `[t i i]` with its right outlet cabled left and its left outlet cabled right has to trace two crossing cords to recover an ordering that a correct layout would have shown at a glance. Ordering is the entire reason `trigger` exists; a layout that obscures it defeats the object.

For instance: `[toggle] → [t i i]` where outlet 1 broadcasts the run state and outlet 0 drives a `[select 0]` stop-cleanup. Outlet 1 fires first, so `[s RUN]` belongs on the **right** and `[select 0]` on the left. Wired the other way the cords cross, and the patch reads as though the cleanup happens before the broadcast.

The recognition signal: **any time two cords leaving one object cross each other, that crossing is telling you the destinations are in the wrong horizontal order.** Swap them rather than routing around them.

### A cord that cannot be followed by eye becomes `s` / `r` — Binding Rule {!core}

**Routing a cord around boxes does not make it readable.** When a cord has to loop back up to reach its destination, bend more than twice, or run in a bundle beside other long cords, the reader can no longer tell which end belongs to which, however neatly it is routed. Replace it with `[s NAME]` under the source and `[r NAME]` above the destination. Cords out of one outlet share one `s`. In a file with tabs, each tab gets its own names, because a name reaches every tab. The two cords that are allowed to bend back are the ones *No cord runs through a comment or a box* exempts: a colour chip's hidden cord and a stacked column's shared line. For instance: on the butter_arpui help tabs, all six outlets at the bottom of a 400 px box looped back up the right side to `butter.arp`, `makenote` and the print gates, five or six cords side by side. (John, 2026-10-04, with a screenshot.) The recognition signal: a router or a person about to send a cord up and around a box. That is the moment to use `s` / `r`, or to move the destination below the source.

#### A cord that runs past objects it does not connect

A patchcord is readable when everything it passes over is part of the relationship it draws. The moment a cord runs vertically through a region of other logic — boxes it neither leaves nor enters — it stops documenting a connection and starts obscuring the objects under it: the reader can no longer tell which cords belong to that region, and the region reads as more tangled than it is. So the rule of thumb is: **if a cord's vertical span crosses boxes it does not connect, replace it with a `[s NAME]` under the source and a `[r NAME]` above the destination.** Keep a cord when it is short and local — a box wired to the box directly under it — because seeing that cord is what tells the reader the two are one chain. Apply this to control cords exactly as to signal cords (the `s~` / `r~` section below is the signal case of the same judgment). The check is geometric and can be done from the spec: for each connection, does the rectangle spanned by its two endpoints overlap any third box? If yes, that cord is a candidate. *For instance:* the kslider-restrike patch put its `plug` and `open` message boxes at the top and wired them straight down to `vst~` near the bottom; the two cords ran through the kslider, `join`, and `midiformat` region and made the whole middle of the patch harder to read. `[s VST]` under the two messages and `[r VST]` above `vst~` removes both cords with no change in behavior.

**A cord that runs a long way gets the same judgment even through empty space.** Past roughly 600 px end to end, the eye loses which two boxes a cord joins whether or not anything sits under it, and the verifier's `cord-long` check flags it. **When the source is already an `r` / `r~`, do not add another pair — move the receive.** A receive exists so it can sit anywhere, so a long cord out of one means it was placed by its channel name instead of next to what it feeds. *For instance:* in the effect shootouts on 2026-09-16, 169 of the 198 long cords left an `r~` placed in a row with its siblings and ran several hundred pixels to one `selector~` inlet; moving each `r~` above its inlet removes the cord's length with no new objects.

### Use `s~` / `r~` where a signal cord would cross the patch

Signal connections follow the same judgment as control connections: a **short local cord stays a cord**, because seeing it is what tells the reader those two objects are one chain (`[playlist~] → [live.gain~]` sitting directly under it should be wired, not sent). A cord that would run across the patch — from one functional region to another, or from four scattered voices into one mixer — becomes `[s~ NAME]` / `[r~ NAME]`.

Two facts that make this work, both from the `send~` / `receive~` refpages: **multiple `send~` objects sharing a name sum into the matching `receive~`** ("When two or more send~ objects are aimed at the same receive~ object, the signals add together"), so a four-voice stereo mix bus is one `s~` pair per voice and one `r~` pair at the master — no summing objects, no fan-in tangle. And the refpages state the short forms directly: `send~` "can be instantiated simply by typing into an object box the short-form letter `s~`", same for `r~`.

Note the refpage caveat: `send~` / `receive~` can introduce a small, variable signal delay. Irrelevant for mixing independent voices; think twice inside a feedback path or anywhere phase between two branches matters.

### A send/receive name is a channel, not a wire — repeat the sender instead of stretching a cord

`s NAME` is not one endpoint of a connection; it is a publisher on a named channel, and a patch may hold **as many senders on that channel as it has sources**. So when a second part of the patch needs to put something on a channel that already exists, **put a new `s NAME` directly under that source** rather than running a cord across the screen to the existing one. The duplicate costs one small box in a place the reader is already looking. The long cord costs a line traversing unrelated regions of the patch, which every future reader has to trace to find out it was just going to a sender.

The refpage is explicit that this is the intended model: "All send objects that share the same name will send data to any receive objects that share their name" — many-to-many, in any combination. It is idiomatic in C74's own material, too: `jit.anim.path.maxhelp` ships **nine** `send topath` objects in a single patch.

For instance: `[select 0] → [0(` sits in the transport column on the far left, and the sounds column already has an `[s SOUNDS]` about 600px to its right. Wiring the `0` message to that existing sender drags a cord across the whole patch. A second `[s SOUNDS]` placed just under the `0` message says the same thing locally, and the transport column becomes readable on its own.

The same reasoning covers `r NAME` (any number of receivers) and `s~` / `r~` — where multiple senders additionally **sum**, which is what makes a mix bus one `s~` pair per voice.

**This is for sources in different places.** When the sources sit together — a
column of message boxes, a row of related buttons — they share one `s NAME`
through one routed path instead (see *Many Cords to One Place Share One Path*).
A send under every box of a group is clutter, not locality.

**The one thing duplicate senders do not give you is order.** The refpage: "The order of reception by two or more receive objects is not deterministic." So use as many senders as the layout wants, but never rely on which `r NAME` fires first — when order matters, wire it explicitly with a `trigger` (and lay it out right-to-left, per the rule above).

### Write `send` / `receive` in their short forms

Write `s`, `r`, `s~`, `r~` — never the long forms. They are the same objects (the short names are documented aliases, not slang), and the short box is narrower, which matters when a patch carries twenty of them. Name the destination in ALL CAPS as usual: `[s RUN]`, `[r NCLIPS]`, `[s~ MIX_L]`.

### Signal flow runs top-to-bottom — inputs above, outputs below

Lay every object so the things that feed it sit **above** it and the things it feeds sit **below** it, so cords run downward and the eye reads the patch top-to-bottom. Concretely: a control/message box that drives an object goes ABOVE that object; the object's outlets connect DOWN to displays, routers, and the next stage. Never place a feeder message box *below* the object it feeds — that forces the cord to run upward, which reads as broken or backwards and makes the patch hard to follow even when it works.

The recognition signal: if a `message`/`number`/UI box that is an *input* to some object ends up at a larger `y` than that object, move it above. The only things that belong below an object are its *outputs* (and side-tap monitors). This applies to help files and demos especially, where each object's driving messages should form a column above it and its result displays a column below. (Derived from a help-patch layout where demo messages were placed under the widgets they drove, making the patch read as non-functional.)

---

### Parallel parameter chains: one column per parameter, shared receive above, shared send below {!layout} {!core}

When several controls each go through the same short chain — an init value, a `flonum`, a formatter message — to one destination, lay them out as **columns**, one per parameter, with the boxes of each chain stacked and left-aligned, the columns side by side, a single shared source above them and a single shared collector below. The reader sees one grid: rows are stages, columns are parameters, and every cord is a straight drop. What not to do is the spread-out version — each chain 80 px from the next with its own receive, and every formatter running a long diagonal into one inlet — which is wider than the screen and reads as a tangle.

- **One `r NAME` above the grid, fanning into each column's first box**, instead of one receive per column: the fan-out is the only sideways cord in the block, and it says "these all start together".
- **One `s NAME` below the grid collecting every column's last box**, and one `r NAME` at the destination, instead of N cords converging on one inlet — *A cord that runs past objects it does not connect becomes s / r*.
- **Rows ~30 px apart, columns ~100 px apart**; the vertical cords may be short (see the cord-spacing exception above).
- The presented control in each column (the `flonum`) keeps its own presentation rect; the column is a patching-view arrangement.

For instance: reverb-shootout's AU-Matrix pane after John rebuilt it in Max (2026-09-08): `r AU1_INIT` above, five columns (`0` / `1.` / `0.72` / `0.51` / `0.515` → `toggle` / `flonum` → `bypass $1` / `"Dry/Wet Mix" $1` / …), `s TO_VST` below, `r TO_VST` into the `vst~` — 20 boxes in a 420 × 190 block that used to take 700 × 700.

## `filtergraph~` — the Default Style {!msp}

Every `filtergraph~` in a new patch starts from the attributes below (John, 2026-10-01, from a box he styled in Max). They are the default for everything except size: give the box whatever `size` and `presentation` rect the layout needs. All the names are in the refpage or the help corpus; `prototypename` is the box key Max writes for a saved prototype.

```json
"attrs": {
  "prototypename": "M4L.black",
  "fontname": "Arial", "fontsize": 8.0,
  "bgcolor": [0.094118, 0.113725, 0.137255, 1.0],
  "curvecolor": [0.317647, 0.654902, 0.976471, 1.0],
  "hcurvecolor": [1.0, 0.603922, 0.0, 1.0],
  "markercolor": [0.301961, 0.337255, 0.403922, 1.0],
  "textcolor": [0.666667, 0.698039, 0.717647, 1.0],
  "range": [0.04166699945926666, 24.0],
  "numdisplay": 0,
  "autoout": 1,
  "setfilter": [0, 1, 1, 1, 0, 2147.703857421875, 1.0, 0.7071067690849304, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
}
```

- **It is one filter**, which is Max's own default (`nfilters` 1), so it sends five coefficients and feeds `biquad~`. John's box had three; he had the default remade with one. `setfilter` is that box's first filter: a lowpass near 2148 Hz. A patch that wants several filters sets `nfilters` itself, and then it must feed `cascade~`, not `biquad~` (refpage: "When using more than one filter, the output of the filtergraph~ should be sent to a cascade~ object instead of a biquad~").
- **`autoout 1` sends the coefficients when the patch loads** (refpage: "Toggles the output of coefficients on load"). So no `loadbang` → `button` → `filtergraph~` is needed to start the filter; adding one duplicates what the object already does (*Don't Add an Object That Duplicates What an Object Already in the Patch Does*).
- `fontface 0` and `parameter_enable 0` were on John's box too. Both are Max's defaults, so they are not written.

## `multislider` — the Default Style {!core}

Every `multislider` in a new patch starts from the attributes below (John, 2026-10-01, pasted from a box he styled in Max). They are the default for everything except the box's size and the number of sliders, which each patch sets for itself.

```json
"attrs": {
  "setstyle": 1,
  "candycane": 4,
  "spacing": 2,
  "contdata": 1,
  "setminmax": [0.0, 1.0]
}
```

- **`setstyle 1`** draws bars, not thin lines. **`candycane 4`** cycles four colours across the sliders, and **`spacing 2`** leaves two pixels between them, so neighbours can be told apart.
- **`contdata 1`** sends values while the mouse drags, not only on release.
- **`setminmax 0. 1.` is the starting range; change it to what the values are.** Max's own default is -1 to 1 (`transform-defaults.json`), so a range has to be written either way.

John's box also carried `parameter_enable 0`. That is already the object's default, so it is not written (*Never Write a Value the Object Already Has*).

## Common Pitfalls {!core}
- **Send a number as a bare number — never as `int 60` or `float 55.5` typed into a message box.** A message box is the form the data takes on a real cord, so it must carry the message a real source would send: `notein`, a number box, `counter`, a `v8` outlet all emit a bare number, and Max dispatches a bare number to a JavaScript `msg_int` / `msg_float` (JavaScript guide > *Special Functions*). `int 60` is a different message, a symbol `int` with an argument, which Max routes to a function named `int` and which nothing in a patch ever produces. A demo built from that form tests a path no patch takes, and passes while the real path is broken. The same holds for every typed spelling of a value a cord carries bare (`list 1 2 3` where a plain `1 2 3` is meant, `symbol foo` where `foo` is meant, `bang` typed where a `button` belongs): write what the cord carries. For instance, the butter_keys bench sent `int 52` and `float 55.5` and passed two review rounds; `butter_keys.js` had no `msg_int`, so no note from `notein` ever lit a key. Found 2026-09-12; rule stated by John. When a script must accept both forms, define `msg_int` / `msg_float` and let `int` / `float` forward to them, but the *patch* still sends the bare number.
- **Patcher tabs are patcher keys, not an object.** A window shows a subpatcher as a tab only when the `p` box's inner patcher dict carries `showontab: 1`; there is no `tab` box involved, and no attribute on the `p` box itself. The root needs `showrootpatcherontab` set on purpose (0 hides the parent, as every help file does). In a spec both travel in `patcher_extras`. A tab subpatcher with no `inlet` / `outlet` boxes must declare `"inlets": 0, "outlets": 0, "outlettype": []`, or the converter gives the `p` box one inlet and one outlet it does not have. Full mechanics: *Patcher Tabs — Several Patches in One Window*, above; when to use them versus a `tab` / `live.tab` selector: `CLAUDE.md` > *Several Views in One Window: Patcher Tabs, Not bpatchers*.

- **In Max 9, `route` and `routepass` have one inlet per argument, plus one, and the same number of outlets.** `route a b c` has four inlets: the extra ones change what each outlet matches. Patches saved by Max 7 show a single inlet, so an old patch or an old tutorial is the wrong guide. A double-quoted phrase counts as one argument (`route center "rim tip"` has three inlets). Verified on 2,027 boxes Max 9 saved, 2026-09-16.
- **To take a signal and messages at one inlet of an abstraction, put `typeroute~` right under the `inlet`.** An `inlet` sends everything it receives down every cord, so a message that arrives beside the signal also reaches the first signal object, for instance `jit.catch~`, whose refpage lists only `bang`, `bufsize` and `signal` (so it probably prints an error; not confirmed in Max). `typeroute~` routes by the type of what arrives. Its refpage (`msp-ref/typeroute~.maxref.xml`) gives it one inlet that takes "any kind of message or data, including signals", and six outlets: signal, bang, int, float, symbol, list. So the signal comes out the first outlet and a number out the int or float outlet. **A message with an argument, such as `silence 300`, comes out the list outlet: that is John's word (2026-10-17), and Max's own help file for `typeroute~` agrees (its message box `a list` goes out the list outlet); the refpage has no outlet for such a message and does not say.** **A single word, such as `flush`, is usually ignored (John, 2026-10-17):** the help file's symbol demo is the quoted `"a symbol"`, never a bare word. Take single words from the same inlet with a `routepass flush clear load` (its refpage: it keeps the whole message; it has no signal inlet, so the signal never reaches it), and leave `typeroute~`'s symbol outlet unconnected so a word cannot arrive twice. What form a list leaves in (whether the selector is kept, so a `node.script` handler still answers it) has not been seen in Max. Outlets left unconnected drop their messages, which is how a stray bang or float is kept out of a script. Not needed when the first signal object understands the messages itself: `butter.biquad~` wires its inlet straight into `biquad~`. The alternative that needs no sorting is two inlets, the signal on the left and the messages on the right, as `butter.pcm~` does. For instance `butter.asr~` in Butter_tools: `typeroute~`, then the signal to `butter.pcm~`'s left inlet, the int to its right inlet, the list outlet to the script, and a `routepass` for the single words. Its first run in Max is still to come. `routepass signal` was tried first on John's word and he says it works, but it is not what the object is for and its refpage does not mention signals. An earlier version of this entry said no object sorts signal from messages. That was wrong: it came from looking up the guessed name `typeroute` without the `~`, and from searching only some refpage folders (*A Failed Lookup of a Guessed Name Proves Nothing*, `CLAUDE.md`). The recognition signal: sending a message to an abstraction that also takes a signal at the same inlet.
- **A script that changes what a patch saves marks the patch dirty itself.** Max sets a patch's dirty bit, the one that makes Save do something and Close ask, only for edits made in its own editor and for the few cases an object handles (`preset`'s `@dirty` covers store and clear, and nothing else). Data a script pushes into an object is saved with the patch but leaves the bit clear, so the user presses Save, nothing is written, and the work is gone at the next open with no message. So after a script changes anything the patch stores (preset slots, a `coll` or `dict` with `@embed 1`, a `pattrstorage`'s values, an embedded buffer, a box's attributes), it sends `dirty` to the patcher. From JS, set the window's flag: `p.wind.dirty = true` on the `Patcher` object (`Patcher.wind` is a `Wind`, whose `dirty` is settable, per C74's declarations in `C74/interfaces/www/ced_editor/ceditor.html`). `p.dirty()`, the example in those declarations, did **not** mark John's patch on its own (2026-10-30); `butter.presetfit` sets the flag, then also sends `p.message("dirty")` and calls `p.dirty()`, and the flag read true afterwards. From a patch it is a `dirty` message to `thispatcher` (`thispatcher.maxref.xml`). Mark the window's patcher, the one that is saved, by climbing `parentpatcher` to the top. For instance: `butter.presetfit` sends `read <path>` to a `preset`, which keeps the presets in the patch (`preset`'s `embed`, on by default), and John found that Save then did nothing (2026-10-30). It now sets the top patcher's `wind.dirty` after the read, and John saw the window marked. The recognition signal: a script or an automatic message that sets something a saved patch would reopen with.
- **A click that opens another window opens it once, and after the click is finished with.** Open a patcher file from a patch with `pcontrol loadunique <file>`, not `load`: its refpage says `loadunique` opens a single instance and, if the file is already open, activates that copy, where `load` opens another copy every click. And put a `deferlow` in front of the `pcontrol`, so the open runs after Max has finished handling the click in the window that was clicked; otherwise that window can take focus back and the new one lands behind it. The same holds for anything a UI click starts that brings up a window: a help file, an example patch, a dialog. For instance: the Butter_tools overview page opens each object's help file from a `butter_comment` link through `prepend loadunique` → `deferlow` → `pcontrol`; with `load` and no `deferlow`, every click opened another copy and the overview sometimes came back in front of it (John, 2026-10-31; both fixes confirmed in Max). The recognition signal: a `load` into `pcontrol` fed by a UI object.
- `multislider` `fetch N` outputs from **outlet 1** (right), not outlet 0. A single int sent to a `multislider` sets all sliders to that value.
- **`gate` vs `switch` — names mean the opposite of what they sound like.** `gate N` is a *distributor*: one data inlet routed to one of N outlets. `switch N` is a *selector*: one of N data inlets routed to a single outlet. Use `gate` when you have ONE source and want to send it to different destinations; use `switch` when you have N sources and want to monitor/route one at a time. `gate N 2` sets outlet 2 open at load; `0` closes all outlets. Both pass all message types.
- `gate N`: inlet 0 = open/close control, inlet 1 = data input
- **`select` matches a float only when it is exactly equal — compare UI values as ints instead.** In Max 9.2, plain `sel 0.5` matched a 0.5 from a flonum, and every variant missed 0.4995, including `sel 0.5 @matchfloat 1 @fuzzy 0.001` (John, in Max, 2026-10-04, `patches/max-behavior-tests/`, tab 3). That disagrees with `select`'s refpage twice: it says floats are ignored unless `@matchfloat` is 1, and that `@fuzzy` then matches within its distance. So a dial or slider value that is near the target but not equal to it never matches, and `@fuzzy` does not rescue it. Scale or round the value to an int before the `select`. This pitfall used to recommend `@fuzzy 0.001`, which did nothing here.
- **`sprintf symout` for single-symbol output** — Plain `sprintf %s%s` outputs a *list* (two space-separated symbols), not a single concatenated symbol. When building file paths, OSC addresses, or any string that must arrive as one atom: use `sprintf symout %s%i` — the `symout` first arg makes the output a single joined symbol. Without it, a path with a space in it silently splits into a list at the downstream handler.
- **`slide~` times are in samples, not milliseconds.** `slide~ 1000 1000` gives ~23ms at 44100 Hz (1000/44100 × 1000 ≈ 23ms), not 1 second. To get N ms of smoothing: `samples = N_ms × samplerate / 1000`. This affects portamento, envelope-follower decay, and any smoothing filter built with `slide~`.
- `trigger` / `t` fires outlets **right-to-left** — rightmost outlet fires first
- **`trigger` for sequencing — verify both order and outlet types.** When inserting a `trigger` to enforce execution order between fan-out branches, two errors compound easily: (1) Wrong order — outlets fire right-to-left, so the operation that must happen FIRST goes on the RIGHTMOST argument. Reading `t b l` left-to-right and assuming bang-then-list is the most common pitfall. (2) Type mismatch — each outlet's type comes from its argument letter (`b`=bang, `l`=list, `i`=int, `f`=float, `s`=symbol, `a`=anything). A `bang` outlet wired to an object expecting a list does nothing; a `list` outlet wired to a `message` box uses the list as the trigger, not the content. Verify both: (a) the rightmost arg is the operation that must happen first; (b) each outlet's type matches what its destination consumes. *For instance:* to clear a menu then iterate items into it, use `t l b` — outlet 1 (`b`, fires first) → clear; outlet 0 (`l`, fires second) → iter. Not `t b l`, which would (try to) iter on a bang then clear after, blanking the freshly-populated menu.
- `makenote` needs pitch on inlet 0, velocity on inlet 1, duration on inlet 2
- For MIDI synths in Max: `makenote` → `pack` → `midiformat` → synth object
- **`pack` / `unpack` / `pak` must be told the type of every slot — `unjoin` must not.** For the joining/splitting trio, the element *types* come from the creation arguments, and an unspecified slot silently defaults to **int**: a bare `unpack` (or `pack`/`pak`) is `unpack 0 0` — two int slots — so a float arriving there is truncated to an integer and a symbol/list is mishandled, with no error. Always write the slots explicitly, by example value or by type letter: `unpack 0 0.` (int, float) or `unpack i f` / `pack 0. 0. s` etc. `unjoin` is the opposite case — it only *groups* a list and is configured by **number of outlets**, never by element type; it passes each group through untouched, so there is nothing to type and nothing to truncate. The general principle: any object whose creation args set per-slot *types* (pack/unpack/pak, and `route`/`sel` where the args are match values) silently degrades data when a slot's type is left to default — be specific; objects that only reshape/group a list (`unjoin`, `zl.*`) carry no per-slot type and need no such care. (Confirmed by `pack.maxref.xml`: "If there are no arguments, the object will be created with two inlets, and the two list elements will be set to (int) 0 initially"; and `unjoin.maxref.xml`, configured solely by "Number of outlets".)
- `ezdac~` and `gain~` are their own maxclass types, not `newobj`
- **Preserve each object's default box size in the patching view — only set a patching-view `size` when there's a concrete reason.** Every object has a default box size Max assigns (Max's defaults registry, `interfaces/transform-defaults/transform-defaults.json`, records it as each class's `patching_rect`, and the converter reads it there); keeping it is what makes objects recognizable and findable when editing the graph. Shrinking or enlarging a UI object's patching-view box for no functional reason makes it hard to locate among the other boxes and misrepresents the graph. Resizing for visual layout is a *presentation-mode* concern: set `presentation_rect` (independent of patching size), not the patching `size`. Reserve a patching-view `size` for cases where the box content genuinely needs it — a `message`/`comment` that must be wide enough to show its full text, a routing object whose text would otherwise clip. Before setting `size` on any object, ask: is this needed in the patching view, or does it belong in `presentation_rect`? *For instance:* shrinking `kslider` boxes in the patching view (as happened in the Zendrum player) gives no benefit and buries them among the other boxes — leave the kslider at its default box size in patching view; if the operator needs a specific on-screen size, that goes in `presentation_rect`.
- `live.gain~` with `"orientation": 1` for horizontal layout
- **`delay 0` is the canonical scheduler trick for "wait for all simultaneous events to settle, then act on them as a group".** A bare `delay 0` (no integer arg) takes a message and pushes it to the very end of the current scheduler tick — no measurable latency, but everything else queued before it gets to land first. Pair with `zl.group N` and `zl.sort` to assemble simultaneous arrivals into one ordered list. *For instance:* sorting MIDI chord notes from low-to-high before output, when Live emits them in press-order — `notein → delay 0 → zl.group N → zl.sort → noteout` produces a sorted chord with effectively zero latency. (Source: Cycling '74 forum, "Sorting Midi Low to High".)
- **`dict.serialize` over UDP creates one Max symbol per serialized string — over time, a streaming dict source floods the symbol hash table and the symbols are never garbage-collected.** RAM grows monotonically until restart. The right path for high-rate dict transmission is OSC, which preserves dict structure natively without symbol creation: `udpsend / udpreceive` carrying OSC, or the third-party `o.pack` (Odot package) for unidirectional dict packing. Reserve `dict.serialize` for one-shot or very low-rate transmissions. (Source: Cycling '74 forum, "how to avoid flooding Max symbol hash table?".) **Max 9.2 adds a path that skips the symbol table at every step**, per the 9.2 refpages: `dict.serialize @stringmode 1` outputs the result as a string object ("Outputs the string object's name preceded by the word `string`"), `udpsend` accepts that `string` message, `udpreceive @usestring 1` outputs string data "as a string object, bypassing Max's symbol table", and `dict.deserialize` accepts a `string` message. Not yet run in Max here; check the receiving end's RAM before relying on it for a stream.
- **`pattrstorage` supports weighted multi-preset interpolation via `recallmulti <preset> <weight> [<preset> <weight> …]` — weights are auto-normalised across any number of presets.** A common student instinct is to morph between two stored states; `recallmulti` extends this to N-way morphing in one message: `recallmulti 1 0.3 2 0.3 5 0.4` weights preset 1 at 30%, preset 2 at 30%, preset 5 at 40%. The ratio doesn't need to sum to 1 — pattrstorage normalises automatically. For per-element multi-dimensional morphing across multisliders or buffers, `mxj ej.linterp` and `tap.jit.ali` cover the same use case with extra interpolation modes. (Source: Cycling '74 forum, "interpolating between multiple patterns?", Emmanuel Jourdan.)
- **For "hold-until-next-input" semantics — output the previous value when a new value arrives — `bucket` and `zl.reg` are the canonical Max objects.** This is event-state-shifting, not temporal delay. `bucket` is a strict shift register: `bucket 1` outputs the previous value as each new one arrives. `zl.reg` is the more flexible store-one-and-recall register. Time-based objects (`delay`, `pipe`) are the wrong tool — they wait for clock time, not the next input event. (Source: Cycling '74 forum, "Delaying output of number until new number is recieved".)
- **`jit.cellblock` emits the current selection on every selection change — programmatic selection from a parent patch produces output that can re-trigger the parent and create an infinite loop.** When the selection logic and the data-output need to be decoupled, switch UI primitive: the `chooser` object provides "select-an-item" semantics without the data-output coupling. Trying to configure `jit.cellblock` to suppress output on programmatic selection is harder than swapping objects. (Source: Cycling '74 forum, "jit.cellblock - select a cell without getting output".)
- **A message box's RIGHT inlet replaces the box's stored text without triggering output — feed `$1`-template message boxes via the LEFT inlet.** The two inlets are not equivalent. The left inlet both substitutes `$N` arguments AND fires the box's output downstream. The right inlet silently overwrites the body of the message (so `dim 1 $1` becomes whatever was last sent — e.g. the literal `9`) and produces no output at all. Symptom: the downstream consumer receives nothing, AND the next time you open the patch the message box has been mutated to a value that looks like data instead of a template. The fix is per-cord: any `int → message($1-template)` wiring belongs on inlet 0. The general rule is symmetric: when an upstream value needs to BOTH parameterise a message AND trigger its emission, it must arrive at the left inlet. Confirmed by `message.maxref.xml` and reproducible in any patch. *For instance:* `[t b i]` driving a `[dim 1 $1]` formatter — the int outlet wires to inlet 0 of the message box (which substitutes and fires), and the bang outlet fans separately to the downstream object that needs the bang. Mis-wiring the int to inlet 1 produces a silent failure that survives until someone inspects the saved patch's text.
- **A readout message box takes its value on the RIGHT inlet — never add `prepend set` in front of it.** The right inlet of a `message` box replaces the box's contents without output, which is exactly what a display wants; that is the corollary of the previous bullet. Putting `[prepend set]` between the source and the box's left inlet does the same job with one more object and one more cord, and it reads as if the box were part of the logic. The general form: before adding a formatter object, check whether the destination already has an inlet or message that accepts the value as-is (the same instinct as *Prefer an Object's Own Attribute Over an Adapter Chain* in `CLAUDE.md`). Keep `set` for cases where a `message` needs to *receive* it as a message, e.g. through a `[s]`/`[r]` pair or from JS `outlet(n, "set", …)`. *For instance:* the kslider-restrike readout was `v8 → [prepend set] → message(left inlet)`; `v8 → message(right inlet)` is the whole job.
- **Do not grow an object's interface for monitoring — monitor with `print <descriptive-name>`.** A `v8`/`js` outlet, an extra `outlet` in a subpatcher, or an extra message whose only purpose is to let a person watch a value is scaffolding that ships with the patch: it widens the box, adds cords the reader has to trace, and silently implies the value is part of the patch's contract. Wire a `[print NAME]` (the argument labels every line in the Max Console, so several prints stay tellable apart) to an outlet that already exists, or call `post()` inside the JS. Both are trivially removable and neither changes the object's shape. When a value genuinely belongs on the operator's screen, that is a presentation decision, not a monitoring one, and it still should not need its own outlet if the value already leaves the object somewhere. *For instance:* the kslider-restrike `v8` carried a second outlet solely to feed a "stored pitches" readout; the note list was already observable with `[print HELD]` or a `post()` in `report()`.
- **Two `jit_matrix` sources can share one inlet; give them separate inlets only when the receiver must tell them apart.** Two `jit.matrix` objects, one 4 × 3 grey and one 80 × 60 colour, cabled into the same `jit.pwindow` inlet and alternating every 200 ms, each showed cleanly with no mixing and no console errors (John, in Max, 2026-10-04, `patches/max-behavior-tests/`, tab 4). Each `jit_matrix <name>` message arrives on its own, so fan-in is fine wherever the receiver treats every matrix the same. This pitfall used to call it a structural conflict, and the verifier warned on it; both were wrong. Use separate inlets when the receiver needs to know which source a matrix came from. For instance, a `v8` combining `jit.noise colors` and `jit.noise widths` declares one inlet per source and reads the global `inlet`, never the matrix's name.
- **`messnamed(name, msg, …)` from v8 / js, and a `;` message box, reach some named objects and not others — check the one you target.** `buffer~ NAME` is reachable: `; BT_BUF setsize 1000` and `messnamed("BT_BUF", "setsize", 2000)` both resized a `buffer~ BT_BUF` (John, in Max, 2026-10-04, `patches/max-behavior-tests/`, tab 2). This pitfall used to say neither reaches `buffer~`, and that was wrong. A bare `coll NAME` or `table NAME` does not answer by name: the message reaches the hidden object that holds the shared data, not the box. `; BT_COLL store a semi` and `messnamed("BT_COLL", "store", "b", "js")` each posted `xcoll: doesn't understand "store"` and stored nothing; `; BT_TABLE set 0 11` changed nothing, and the `messnamed` version posted `tabledata: bad arguments for message "set"` (John, in Max, 2026-10-04, `patches/max-behavior-tests/coll-table-messnamed.maxpat`). Two paths are known to work for those: (a) `this.patcher.getnamed(<scripting-name>)`, which only reaches the v8's own patcher, then `Maxobj.message("write", …)`; or (b) an explicit `[receive <NAME>_INSPECT] → [coll <NAME>]` wire, then `messnamed("<NAME>_INSPECT", ...)`. v8's wrapper classes (`new Dict(name)`, `new Buffer(name)`, `new JitterMatrix(name)`) read the named data directly and need neither. The recognition signal: JS sends a message that has no visible effect on a named object. Check first whether that object answers by name; a message to a name nothing answers to disappears without an error. (`c2m_inspect.js` tries path (a), then path (b), and returns a setup error if neither lands data; see `reachNamedWrite`.)
- **A script that node runs is not a script Max can load — check the file, not just the code.** Max reads a `.js` into a C string, so **a NUL byte truncates the file at that point**: the source stops mid-line, V8 reports a `SyntaxError` on a line that reads perfectly, and *no* function in the file exists — including every one defined above the NUL. The object then answers nothing, and the Console's other line is `no function <whatever you sent>`, which reads like one missing handler rather than a dead script. node's parser accepts a NUL inside a string literal and runs the file happily, and `node --check` passes it, so a green test run says nothing about whether Max can load the artifact. The general rule: **when the target's loader has constraints the language does not, test the artifact against the loader, not only the behaviour against the language.** For a Max script that means a check for a NUL, for any other control character, for a BOM, and for each function Max dispatches to by name — cheap, and it is the only thing standing between a one-character slip and a day of debugging the wrong layer. *For instance:* `butter_comment.js` carried one NUL written into a cache-key separator by the tool that first wrote the file; 221 passing node tests and a clean `node --check` ran over it for a day while every box in its help file drew nothing. `Butter_tools/tests/butter_comment_headless.js` opens with a `source hygiene` section for exactly this. The separator it needed is gone too — a two-level cache keyed by style and then by string needs no delimiter, so no character has to be absent from both halves.

- **The JS `File` object's `"write"` mode overwrites from offset 0 but does NOT truncate — a shorter write leaves a tail of the previous, longer file's bytes.** The concern is general: any time a `[js]`/`[v8]` script re-writes a file whose new content can be shorter than what was there (re-serializing state that shrank, dumping a smaller payload, rewriting a config), the leftover tail silently corrupts everything downstream that parses the file — and it's invisible until a reader chokes or shows stale data appended to fresh data. The guard is to truncate explicitly after writing: set `f.eof = f.position` (the `eof` property is settable and cuts the file to that byte length) immediately after `f.writestring(...)`, before `f.close()`. *For instance:* `c2m.inspect`'s JSON dump files silently carried a fragment of the previous, longer dump appended after the new content — a success dump followed by the tail of a prior error dump — until `writefile()` added `f.eof = f.position`. (Verified empirically against a live Max 9 v8 session: with the truncate the tail disappears; the `eof`/`position` File properties are confirmed working.) The recognition signal: any "the file has extra junk after the real content" or "the JSON won't parse but looks right at the top" symptom from a JS-written file is this bug until proven otherwise.
- **`table write <path>` emits a single flat line — `table v0 v1 v2 … v(size-1)`** — the literal label `table` followed by every cell value (including trailing zeros up to the table's size), with no `flags`/`data N …;` wrapper. (`coll write <path>` by contrast emits one `key, val val …;` entry per line.) Don't write a parser for a `data N …;` block — that format is not what `table write` produces in Max 9. Parse by stripping any `; { }` punctuation, dropping the leading `table` label, and collecting the remaining numeric tokens. This is a specific case of the general parser-tolerance rule (confirm the actual on-disk format before coding against an assumed one): the assumed `data`-section format produced a silent `{error, raw}` on the first real dump. (Verified against live `table write` output: `table 100 200 … 0 0`.)
- **`udpreceive <port>` (default mode) natively decodes simple OSC binary into Max messages** with the OSC address as a leading symbol followed by the args — `route /foo/bar` matches directly with no CNMAT dependency. The optional symbol argument (`udpreceive <port> <anysym>`) switches to FullPacket mode for downstream OSC-bundle parsers (`OSC-route`, `o.unpack`, etc.) — needed only for bundles or advanced OSC features. Prefer the attribute that says so, `udpreceive <port> @outputformat fullpacket` (other values: `message`, the default, `osc_packet`, `rawbytes`); C74's 9.2 help file uses that form. In 9.2 `port` is an attribute rather than a message, and `@active 0` detaches the object from its port without deleting it; `udpsend` likewise gained `host`, `port` and `active` attributes. For a flat-address one-way listener, `udpreceive <port>` + `route` is the lightest correct setup. Earlier guidance in `multi-user-template/CLAUDE.md` that "Max 9 has no built-in OSC-to-message parser" is misleading — that's true only for OSC bundles, not for simple OSC messages. (Confirmed by `udpreceive.maxref.xml` and empirically verified with the c2m.inspect OSC pathway.)
- **A `v8` / `js` box that names a script without `@embed 1` dies the moment the `.js` does not travel with the patch.** Max's failure is one console line ("can't find file") and a box that accepts messages and does nothing — no red box, because `v8` itself loaded fine. Write `v8 name.js @embed 1` every time (arguments before the attribute: `v8 name.js 15 @embed 1`) **and wire a `[loadmess embed 1]` into the box**: the attribute makes Max use the stored copy when the file is missing, the message makes Max keep the copy when it saves with the file present — verified in Max 9 (2026-09-10), the attribute alone is overridden on save. The converter stores the source inside the box; the verifier warns when either part is missing. Keep the `.js` next to the patch for editing and run `sync` after changing it; sync refreshes the stored copy from the file (and restores a missing file from the stored copy). Rule: `CLAUDE.md > Embed the Script in Every v8 Box`.
- **Max caches abstractions for the session — editing the .maxpat file and reopening the parent does NOT reload the abstraction.** Once an abstraction is loaded into a session, every subsequent instantiation comes from Max's in-memory cache, including freshly-opened parent patches. To pick up edits: close EVERY patch that contains the abstraction (one cached load is enough to keep the stale version pinned), then reopen them — or restart Max. The same applies to an external `.js` file, and **which objects can watch that file is per-object, not per-language**: `js` and `jsui` document an `autowatch` message, `v8` and `v8ui` do not — the V8 objects dropped it, and an `autowatch = 1` line in a script they load is a no-op that claims a behaviour the engine does not have. All four document `compile` ("Recompiles the current file"), which is the cheap way to reload one box without restarting Max. So: `js` / `jsui` with `autowatch = 1` reload themselves; `v8` / `v8ui` keep the copy they loaded first until you send `compile` or restart. (Verified against all four refpages, 2026-09-21, after every `v8ui` in a help file spent a day running a script that had been rewritten a dozen times.) The diagnostic for "I edited the abstraction but my changes aren't showing" is almost always cache-related, not edit-related — the recognition signal is when the patch behaves as if your file change never happened.
- **`textedit` outlet 0 emits `text <symbol>` by default (`outputmode 0`) — a downstream `[setfoo $1]` captures the literal symbol `"text"`, not the typed value.** The handler runs with the wrong argument and the patch silently misbehaves. Three valid fixes: (a) set `@outputmode 1` on the textedit so the value emits as a bare symbol; (b) insert `[route text]` between textedit and consumer to strip the prefix; (c) skip the textedit entirely and bake the value into a `loadbang`-fired message when it's fixed configuration the user shouldn't be retyping at performance time. The general principle: any Max object whose default output is a *list* (not a bare value) silently breaks `$1`-style capture — verify the output format in the refpage before wiring `$N` against it. (Source: confirmed by `textedit.maxref.xml` `outputmode` description; IMMER v2 cloud-config regression, `Invalid URL: text/mu/...`.)
- **Buttons used as pass-through indicators are inline on the cord, not on a side tap.** When a `button` blinks to show that a bang has reached a stage, wire it inline — `upstream → button → downstream` — not as two parallel cords from the same outlet (`upstream → downstream` AND `upstream → button`). The side-tap approach doubles the cord count and misrepresents the signal flow: the button looks like an independent destination rather than a monitor on the path. The inline approach passes the bang through the button before it continues downstream; one cord in, one cord out, button blinks as normal traffic passes. *Recognition signal*: if two cords leave the same outlet and one terminates only at a `button`, that button belongs inline on the other cord instead.
- **Some objects configure range or defaults via creation args, not `@`-attributes — `list_attributes` is the check.** `counter 0 3` sets the min/max range; `@min 0 @max 3` does not exist and would be silently ignored. `metro 500` sets the default interval; `makenote 100 250` sets default velocity and duration. The symptom is a control that silently uses Max's default range regardless of what was written in the spec. Call `list_attributes(<object>)` before writing attributes — when an attr you expect is absent from the list, check the creation arg text in the refpage instead.
- **BEAP clipping files are wrappers — embed the module, don't load the file by name.** Every `bp.*.maxpat` under `packages/BEAP/clippings` is a patcher holding exactly one box: a `bpatcher` with `embed: 1`, the module's patcher inside it, and its own varname (`Gigaverb`, `Freeverb`, `Reverb1`, …). The wrapper patcher has no `inlet` / `outlet` boxes of its own. A `bpatcher @name bp.Gigaverb.maxpat` therefore shows the module but puts everything one level down: cords wired to the box's ports have nothing to land on, and a `pattrforward RV_GIGAVERB::Dry` path reaches nothing because the dial lives at `RV_GIGAVERB::Gigaverb::Dry`. (C74's own `bp.*.maxhelp` files do load by name and record two ports — what Max does with the wrapper at load time is not verified here.) The way BEAP is meant to be used is pasting the clipping, which puts the inner bpatcher box itself into your patch. In a spec that is the `maxpat` field (`SPEC_REFERENCE.md` > *Embedding an existing patcher verbatim*): copy the clipping's single box's `patcher` in, give the box your own `varname`, and its ports and `pattrforward` paths are direct. Found 2026-09-08 in reverb-shootout: four BEAP reverbs silent and four wet-only dial sets ignored.
- **`amxd~`, `vst~` and `bpatcher` show their patcher or plug-in inline only with `viewvisibility: 1`.** The device interface drawn inside the box is the box's patcher view; without `viewvisibility` the object is a plain box with a name. C74's `amxd~.maxhelp` boxes carry `viewvisibility: 1`, `bgmode: 1`, `border: 0`, `lockedsize: 0` and a 525 × 196 rect — mirror those to get the inline device UI. `viewvisibility` is a help-corpus attribute, not a refpage one, so `list_attributes` is where it shows up. **The inline box takes the device's own width**: Max resaved reverb-shootout's 520 px `amxd~` boxes at 403 px (ChamberVerb) and 416 px (Plate Reverb), the devices' presentation widths — so author the rect from the device's presentation extent (read it from the `.amxd`), not from the pane.
- **To change a *box* attribute at runtime, send `sendbox <attr> <value>` into the object's inlet.** A bare `<attr> <value>` message reaches the **object**, which usually has no such attribute and ignores it; the box's own attributes are a separate set, and the prefix is what routes the message to them. Max's `jbox` reference states it for every common box attribute: "If you want to change one of these attributes for an object based on the object box, you need to place the word `sendbox` in front of the attribute name, or use the object's Inspector." So anything the Inspector shows for a box — `hint`, `annotation`, `presentation`, `ignoreclick`, `varname`, the inline-view keys below — is settable live this way, by the operator or by the patch. Do not confuse it with `thispatcher`'s `script sendbox <varname> <message>`, which is the same idea addressed by scripting name from outside the box. **For instance:** `toggle → [sendbox viewvisibility $1] → [vst~ C74_AU:/AUPitch]` shows and hides the plug-in editor inside the `vst~` box while the patch runs, so one plug-in can be opened for editing and folded away again without a second window. (John, 2026-09-15.) The recognition signal: wanting an object's *appearance* to change from the patch, and reaching for a message named after the attribute alone.

- **A box attribute is READ with `getboxattr`, not `getattr` — they are different sets.** The bullet above says a box attribute is *written* with `sendbox <attr> <value>`, because the box's attributes and the object's are two separate sets; the reader is the same story. From a `js` / `v8` / `jsui` / `v8ui` script, `box.getattr("textcolor")` asks the OBJECT, which usually has no such attribute and answers nothing, while `box.getboxattr("textcolor")` asks the box and answers. Max's own `Maxobj` declarations carry both, plus `getboxattrnames()` for the box's list. The failure is the quiet kind: the read returns nothing, the code falls back to whatever default it was written with, and the object draws with that default forever. Try `getboxattr` first and `getattr` second, so a name that lives in either set is found. *For instance:* `butter_comment` read `fontname`, `fontsize`, `fontface` and `textcolor` with `getattr`, got nothing for any of them, and drew every comment in fallback black at 12pt Arial.

- **An `attrui` on a multi-value attribute shows as many fields as the attribute's current value has, not as many as it can hold.** The control is built from what the object reports now, so an object created with no arguments reports one value and the `attrui` draws one number box — which reads as "this attribute only takes one number." Create the object with the value spelled out to full length and the `attrui` draws that many fields. **For instance:** `jit.submatrix` declares `offset` as `type="int" size="32"` (up to one value per matrix dimension), but a bare `[jit.submatrix]` gives a one-number `attrui` for it; `[jit.submatrix @offset 2 2 2]` gives three, and `dim` behaves the same way. The rationale, from the Cycling '74 forum reply to John's post (2026-09-15): a Jitter matrix can have an arbitrary number of dimensions, so the attribute follows the object's actual shape — unlike `jit.matrix`'s `srcdimstart` / `srcdimend` / `dstdimstart` / `dstdimend` / `planemap`, which always expose the maximum. Two consequences when building a patch: give such an object its full-length value in the box text rather than relying on the default, and read a narrow `attrui` as a fact about this object's current value, not as the attribute's limit.

- **A UI object's default size is a convention, not a fact Max publishes — check the box in Max before trusting it.** Nothing in the Max install records the size a new box is created at; it is computed in C per class. Every corpus you might derive it from — a class's own help file, the modal size across all 3,122 shipped C74 patches, the 63 shipped `object-prototypes` — is a collection of boxes somebody already resized, and measured on 2026-09-15 all three disagree with each other and with the converter's own `UI_SIZES` table. `UI_SIZES` is itself partly wrong: it gives `dial` (40, 48) where the shipped prototype and 72 % of Max 9 instances say 40 × 40, and it gives `live.toggle`, `live.numbox` and `live.text` an identical (44, 20) while 96 % of Max 9 `live.toggle` boxes are 15 × 15. So the converter's default is "a size Max shipped for this class", which is a usable box — but when a size matters to a layout, place the object in Max, read its rect, and put that in the spec's `size`. The failure this guards against is the quiet one: a box at the wrong default still opens, still wires, and still works, so nobody looks at it. *For instance:* before the help-file fallback existed, a UI class missing from `UI_SIZES` was sized by the text-width estimate — and since a UI object has no box text, that meant 40 × 22. The repo's own eight shootout patches still carry 268 `attrui` boxes stuck at 40 × 22 from it, too narrow to read the attribute name or its value.

- **`nodes` wired straight to `preset` sends a plain list of weights, not `recallmulti` — so nothing can sit between them.** Its refpage and help say it sends `recallmulti`; a `print` on the same cord shows a bare list (`0. 0.434783 0.`), and `preset`'s own refpage says a list means *recall the last preset*. The direct cord is also what switches on `nodes`'s dynamic mode. So a `v8`, a `list.ease` or any other object put between the two breaks the morph silently. To shape the weights, send `preset` a real `recallmulti <slot.weight> ...` instead, scaling each weight by 0.9999 (C74's `nodes.maxhelp` does this for `pattrstorage`, so a weight of 1 does not roll into the next slot). The weights themselves, measured in Max 9: 1 − d / size, where d is the straight-line distance from the slider to a node's centre and size is its radius, both in the box's 0–1 units; 0 past the edge; **not normalised** (two overlapping nodes both read 0.67 midway). Dynamic mode places node n round a circle of radius 0.375 from the top, clockwise, size 0.23. `nodes`'s middle outlet sends `node i x y size active` for every node on any node change, not only on `get`. (John's sweep, 2026-09-28; built into `butter_nodes` in Butter_tools.)
- **The spec `name` field auto-emits a title `comment` at top-left — it overlaps any comment you place at the top of the patch.** `spec2maxpat.py` renders the spec's `name` as a title comment near `[50, 15]` in the patching view. If the spec also defines its own header/instruction comment at the top, the two overprint into an unreadable smear. Two fixes: (a) omit `name` when you supply your own top comment (recommended — the patch filename already shows in Max's title bar), or (b) keep `name` and place your first comment below the title band (`y ≳ 40`). This is the same "don't add a comment that just restates the patch name" guidance from the presentation rules, but the failure here is *overlap*, not just redundancy. (Confirmed by inspecting generated `.maxpat` geometry: title `[50,15,400,24]` colliding with a `[20,16,520,40]` instruction comment.)

- **A field's location in a data structure is part of its API — confirm where the value lives; never infer it from a sibling that looks similar.** Reaching for the key that fits the *family* rather than the one that fits *this* structure is the same trap as writing `bgcolor` on `live.gain~`, one level up: the code runs, finds nothing, and reports success on zero work. The failure is silent in exactly the way an attribute guess is silent — no exception, no warning, just a no-op that reads as "already clean." Two places this bites in `.maxpat` work specifically: **the embedded Claude2Max spec lives in `box["code"]` on the `text.codebox` (id `obj-spec-embed`), not `box["text"]`** — `extract_spec()` checks `code` first and falls back to `text` for legacy comment embeds, so anything hand-written that only probes `text` misses every modern patch; and **`scans/maxhelp/maxhelp_observed_attrs.json` nests its class map under a top-level `objects` key** alongside `_meta` and `maxclass_counts`, so indexing the file directly by class name returns nothing. *For instance:* a cleanup pass that removed 44 invalid attrs from patch boxes reported "0 spec entries cleaned" and looked finished — it had probed `box["text"]`, so every embedded spec still carried the invalid attrs and the next `sync` would have re-seeded them into the boxes. The same session read `corpus["panel"]["boxes"]` and got `0 out of 0` for a class with 12,920 boxes. The recognition signal is a structural edit that reports **zero** changes where you expected some: treat a zero-count success as an unverified probe, not a clean result, and print the keys you actually found before concluding the data isn't there.

- **A scan that returns the first match needs a discriminator whenever the collection can hold more than one match.** First-match iteration is only safe when a second match is impossible; otherwise it silently prefers whichever candidate sorts earlier, and the choice looks deterministic while being arbitrary. In a `.maxpat` the boxes array is heterogeneous and long-lived — leftovers from prior convert cycles, tutorial comments quoting a format, decoys from a partial edit all coexist — so "the box that contains X" is rarely unique. Prefer the canonical identifier when one exists, fall back to the expected maxclass, and when more than one candidate matches, surface it rather than choosing quietly. *For instance:* `extract_spec()` used to return the first box whose `code` or `text` contains `--- CLAUDE2MAX SPEC ---`, checking neither id nor maxclass. In `4step-sequencer.maxpat` a stray `newobj` (`obj-22`) whose whole text is a 27-character stub spec sorts before the real `obj-spec-embed`, so the patch reports `spec.objects = 0` — and because `convert` consumes whatever `extract_spec` returns, converting that patch would emit a near-empty result and destroy all 24 boxes. The canonical id was already available: `_SKIP_BOX_IDS` names `obj-spec-embed`. The damage was latent and silent — the patch opens fine and the anti-guessing gate reports it clean. **Fixed 2026-08-21**: `extract_spec()` now prefers `id == "obj-spec-embed"`, falls back to `maxclass == "text.codebox"`, names every losing candidate on stderr when more than one box carries the marker, and raises `SpecEmbedError` rather than returning a lesser candidate when the chosen body is truncated or not JSON. **Fixed 2026-09-16**: the discriminator resolved both cases deterministically but only printed to stderr, so `verify_patch` reported a decoy-shadowed or truncated embed as clean — the same silent-acceptance gap the discriminator itself was built to close. `verify_patch_file` now surfaces both as findings: `spec-embed-ambiguous` (WARNING — more than one box carries the marker; delete the stale one) and `spec-embed-corrupt` (ERROR — the chosen embed doesn't parse; `convert` must not run from it). Regression tests: `tests/test_spec_embed_discriminator.py`.

- **A message the object answers itself never reaches a script function of the same name.** Before naming a function in a `v8`, `v8ui`, `js` or `jsui` script, read the object's refpage method list. If the object answers that message itself, Max handles it there and never calls the function. Nothing warns: the box does something else, or nothing visible. *For instance:* a phase 0 test script for Butter_tools had a function `open`, but `open` on a `v8` opens the script editor. The window it was meant to make never appeared, so the messages became `openwin` and `closewin`. The same applies to `compile`, `jsfile`, `read`, `wclose`, `setprop` and the other methods on the `v8` / `v8ui` refpages. Max's JavaScript guide names only `compile`, so the refpage is the list to check. (John, 2026-10-03.)

- **A window a script makes has its own lifetime: show it, find out whether it is closed, and close it yourself.** A window made with `new Patcher()` in a script does not follow the patch that made it, so the script has to manage each stage. Measured in Max 9 (John, 2026-10-03):
  - **It starts hidden.** Send `front()` to show it. Vsynth's `vs_newpatch.js` does the same. `wind.visible` still reads 0 right after `front()`, and 1 half a second later.
  - **Its close button only hides it.** Its boxes stay valid and nothing is freed; only `wind.visible` goes to 0. `front()` shows it again. `bringtofront()` does not.
  - **It outlives its patch.** It stays on screen after the patch that made it closes, so close it with `dispose()` from that script's `notifydeleted()`.
  - **To keep it in front, use `window flags float` then `window exec`.** The `topmost 1` message did not keep it in front.

- **Never read a box a script has seen deleted. Have the box report that it is going.** A `Maxobj` a script holds goes bad when its box is deleted. Reading it, even its `valid` property, posts `object_class_internal: bad object` every time and returns `undefined`, not 0. A `MaxobjListener` on it stays silent at deletion; it fires only on value changes. So polling for deletion fills the console with errors. Have the object announce its own deletion instead: a script object from `notifydeleted()` (Max's JavaScript guide: called "when the JavaScript object is freed"), an abstraction from a `freebang`. *For instance:* the Butter_tools inspector closes when its object sends `_freed`. (John, 2026-10-03.)

- **A list of an app's shortcuts is not the list of keys it takes. Try a key with `key` before choosing it.** `maxinterface.json` lists Max's menu shortcuts, but a key it does not list may still be taken before a patch hears it. *For instance:* the file lists nothing on Cmd-Opt-I, yet `key` never hears it, because Max takes it first. Ctrl-I, Ctrl-Opt-I and Ctrl-Shift-I all reach `key` (modifier values: ctrl 4096, option 2048, shift 512), but macOS beeps for each one. Cmd-Shift-Opt-I did not reach it. So test a candidate shortcut in a patch with `key` wired to a `print`, with the patch locked and then unlocked, before building on it. (John, 2026-10-03.)

---

## Presentation View Design Principles {!layout}

These principles represent the preferred aesthetic and UX approach for Max presentation views. Read and treat as a checklist before starting any presentation layout.

### Action prominence hierarchy
Size communicates priority — the most-used controls must be the largest, most visually dominant elements. Secondary controls are smaller and subordinate. Never give all controls equal visual weight; the user's eye should land on the most important control first without scanning.

### Prefer a labeled message box over a button + comment for one-shot actions
For an operator-facing action the user clicks (save, load, clear, reset, recall, trigger), use a **`message` box whose text is the action's label** rather than a `button` paired with a separate `comment`. The message box combines both jobs — it is the clickable affordance AND it reads as a word ("save", "load"), so it self-documents and takes one object instead of two. A bare `button` is a blank bang with no indication of what it does; labelling it then requires an adjacent comment, which is two objects to place, align, and keep in sync for what a single message box does cleanly.

If the downstream consumer needs a bare `bang` rather than the message's symbol, route the message through a **`button`** — not `[t b]`. Both convert anything to a bang, but the `button` blinks when it fires (so the patching view shows you the action actually happened) and can be clicked directly to fire the chain while testing. `[t b]` gives you the same bang with neither. The operator still sees and clicks the labelled message; the button sits below it in the patching view as a visible confirmation light. (Derived from the Zendrum bank UI: `save`/`load` message boxes replaced button+comment pairs.)

### Group by spacing first, and add a panel only when spacing is not enough

Space alone tells the reader what belongs together: things close to each other read as one group. So the gap inside a group is always clearly smaller than the gap between groups, for instance 5–10 px between a control and its neighbours, 30 px between groups. Lay the groups out that way first. Then add a panel only where spacing does not separate them, for instance where a dense presentation packs groups close together. Help files rarely need more than spacing and section headers. Use one grouping device per area: spacing, or a panel, or a line, not all three. (John, 2026-10-04, from a design-principles review.)

### Use a fixed spacing scale, and line things up on shared edges

Pick a few gap sizes and use only those, for instance 5, 10, 15 and 30 px: 5 between a control and its label, 10 between rows inside a group, 15 for panel padding, 30 between groups. Gaps chosen one by one ("this looks about right") come out as 7, 12, 18 and 22 px, and the layout looks unsettled without the reader knowing why. Line controls up as well. Controls in a column share a left edge, and controls in a row share a top edge or a centre line. The same kind of control sits in the same place in every group, so the eye finds it without searching. This is the presentation view's version of *Keep boxes on the grid the patch already uses*. (John, 2026-10-04.)

### Panel-based grouping
When spacing is not enough (see above), use dark rounded panels (`panel` objects with rounded corners and a dark fill) to cluster related controls. The panel boundary is the group label — controls inside share a purpose. Do not mix unrelated controls inside one panel. Leave consistent padding (≈15 px) between panel edge and contents.

### Presentation panels live in the background layer — Binding Rule {!core}

A panel is scenery. It groups controls, it is never a control, and while someone edits the patch it must not be selectable, draggable, or in the way of a click. Three settings together make that true, and every presentation panel gets all three:

1. **`background: 1` on the panel box** — Max's *Arrange > Include in Background*. Max's user guide: background objects "will always be rendered behind objects in the foreground, though both may appear in Presentation Mode."
2. **`bglocked: 1` on the patcher** — Max's *View > Lock Background*. The user guide again: "When the background is locked, objects in the background cannot be selected." In a spec this is a root key next to `width` / `height`. The converter writes it to the patcher only when the spec sets it (Max's own default is 0, and the converter never exceeds Max's defaults); `sync` mirrors the patcher's value back, so a lock set or released in Max survives the next convert.
3. **The panel placed after every non-panel box** in the `boxes` array, so it paints behind everything. The converter does this on its own — declare panels wherever reads best in the spec.

The verifier checks the two the author writes: `panel-not-background` on a presented panel without the attribute, and `panel-bglocked-missing` on a spec with presented panels whose root lacks the key.

For instance: `reverb-shootout` was first built with one panel per section, declared next to that section's controls. Every panel painted over the controls declared before it, and every panel was selectable while editing. Ableton's own ABL Effect Modules set `background: 1` on 83 of 85 panels. No shipped C74 help file locks its background (0 of the 584 that carry the key) — help files are meant to be taken apart — but a performance patch is not a help file.

Tutorial highlight panels (`tut-panel-N`, see `TUTORIAL_GUIDELINES.md`) follow the same rule; their `hidden: 1` is runtime state layered on top of it. The name `locked_bgcolor`, which earlier tutorial code wrote on each panel, is a `p`-box attribute — a panel silently ignores it.

### Section headers inside panels
Place a small comment at the top-left of each panel naming the group (e.g. "capture", "playback", "output size"). Keep it brief — one short phrase. This is the panel's title, not a label for any individual control.

### Object boxes keep their text — budget the width, then the wrapped height — Binding Rule {!core}

A `newobj`, `message` or `comment` shown in the presentation shows its whole text; a `presentation_rect` narrower than the text does not clip it. Max wraps the text onto more lines (recorded as `presentation_linecount`) and the box grows downward — measured on C74's shipped help patches: 22 px for one line at the default font, then 14.5 px per extra line (37, 52, 66, 81, 96 px for 2–6 lines for messages and comments; an object box is 35 px at two lines, then the same step — Max wrote 35 back into reverb-shootout). One-line comments have a floor too: Max resaves an 18 px Monaco-11 label as 20 px. A box given `[x, y, 160, 22]` for a 36-character object text is therefore drawn 160 × 37, over whatever sat 22 px below it — or, if the line count is left unset, drawn wide enough for one line, past the panel's edge. So, for every presented text box:

1. **Choose the width from the panel**, never from the text: inner width minus the padding.
2. **Count the lines** the text needs at that width — the converter does this (`wrapped_lines`) and writes `presentation_linecount` and the height (`wrapped_height`) for any multi-line box.
3. **Budget the vertical space for the taller box** — compute the next row's y from this box's *wrapped* bottom, and grow the panel — exactly as *Every presentation row needs its own vertical budget* says for controls.
4. **Run the overlap check after converting**; a box that wrapped taller than planned lands on the row below.

Object boxes carry their arguments and attributes in the text (`abl.dsp.darkhall~ @mix 1. @size 0.5`), so they are the boxes most likely to be wider than a pane. For instance: reverb-shootout's six `abl.*` boxes were placed at 160 × 22 under their controls and drew either past the pane's right edge or two lines tall; the fix was the 160 px width plus a 37 px budget and a taller pane. (John, 2026-09-08.)

### Number UI controls down each column, then left to right — Binding Rule {!core}

Two different things get numbered, and they read differently:

- **Objects arranged on screen** — panes in a presentation, boxes in the patching view — keep the **horizontal** order: left to right along a row, then the next row. That is how the layout is built and how a reader scans it.
- **Items inside a multi-column UI control** — a multi-line `tab` / `live.tab`, a column of `message` boxes, a bank of buttons, a `jsui` grid — read **vertically**: top-to-bottom within a column, then the next column:

```
1 3
2 4
```

never `1 2 / 3 4` inside a control.

Two consequences for the control case:

1. **The stored item order follows the grid Max actually draws.** A tab fills row by row, so the transposition depends on the column count: with one column the stored order is the conventional order (`1 2 3 …`, nothing to transpose); with `cols` columns and `rows` rows, row-major position `i` holds slot `(i % cols) * rows + i / cols + 1`, and a `v8` maps the index back to the slot (it is also where the selected pane gets highlighted). Pin the grid with `live.tab @num_lines_presentation N` (and `@num_lines_patching`) and **confirm the drawn column count in Max before choosing the order** — a transposed list on a single-column tab reads as jumbled. Plain `tab @multiline 1` wraps by width and gives no fixed row count.
2. **When the same items appear in a control and in a layout, the numbers are shared; only the reading direction differs.** The layout's row order gives the numbers; the control shows the same numbers down its columns.

For instance: reverb-shootout's panes are numbered 2–16 along their rows (six `abl` panes, then the BEAP / AU row, then the `amxd~` rows). Its `live.tab` was first stored for 2 columns — `"1 DRY" "9 BEAP Freeverb" "2 Live-Reverb" "10 BEAP Reverb1" …` — which reads down two columns only when two columns are drawn; on John's screen it drew one column and the numbers looked jumbled, so the tab is now one column of 16 in conventional order. (John, 2026-09-08.)

### A comparison pane leads with the control that is the effect's reason to exist — Binding Rule {!core}

A pane in a comparison patch (a shootout, a bench, a help-style demo of one object among many) leads with the control that is the effect's reason to exist. A delay pane without its delay time, or a filter pane without its cutoff, has failed even if every other attribute is there: the operator came to hear what the object does, and the first control has to be the one that does it. Order the rest by how the operator thinks about the effect, not by the refpage's alphabet. The settings have to let the pane demonstrate that purpose, too: a feedback delay loads with audible feedback, a resonant filter with audible resonance — an effect loaded at the setting where it does nothing has not been demonstrated, whatever its controls show. For instance: the delay-shootout's `abl.device.delay~` pane first shipped eight attruis and no `delay` — the one attribute that makes it a delay — because the attribute is a two-value list and was skipped as awkward. (John, 2026-09-08.)

### A transparent button over a comment makes a label clickable

A transparent button over a comment is the sanctioned way to make a label clickable. A comment in a locked patch lets clicks through to whatever is under it (John, 2026-10-04), so the button gets the click whichever comes first in the file. Transparent means transparent: nothing of the button shows, not its background and not its outline; the operator sees only the comment. The button's outlet does the work the click means (in the shootouts: `button → [tab index] → s TABSEL → live.tab`, so clicking a pane title selects that effect). The verifier's `presentation-overlap` rule recognises a button whose `bgcolor` alpha is 0 over a comment as this pattern and does not report it. (John, 2026-09-08.)

### Color as semantic signal
Follow this palette consistently:
- **Red** (`1. 0. 0. 1.`) — live/active state; critical or high-priority labels
- **Amber/orange** (`1. 0.55 0. 1.`) — secondary important labels; changed objects
- **Blue background** on number boxes — indicates a saved/persistent value
- **Red button** — write/store action (irreversible or important)
- **Green button** — read/recall action (safe)
- **White/light** — standard labels and controls

**Use the strong colours sparingly.** An accent only stands out against things that are not accented. If red and amber appear on every label, nothing stands out and the reader cannot find what matters. Keep the strongest colour for one or two things per view: the live state, the one action that cannot be undone.

**Never let colour carry meaning alone.** About one man in twelve cannot tell red from green, so to them a red store button and a green recall button look the same. Every coloured control also says what it does in words: a message box reading `store` or `recall`, or a label beside it. The colour then repeats the meaning; it is never the only place the meaning lives. (John, 2026-10-04.)

### Monospace font throughout
Use a monospace font (e.g. `Courier` or `Monaco`) consistently across all comment labels and UI text in presentation view. It gives a technical-but-legible character and makes the layout feel intentional.

### Use three or four text sizes, each with one job

Give every piece of text a role, and give each role one size: for instance title, section header, label and note. Pick the sizes once per patch, for instance 18 for the title, 13 for section headers, 12 for labels (Max's default), 11 for notes, and use no others. A size picked box by box drifts, and six slightly different sizes read as a mistake rather than as an order of importance. Tell levels apart by size and weight first, colour second. Do not shrink text below 11 for looks: small text that adds atmosphere but cannot be read is a common fault of themed interfaces, the lcars and nostromo themes included. (John, 2026-10-04.)

### Label placement
Labels go to the **right** of their control — never above, never below (unless vertical stacking is forced by space). Align label baselines with the control's vertical center.

### A comment's text must contrast with its own background — check every comment, in every view it appears in

A comment is readable only if its `textcolor` reads against whatever is directly behind the text. When a comment carries its own `bgcolor`, that background is what's behind the text, in both views — the patcher canvas and any presentation panel are irrelevant. So the pair `bgcolor` / `textcolor` has to contrast on its own, per comment. The trap is a shared label helper that stamps one background onto every label and then lets a caller change only the text color: the caller reasons about the panel or the canvas, forgets the stamped background, and produces dark-on-dark or light-on-light text that reads as a blank box. For instance: a patching-view note was given dark ink so it would show on Max's light canvas, but the helper had already given it the dark panel background, and the note was unreadable. A comment that lives only in the patching view usually wants no `bgcolor` at all — the default comment is what the canvas is calibrated for. Before handing over any patch, scan every comment that sets both attributes and confirm their luminances differ; a one-line luminance diff over the spec is enough (see the check the kslider-restrike session ran).

"Differ" has a number: the contrast ratio between text and background is at least **4.5 : 1** for ordinary text and **3 : 1** for large text (18 pt and up, or 14 pt bold). These are the WCAG accessibility figures, the web's standard for readable text. The ratio is `(L1 + 0.05) / (L2 + 0.05)`, where L1 is the lighter colour's relative luminance and L2 the darker one's. A pair that only "looks different" on one screen can fail on a projector or for a reader with weaker eyesight; the number holds everywhere. The verifier's `comment-contrast` check applies both figures to every comment that sets both colours, reading `fontsize` (in points) and `fontface` (1 and 3 are bold) to tell large text from ordinary. (John, 2026-10-04.)

### An object that draws its own text takes its colour from the patch, not from a constant — Binding Rule {!core}

A `jsui` / `v8ui` script, or anything else that paints text itself, has no colour of its own to fall back on, and Max patches come in light and dark. So the default is **the patcher's own `textcolor`**, which Max documents as *Comment Text Color* and which follows the theme — not a constant the author picked while looking at one canvas. A hard-coded black is invisible on a dark patch and a hard-coded white on a light one, and neither reports anything: the object draws, the text is there, and nobody can see it. `this.patcher.getattr("textcolor")` is what C74's own help-file scripts ask (`help/resources/helpdetails.js`), with `locked_bgcolor` for the background behind it.

The same holds for a `comment` in the patching view, which is why the rule above says a patching-view comment usually wants no `bgcolor`: **it wants no `textcolor` either.** Max's default is calibrated for whichever canvas the reader is on, and a grey chosen for a light patch is unreadable on a dark one. Set a colour when the colour carries meaning (the semantic palette above), never to "look right" against the canvas in front of you.

Where a box does carry its own `textcolor`, that wins — with one wrinkle worth knowing: an unset box reports opaque black, so a script cannot tell "the author chose black" from "nobody chose anything". Treat opaque black as unset and fall back to the patch's colour; leave a way to ask for black explicitly that is never second-guessed.

For instance: `butter_comment` defaulted to `[0,0,0,1]`, and every instance in its own help file drew black text on Max's dark canvas. The fix was one function — box `textcolor` if it carries a non-black one, else the patcher's, else black — and the captions around them, which had been given a dark grey for a light canvas, had their `textcolor` removed entirely. (2026-09-21.)

### Every presentation row needs its own vertical budget — labels are boxes, not overlays

A comment in the presentation occupies its full `presentation_rect`, and Max will happily draw the next control on top of it. Stacking rows by eye almost always underestimates the space a label between two controls needs. Compute vertically the same way the horizontal-spacing rule computes across: `next_y = prev_y + prev_height + gap`, with a gap of at least 8 px, and grow the enclosing panel to match. For instance: a keyboard hint at y 176 with height 20 ends at 196, so a flush button at y 190 sits on top of it and both are unreadable. After converting, do not trust the eye — run a rectangle-intersection test over every presented non-panel box and treat any hit as a layout bug; also confirm each presented box lies inside the panel meant to hold it.

### Comment text starts inside the box — compensate for left-alignment
Max `comment` objects have internal left padding: the text starts a few pixels right of the box's left edge. The offset is approximately 4 px at common UI font sizes but varies with font and size. When precise visual left-alignment between a comment label and a UI object is required, offset the comment's x coordinate leftward and verify visually — do not assume 4 px is exact.

### Comment width is user-set; height is automatic — never override either independently

Max `comment` objects auto-wrap text based on the box's width (`patching_rect[2]`). Height (`patching_rect[3]`) is computed automatically by Max from the width and the wrapped content — it is **not** an independent dimension.

**In a spec:** `size` must be a two-element `[width, height]` list. `build_box` unpacks it as `w, h = obj_spec["size"]`, so a one-element `[width]` raises `ValueError` and the conversion fails — an earlier version of this paragraph said to set only `size[0]`, which does not work. Width is the dimension you actually choose; treat the height you write as nominal and derive it from the number of wrapped lines you expect (roughly `14 * lines + 6` at fontsize 10). If a comment overflows its layout area, narrow `size[0]` — do not add explicit `\n` line breaks, since auto-wrap is the correct mechanism.

**Sync:** `sync` records `size` whenever a box's saved width or height differs from what convert would write with no `size` at all (the `UI_SIZES` default, or the text-width estimate at 22 px), so a comment narrowed in Max, or a box widened for cord clearance, survives the next convert. It also takes the box's value for any attr the spec already names — an Inspector edit, a `v8ui`'s declared attribute changed in Max — because the patch is the source of truth. Before 2026-09-12 a one-line box's width change and a changed attr value were both dropped on sync and written back stale on convert (`tests/test_sync_follows_box.py`).

### Reset affordances co-located
Place reset buttons **inside** the panel they affect, near the bottom of the group. Never put a global reset in a utility area separate from the controls it resets.

### Preview embedded in the UI
When the patch has a live preview (camera, video, generated image), embed it in the presentation view as a `jit.pwindow` within one of the panels. Do not rely on a separate floating window.

### Store/recall isolated
Group settings persistence controls (store, recall, notes about what is saved) in their own panel, visually separated from parameter controls. This prevents accidental triggering and makes the save workflow explicit.

### When bgcolor changes, audit all object color attributes

Max's default color attributes for UI controls are calibrated for its standard dark canvas. Whenever a theme changes the background significantly — lighter or darker — many of those defaults become invisible against the new background. This applies in both directions: a cream/white theme can hide dark-defaulted chrome; a deep-black theme (like LCARS) can hide light-defaulted fills.

The concern is not just fill colors. Selection chrome (`@tricolor`, `@trioncolor`), focus rings, text colors, border colors, and other object-specific color attrs are all independently set and may all need overriding. Inspect the Color section of the Inspector for every control type used in the patch when applying or switching a theme — don't assume anything adapts automatically.

### Themes carry graphic elements, not just colors
Applying a theme from `c2m-themes/` to a Max presentation view is more than color substitution. Most themes carry characteristic **graphic elements** — rails, headers, pills, wedges, primitive shapes, hard-offset shadows, scanlines — that must be added as actual Max objects (`panel`, `comment`, or `jsui`) in the presentation view, not just attribute changes on existing controls. Before applying a theme, read its CSS file *and* the per-theme caveat in `c2m-themes/README.md` to identify these graphic elements. For instance:

- **LCARS / LCARS-Bold** — vertical left **rail** (full-height amber/orange `panel`, pill corners), **top header bar** with large display-font title, **section pill labels** along the rail, **secondary-color accent blocks**.
- **Soviet** — diagonal red **wedges** as section markers (translate the `clip-path: polygon(0 0, 100% 50%, 0 100%)` motif into a triangle-shape `panel`).
- **Bauhaus** — primitive **shapes** mapped to accents: red = circle, blue = square, yellow = triangle.
- **Memphis** — **hard offset shadows** (`4px 4px 0 ink`) on every panel, plus pill/sharp corner mix.
- **Nostromo / Territory** — **scanline overlays** rendered as a `jsui` repeating-gradient canvas above the panel layer.

Themes with `--c2m-frame-rail-show: 1`, a non-`none` `--c2m-frame-scanline`, or a non-`sharp` `--c2m-frame-corner` are signaling graphic elements that must be drawn. A themed patch without its graphic elements reads as "wrong colors on a default Max patch," not as the theme. Plan for these elements in the presentation layout from the start — they consume real space (the LCARS rail alone is ~70 px wide and the header bar ~40–64 px tall), so existing controls must be shifted to make room.

---

## Output-Only UI Objects {!core}

When any UI object is used purely for display (not user input), disable interaction and remove interactive visual affordances so users don't accidentally edit displayed values. For a number box: set `@ignoreclick 1` to disable interaction and `@triangle 0` to remove the edit arrow. The specific attributes vary by object type — apply the equivalent for toggles, sliders, etc.

---

## UI Layout — Label and Control Spacing {!layout}

Label overflow into adjacent controls is the most common layout mistake. Follow these rules on every spec.

### Label width estimation

Plan for a monospace font whatever font the patch sets (see *Plan every width for a monospace font*): **~10 px per character + 10 px padding**. The table below uses the older, narrower estimate of ~7.5 px per character + 8 px, so treat its widths as a minimum:

| Label text length | Estimated width |
|------------------|----------------|
| 4–5 chars ("CLEAR", "SIZE") | ~48 px |
| 6–7 chars ("EXPORT", "LABELS") | ~60 px |
| 8–9 chars ("GENERATE", "FONTSIZE") | ~74 px |
| 10–13 chars ("COLOR SCHEME", "FONT SIZE") | ~100 px |

### Horizontal spacing rule for a row of labeled controls

```
next_x = prev_x + max(prev_label_width, prev_control_width) + 20
```

Always compute this left-to-right before placing any object. Never eyeball it.

### Message box width

Max auto-sizes message boxes to fit their text. Use `size` to fix widths explicitly when placing them in a row:

- "bang" → 40 px
- "clear", "export" → 50 px
- "exportpanel", "importpanel" → 82 px
- Default minimum: 50 px

### Routing object widths (prepend, loadmess, pack, etc.)

These sit below visible controls and overlap silently if columns are too close.

Estimated widths (text chars × 7.5 + 14 px, +15% safety margin):

| Object text | Estimated width |
|-------------|----------------|
| `prepend colorscheme` | 155 px |
| `prepend showlabels` | 150 px |
| `prepend fontsize` | 130 px |
| `prepend bang` | 85 px |
| `loadmess 1` | 80 px |
| `loadmess 11` | 85 px |
| `print name` | 80–95 px |

**Rule:** when routing objects for adjacent columns sit at the same `y`, confirm:
```
col[n+1].x  ≥  col[n].x + routing_object_width[n] + 15
```

### Content-driven sizing

Size controls and UI elements based on their content, not the patch window. The window should adapt to the content — not the other way around.

- **Multislider**: width = `step_count × 40–50 px` (40px/step is the usable minimum; 50px is comfortable for editing). For an 8-step sequencer: 8 × 50 = 400 px. Never derive width from the patcher window size.
- **jsui / jit.pwindow / textedit**: size for expected content, leaving at least 20–30 px margin on each side. A 560 × 340 jsui in a 740 px patch reads better than one that nearly touches both edges.

### Title comments

Do **not** add a `comment` object whose text simply restates the patch name. The patch name already appears in Max's title bar. Only add a title comment when the patch name alone doesn't convey what the patch does, or when the patch will be embedded as a subpatcher (where the title bar isn't visible).

The converter automatically generates a title comment from the spec's `name` field — do **not** also add an explicit title object (e.g. `lbl_title`) in the spec's `objects` map. Doing so creates two title comments in the patch.

### Standard column offsets for a 3-column parameter row

For a row of three labeled controls (e.g., scheme menu + toggle + number box) in a 740 px patch:

- Column A: `x = 10`  (umenu / wide control + `prepend colorscheme` ending ≈ x=165)
- Column B: `x = 180` (toggle / narrow control + `prepend showlabels` ending ≈ x=330)
- Column C: `x = 355` (number box + `prepend fontsize` ending ≈ x=485)
- Utility objects (print, etc.): `x = 495`

Adjust proportionally for narrower patches.

### Loadmess init chains

Prefer the shortest chain: `loadmess` → UI control (toggle, number box) → the control fires and propagates through its prepend → jsui. Do **not** also wire `loadmess` directly to the prepend — that double-fires the init message.

### Presentation rect format

After converting, post-process the .maxpat to add `presentation_rect` to each presented box. Write it as **`[x, y, w, h]`** — same format as `patching_rect`, not two corners. (Note: `getrect` *responses* use two corners `x1 y1 x2 y2`, but JSON storage attributes always use `x y w h`.)

---

## Shipping a Community Max Package

When packaging a Max abstraction, external, or set of patches for distribution (Package Manager, GitHub release, etc.), follow the canonical Max-package layout. Anything inside this directory shape becomes discoverable to Max via the standard search path, and a properly-formed refpage XML makes the package's objects automatically I/O-resolvable in Claude2Max specs without any per-object override. The converter finds the refpage when the package sits in Max's built-in `C74/packages` or in the user packages folder `~/Documents/Max 9/Packages` (a symlink there counts). It looks in `docs/`, `docs/refpages/`, `docs/refpages1/`, and one domain folder under any of those three — so `docs/jit.fx/`, `docs/refpages/max/`, and `docs/refpages1/common/` are all found, matching the real shapes Jitter Tools, RNBO, and Gen ship. Built-in packages are searched first, so a Cycling '74 page wins a name clash. The same folders are read for `interfaces/obj-qlookup.json` and `interfaces/max.db.json`.

```
your-package/
  package-info.json              ← required metadata; declares Max version + OS support + homepatcher
  patchers/<obj>.maxpat          ← the abstraction itself
  externals/<obj>.mxo (or .mxe)  ← compiled external (if any)
  javascript/<name>.js           ← JS implementation backing an abstraction
  javascript/<name>_config-example.json  ← example user config (if needed)
  help/<obj>.maxhelp             ← help patch (homepatcher reference)
  docs/<obj>.maxref.xml          ← refpage so right-click → Reference works
  extras/<name>.maxpat           ← optional setup patches (Extras menu)
  media/                         ← optional images, audio, etc.
  icon.png                       ← package browser icon
  README.md                      ← repo-level docs
  license.txt                    ← license
```

**`package-info.json` minimum**:

```json
{
  "name": "your-package",
  "version": "1.0.0",
  "author": "...",
  "description": "...",
  "tags": ["..."],
  "max_version_min": "8.0",
  "max_version_max": "none",
  "os": {
    "macintosh": {"min_version": "none", "platform": ["x64", "aarch64"]},
    "windows":   {"min_version": "none", "platform": ["x64"]}
  },
  "homepatcher": "<obj>.maxhelp"
}
```

**`docs/<obj>.maxref.xml` schema** — the canonical Max refpage shape, parsed by `RefpageCache._parse` in `spec2maxpat.py`:

```xml
<?xml version="1.0" encoding="utf-8" standalone="yes"?>
<?xml-stylesheet href="./_c74_ref.xsl" type="text/xsl"?>
<c74object name="<obj>">
  <digest>One-line description</digest>
  <description>Longer prose description.</description>
  <metadatalist>
    <metadata name="author">...</metadata>
    <metadata name="tag">...</metadata>
  </metadatalist>
  <inletlist>
    <inlet id="0" type="list"><digest>...</digest></inlet>
  </inletlist>
  <outletlist>
    <outlet id="0" type="list"><digest>...</digest></outlet>
  </outletlist>
  <methodlist>
    <method name="..."><arglist /><digest>...</digest></method>
  </methodlist>
</c74object>
```

A package built to this layout becomes I/O-resolvable in Claude2Max specs automatically — `RefpageCache` reads the inlets/outlets from the XML, no `inlets`/`outlets`/`outlettype` overrides needed in the spec. (Source: `dirigera-max` (maceq687, MIT) — exemplar of properly-shipped community Max package, analyzed during the 2026-05-03 c74 projects crawl.)
