# Spec: "Where to look"

16 December 2026 · Richard Sage · for Claude Code, in the Open Housing Operating Model repository

Work through this in one pull request, or two if the TSM link changes (see "Changes to the TSM layer") are large enough to deserve their own. Where this spec is silent, choose the simplest option and record it in the pull request. Stop and ask Richard about anything listed as needing his agreement.

A new tool page in the atlas that answers one question: **"This TSM result isn't where we want it. Where in our organisation should we look?"**

It joins up what the model already holds, so the answer is the same for everyone, can be checked, and links to its sources:
- the **TSM layer**: which functions drive and influence each measure
- the **services**: which requests rely on those functions
- the **regulation layer**: the law and standards behind them
- the **AI and communications layers**
- the **information model**: where records change hands
- the **published TSM results** for every landlord

It doesn't use AI. It's the dependable counterpart to the "Ask your AI" page, and it hands over to it for the parts that need a conversation.

## Who it's for

- **Boards and executives** looking at a falling or bottom-quarter result.
- **Performance and insight teams** preparing a "deep dive" on a measure.
- **Service leads** asked "what are we doing about TP09?"
- **Tenant panels** scrutinising their landlord's results.

## The page

`where-to-look.html`, a tool page in the Tools sub-navigation, after "Information model". It can be opened from:
- the Tools page, with its own card
- the TSM layer panel in the atlas: a "Where to look" link next to each measure
- the landlord results view: a "Where should we look?" link next to each result in the bottom quarter, or that fell year on year
- a link that recreates any view: `where-to-look.html?measure=TP09&landlord=L4240`

### 1. Choose what to look at

Two ways in, side by side:
- **Pick a measure.** All 22 measures, grouped by the TSM themes (repairs, safety, complaints, engagement, neighbourhood, overall). Each shows its code and plain name. Perception measures are labelled "tenants' view" and management measures "landlord's figures".
- **Pick a landlord.** The same searchable landlord picker as the atlas's landlord results. Then the page lists that landlord's measures that most need attention, worst first, and the user picks one:
  - results in the **bottom quarter** of comparable landlords, using the peer groups the landlord results already use
  - results that **fell** between the two most recent published years (see "What counts as a fall", below)

  Show both lists, with the actual numbers, so people can judge for themselves. Say beside them: "Small changes from year to year can be down to who answered the survey, so look at the numbers, not just the label."

#### What counts as a fall

Decided by Richard:
- **Tenants' view (perception) measures, and management measures that are a percentage:** a fall is a change of **3 percentage points or more** in the worse direction since the previous year.
- **Management measures that are a rate,** such as cases per 1,000 homes: a fall is a change of **10% or more** in the worse direction.
- **Measures where higher isn't clearly better or worse,** such as the number of complaints or anti-social behaviour cases per 1,000 homes (more can mean residents find it easier to report): show the change, but never label it a fall. Say why on the page.
- Record which direction is "worse" for each measure in `measures.yaml`, with these three cases, so the rule is data, not code, and the page and atlas use the same thing.

### 2. The measure

A header for the chosen measure:
- the code and full name
- what it measures, including its notes from `measures.yaml`, for example "asked of tenants who made a complaint in the last 12 months"
- whether it's the tenants' view or the landlord's figures

If a landlord is chosen, also show:
- **their result for each published year**, the change, their quartile among comparable landlords, and the sector median
- a **small chart:** a dot strip of all comparable landlords for the latest year, with this landlord highlighted, plus last year's position as a hollow dot. Follow the atlas's existing chart style and colours, with a text alternative that states the numbers.

### 3. Where to look

The main section. For every function the TSM layer links to the measure, **"drives" first, then "influences"**, show a card containing:
- **the function:** its code, name and function area, and its activities, folded away by default
- **what residents experience:** the services and requests that rely on this function, from `services.yaml` `uses`. This makes the link between the work and the measure concrete. For example, "Make a complaint" and "Escalate my complaint" rely on 14.1 and 14.2.
- **the rules:** the regulation linked to the function, marked "requires" or "shapes", with any changes coming in the next 12 months highlighted. For example, the Complaint Handling Code behind CH02.
- **where information changes hands:** if the function is in an information model flow, the handoffs into and out of it, with a link to that flow on the Information model page.
- **AI and communications:** a one-line summary across the function's activities, for example "3 of 5 activities could be augmented; complaint decisions stay with a person", and whether communications lead, shape or inform the work.
- **link:** "See it in the atlas", opening the function.

### 4. Questions to ask your own data

A short list of the questions a good analyst would ask first, specific to the measure. This is curated content, not generated.
- Add a new data file, `layers/tsm/questions.yaml`, with 4 to 6 questions per measure, and for each one the data you'd need to answer it.
- Write the first set for all 22 measures, in plain English. Example for TP09:
  - "What share of complaints are about repairs? Has it changed?"
  - "How many stage 1 responses met the Complaint Handling Code timescales? Did satisfaction differ for those that didn't?" (needs: complaint log with dates and outcomes)
  - "Did the complainant get what was promised in the remedy?" (needs: remedy tracking)
- Mark the whole file as **draft, not yet reviewed**, with an empty `reviewed_by` field, and show "Draft questions, not yet reviewed by a performance specialist" on the page, as Housing clocks and Housing updates do. When someone has reviewed them, their name goes in `reviewed_by` and the label changes.
- Validate the file in the build. Every measure has questions, and every question has a "data needed".

### 5. Measures that move together

Two short lists:
- **Measures that share functions with this one:** from the TSM layer. For example, TP09 and CH02 share 14.1 and 14.2.
- **Measures that move with this one across landlords:** worked out from the published TSM results, as the correlation between this measure and each other measure across all landlords in the latest year.
  - Show the top five, each with a plain-English strength ("strongly", "moderately") and the number of landlords.
  - Say plainly beside it: "This shows which results tend to be high or low together across landlords. It doesn't show that one causes the other."
  - Work it out at build time, not in the browser, and publish it in `layers/tsm-correlations.json` for anyone to check.

This section also solves a gap. **TP01 overall satisfaction has no functions linked in the TSM layer**, because everything affects it. For TP01, show this section first and explain why. Don't invent links.

### 6. Take it further

- **"Ask your AI about this":** a prompt pre-filled with the measure, the landlord's results and the functions above, ready to copy into the "Ask your AI" page's workflow with `model-for-ai.md`.
- **"Copy as text":** the whole view as plain text for a board paper or email, with the link to recreate it.
- **Print:** a clean print layout, one measure per page.

## Changes to the TSM layer

Building this page will expose weak spots in the TSM links. Make these as part of the work, each with a short reason in the pull request, and stop to ask Richard about anything beyond them:
1. **Check every measure has at least one link,** except TP01, which is handled by section 5. Today NM01 and CH02 have only two links each. Check whether that's right.
2. **Consider cross-area influences** where the sector broadly accepts them. For example, repairs functions (11.1, 11.3) arguably *influence* TP09, because many complaints are about repairs. Add these as "influences", never "drives", and list each one in the pull request so a steward can challenge it.
3. **Don't change "drives" links** without Richard's agreement.

## How it's built

- **The page:** a new page template, `site/pages/where-to-look.html`, rendered by the build like the other tool pages, with its own entry in `PAGES` and in `scripts/check_site.py`.
- **Data:** the build adds what the page needs to its embedded data:
  - measures and links
  - services and requests by function
  - regulation by function
  - flows and handoffs by function
  - questions
  - the correlations

  Landlord results stay in the existing `layers/tsm-results.json` and are fetched only when a landlord is picked, as in the atlas.
- **Reuse, don't copy:** reuse the atlas's landlord picker, peer group and quartile code by moving them into `site/partials/common.js` or a new shared partial, not by copying them. The atlas and this page must always agree on a landlord's quartile.
- **Accessibility:** the same standard as the rest of the site, WCAG 2.2 AA:
  - real controls with labels
  - the view announced to screen readers when it changes
  - keyboard only
  - light and dark mode
  - 320px wide
  - charts with text alternatives
  - symbols as well as colours where colour carries meaning, following the atlas's "Show symbols" setting
- **Plain English** throughout. Measure codes always appear with their names.

## Done when

- **Pick a measure:** any of the 22 measures shows its header, where to look, questions, and measures that move together.
- **Pick a landlord:** a landlord can be picked, their measures needing attention are listed correctly, and their quartiles match the atlas for the same landlord and year.
- **Questions:** `questions.yaml` has draft questions for all 22 measures, marked as not yet reviewed, and the build validates it.
- **Correlations:** they're published and shown with the caveat, and TP01 is handled as described.
- **Links:** `where-to-look.html?measure=…&landlord=…` recreates a view, and the atlas links into the page from the TSM panel and the landlord results.
- **Checks:** the accessibility checks pass on the page, with and without a landlord picked.
- **Changelog:** there's an entry, and any TSM link changes are listed with their reasons.

## Not in scope

- Uploading or entering a landlord's own data. That's what "Ask your AI" and the questions are for.
- Any AI-generated text on the page.
- Benchmarking beyond what the atlas's landlord results already do. Keep this page about *where to look in your organisation*.
- Links to other organisations' benchmarking tools, including HAILIE's. Richard will decide on these after talking to them.

## Decisions already made

1. **What counts as a fall:** as set out in section 1.
2. **Questions:** published as a draft, marked "not yet reviewed", until a performance or insight specialist has reviewed them.
3. **HAILIE:** no link for now.

## After this

Once it's merged and released, the Open Housing connector should get a `where_to_look` tool that returns the same view as data. That's a separate pull request in the connector repository, not part of this work.
