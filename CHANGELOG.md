# Changelog

All notable changes to the model are recorded here. Versions follow the rules in [GOVERNANCE.md](GOVERNANCE.md).

## Unreleased

**Fixed**
- Supporting functions in an information flow now only count for the records the flow itself uses. Before, they brought all their records with them, so an information request showed repair appointments and offers. Flows now show fewer, more accurate records (an information request uses 10, not 20), supporting functions with nothing to add to a flow are left out of its matrix, and `flows` in `information-model.json` now lists each flow's `records`. The handoffs don't change.
- Figure I1 on the information model page said "29 records in 7 groups" whichever flow was chosen. It now says how many of the 29 records the chosen flow uses, and by how many functions.

**Information model: shared ownership**
- A new information flow, **Shared ownership, from sale to resale**: the sale (10.1), completion (legal 22.1), rent and service charges on the share the landlord keeps (07.1, 10.6), staircasing (10.2), and resales and lease extensions (10.3).
- It shows how the lease, rent account and valuations pass between sales, legal, income and leasehold teams over the life of a shared ownership home.
- The matrix now covers 106 functions.

**Information model: supported and exempt housing**
- A new information flow, **Supported and exempt housing**: referral and risk (09.2), complex needs and safeguarding (08.5, 08.2), moving in (02.5), telecare and commissioned support (09.4, 09.3), evidence for enhanced Housing Benefit and reports to the council (09.7, 07.5), and moving on (03.1).
- It shows that funding and reporting depend on records of the support actually given, kept by support teams.
- The matrix now covers 103 functions.

**Information model: reporting Tenant Satisfaction Measures**
- A new information flow, **Reporting Tenant Satisfaction Measures**: the perception survey (14.7), management data gathered from complaints, anti-social behaviour, repairs and building safety records (17.3), internal audit (16.4), board approval (16.1), submission to the Regulator (16.2) and publication to tenants (17.6).
- It shows where TSM figures depend on records kept by other teams, and where they're checked before they're published.
- The matrix now covers 98 functions.

**Information model: the end of a tenancy for other reasons**
- A new information flow, **The end of a tenancy for other reasons**: finding out (01.1, patch management 04.7), ending the tenancy after a death or abandonment (04.6) or by eviction (04.8, legal 22.1), handing over the home (03.1) and closing the account (07.7).
- It shows how a tenant's death or an abandoned home passes between housing, legal, empty homes and income teams.
- The matrix now covers 93 functions.

**Information model: disrepair claims**
- A new information flow, **Disrepair claims**: the claim from the pre-action protocol letter (11.6), legal advice (22.1), the repairs (11.2, 11.3), settlement paid (18.4), and learning from the causes (14.5). The repair history (11.1) and any earlier complaint (14.1) support it throughout.
- It shows that a claim depends on repair and complaint records kept long before it arrives.
- The matrix now covers 90 functions.

**Information model: estate and communal services**
- A new information flow, **Estate and communal services**: estate inspections (05.1), cleaning, grounds, waste, communal facilities and pest control (05.2 to 05.5, 05.7), repairs passed on (11.3), service charges (07.9) and residents' views (01.8).
- It shows the handoffs behind TP10, satisfaction with communal areas: from estate teams to repairs, and from both to service charges.
- The matrix now covers 88 functions.

**Information model: stock condition to planned works**
- A new information flow, **Stock condition to planned works**: stock condition surveys (13.1), asset data (13.2), the investment plan, asset strategy and financial plan (13.3, 13.7, 18.1), retrofit planning (13.6), planned and cyclical works (13.4, 13.5), and regulatory returns (16.2).
- It shows how survey data has to reach investment, finance and regulatory reporting, which the reformed Decent Homes Standard and the energy efficiency standard depend on.
- The matrix now covers 82 functions.

**Information model: aids and adaptations**
- A new information flow, **Aids and adaptations**: a request and occupational therapy assessment (08.7), support needs (08.3), the work (11.2, 11.3), a check (11.8), the adaptation recorded against the home (13.2), and adapted homes matched to people who need them when they're next let (02.2).
- It shows where a tenant's needs pass between support, repairs and asset teams, and why recording adaptations in asset data matters for lettings.
- The matrix now covers 75 functions.

**Information model: service charges for leaseholders**
- A new information flow, **Service charges for leaseholders**: from planned and major works (13.4) and Section 20 consultation (10.5) to the budget and demands (10.6, 18.5), actual costs (18.2), certified year-end accounts (18.3), and any challenge through a complaint (14.1) or tribunal (legal 22.1). Leases and leaseholder records come from leaseholder services (10.4).
- It shows the handoffs between asset, leasehold and finance teams that the new service charge duties under the Leasehold and Freehold Reform Act 2024 will rely on.
- The matrix now covers 74 functions.

**Information model: building safety checks**
- A new information flow, **Building safety checks**: from asset data showing what needs checking (13.2), booking access (11.2), what happens when a tenant doesn't allow access (04.3, legal 22.1), the checks themselves (12.1 to 12.6, 12.8), remedial work (11.3), and assurance to the board and the building safety measures (12.10, 16.5).
- It shows that the certificates, remedial work and board reports depend on asset, appointment and repairs records kept by other teams.
- The matrix now covers 67 functions.

**Information model: tenancy changes**
- A new information flow, **Tenancy changes**: succession, assignment, joint to sole and mutual exchange (04.2, 02.7), with fraud checks (04.4), gas and electrical safety checks before an exchange (12.1, 12.2), the new or changed tenancy signed (02.5) and settled (02.6).
- It shows that tenancy changes depend on rent, customer and safety records kept by other teams, and that HACT's standard has no record of a social tenancy change.
- The matrix now covers 61 functions.

**Information model: rent**
- A new information flow, **Rent, from setting to collection**: setting rents and service charges (07.8, 07.9), charging and collecting (07.1, 07.2), early help before arrears build up (07.3, Universal Credit and Housing Benefit 07.5, money advice 08.1), recovery and legal action (07.4, 07.6, legal 22.1), and former tenant arrears (07.7).
- It shows that support teams need the rent account and the tenant's support needs before income teams act, and where HACT's standard stops: no payment arrangement, Universal Credit or legal action record.
- The matrix now covers 56 functions.

**Information model: anti-social behaviour**
- A new information flow, **Anti-social behaviour**: from a report to the case closed, with the victim's risk and support needs assessed throughout (06.3, 06.7, safeguarding 08.2), information shared with the police and other agencies (06.6), warnings, injunctions or possession (06.4, 06.5, legal 22.1), and the victim asked how it was handled (01.8, for TP12).
- It shows where records change hands between housing, safeguarding, legal and customer teams, and that HACT's standard has no anti-social behaviour case or risk assessment of a person.
- The matrix now covers 50 functions.

**Information model: information requests (STAIRs)**
- A fifth information flow, **Information requests (STAIRs)**: from a tenant asking for information to a response within 30 calendar days, with personal data about other people removed by information governance (22.3), and a review or complaint if the tenant challenges it. The 30-day duty starts on 1 April 2027.
- The flow shows that most of the information asked for is held by other teams, such as repair records (11.3), building safety certificates (12.10), rent accounts (07.1) and tenancies (02.5), so those are the handoffs to get right.
- The matrix now covers 41 functions, adding Tenant access to information (14.9), Information governance (22.3) and Compliance assurance (12.10). A case can now be an information request.

**Regulation: changes from December 2026**
- Changes that have now happened are recorded as in force, rather than still to come: phase 2 of Awaab's Law (30 November 2026), the 2026 electrical safety amendments (30 November 2026), respect orders and the other anti-social behaviour changes in the Crime and Policing Act 2026 (26 October 2026), including respect order breaches under Ground 7A of the Housing Act 1988, and domestic abuse protection notices and orders across England and Wales (25 November 2026).
- New changes still to come: independent appointment of asbestos clearance assessors (25 November 2027), and the Employment Rights Act 2025 unfair dismissal changes (1 January 2027).
- Notes added on the supported housing licensing consultation and the independent review of the building safety regulatory regime.
- Entries checked against the regulation watcher's December reports, with `last_checked` updated where nothing needed to change.

## 0.5.1 - 2026-12-17

**The TSM questions and links are published**
- `layers/tsm.json` now includes the questions to ask your own data for each measure, with what data each needs and their review status (a draft, not yet reviewed), and the links from functions and activities to each measure. In 0.5.0 it gave only the names of the files they come from, so tools such as the Open Housing connector couldn't show the same questions as the [Where to look](https://operating-model.openhousing.org.uk/where-to-look.html) page.

**Fixed**
- Councils were described as housing associations on the Where to look page and in the atlas's landlord results, and "Same type of landlord" was called "other housing associations" for them. The Regulator's data marks a council `LA`, and the pages looked for `LARP`. The comparisons themselves were right.

## 0.5.0 - 2026-12-17

**Ask your AI: the Open Housing connector**
- The [Ask your AI](https://operating-model.openhousing.org.uk/ask-ai.html) page now offers two ways to give an assistant the model: the **[Open Housing connector](https://mcp.openhousing.org.uk/)**, which lets it look things up as it answers, including legal deadlines from Housing clocks and what to tell residents from Housing updates; or the `model-for-ai.md` file, which works with any assistant. It says plainly that the file doesn't cover deadlines.
- The prompts now work with either. A seventh prompt, "Work out a deadline, and what to tell the resident", uses the connector, and the "change in the law" prompt asks the assistant to use it for any dates.
- The Data and Tools pages and `llms.txt` mention the connector.

**Atlas: the layer key explained**
- The cards under an optional layer now have a heading and a sentence saying what they are: each activity takes one of these values, shown by its colour (and shape, with symbols on), and **the number on each card is how many of the 678 activities have that value**. For landlord results the heading is "How each activity is coloured", and it explains that each activity takes the colour of the landlord's weakest result among the measures it drives, and that the numbers count activities, not measures.

**Where to look: a new tool**
- **[Where to look](https://operating-model.openhousing.org.uk/where-to-look.html)** answers one question: "This TSM result isn't where we want it. Where in our organisation should we look?" Pick one of the 22 Tenant Satisfaction Measures, or pick a landlord and see which of its published results are in the bottom quarter of comparable landlords or fell since the year before, with the numbers.
- For each measure it shows the work that drives it, then the work that influences it. Each function comes with the services and requests residents use that rely on it, the laws, standards and codes behind it (with changes due in the next 12 months), where records change hands in the information model, and a one-line summary from the AI and communications layers. Then come 4 to 6 questions to ask your own data, the measures that share functions with it, and the five measures whose results move most closely with it across landlords.
- With a landlord picked, it shows their result for each year, the change, their quarter among comparable landlords, the middle of that group and the sector median, and a dot chart of every landlord with theirs highlighted.
- It doesn't use AI. "Ask your AI about this" gives a prompt with the measure, the results and the functions, to use with `model-for-ai.md`. "Copy as text" gives the whole view for a board paper or email, with a link that recreates it: `where-to-look.html?measure=TP09&landlord=L4240`. It prints one measure at a time.
- TP01 overall satisfaction isn't linked to particular work, because it reflects everything, so for TP01 the page starts with the measures that move with it.
- Open it from the Tools page, from "Where to look" next to each measure in the atlas's TSM panel, and from "Where should we look?" next to any landlord result in the bottom quarter or that fell. A link to `index.html#14.1` now opens that function in the atlas.

**What counts as a fall**
- A fall is a change in the worse direction of **3 percentage points or more** for a percentage, or **10% or more** for a rate such as cases per 1,000 homes. Complaints (CH01) and anti-social behaviour cases (NM01) per 1,000 homes are never called a fall: more can mean residents find it easier to report. The page shows their change and says why.
- Which direction is worse for each measure is now recorded in `layers/tsm/measures.yaml` (`worse`), and the thresholds in `layers/tsm/layer.yaml` (`falls`), so the rule is data, and the atlas and the new page use the same thing. The atlas worked these out in code before; its quartiles don't change.

**Questions to ask your own data (draft)**
- `layers/tsm/questions.yaml` has 4 to 6 questions for each of the 22 measures, each with the data you'd need to answer it. They're published as a draft, labelled "Draft questions, not yet reviewed by a performance specialist", until a performance or insight specialist has reviewed them. The build checks every measure has questions and every question says what data it needs.

**How the measures move together**
- `layers/tsm-correlations.json` gives the rank correlation between every pair of measures across all landlords that published both, for the latest year, worked out by the build. It's shown with the caveat that it shows which results tend to be high or low together, not that one causes the other. Measures reported in parts use their first part (stage one complaints, non-emergency repairs, all ASB cases). Download it from the Data page.

**TSM layer links**
- Five new `influences` links, where the sector broadly accepts that work in one area affects a measure in another. No `drives` link changed.
  - 11.1 Repairs reporting & diagnosis and 11.3 Repair delivery influence TP09 satisfaction with complaint handling: many complaints are about repairs.
  - 11.3 Repair delivery influences CH01 complaints per 1,000 homes: repairs are the most common subject of complaints.
  - 11.7 Repairs contractor management influences CH02 complaints answered on time: a response often waits on information from a repairs contractor.
  - 01.1 Contact centre influences NM01 ASB cases per 1,000 homes: how reports of ASB are taken and logged decides whether they're counted as a case.
- The build now fails if a measure other than TP01 has no links, or if a function or activity is linked to the same measure twice.

**Shared code**
- The landlord picker, comparison groups, quartiles and falls moved out of the atlas into `site/partials/tsm-results.js`, which the atlas and Where to look share, so they always agree on a landlord's quarter. The quartile labels now carry a shape as well as a colour when "Show symbols" is on.

**Checks**
- **The WebKit (Safari engine) check now skips the automated accessibility check (axe), and checks only that every page fits a phone screen and has no script errors.** Axe made the WebKit check take 8 to 13 minutes, and sometimes run out of time, so every pull request waited for it. Chromium still runs axe on every page and view, and Firefox once per page. Every browser on an iPhone uses WebKit, so the phone-width check stays.
- **The phone-width check is faster in every browser.** It used to scroll down each page a screen at a time, which WebKit on GitHub's machines redrew at every step. It now measures each page at the top, with every section drawn at once, and scrolled to the bottom.
- **The `validate` check the main branch requires is reported again,** by a final job that passes when the browser checks have. It hadn't been since the checks were split by browser.

## 0.4.0 - 2026-12-15

**A new home**
- The project has moved to the [Open Housing](https://github.com/openhousing-uk) organisation on GitHub, so it can be looked after by stewards from across the sector rather than one person. The atlas is now at [operating-model.openhousing.org.uk](https://operating-model.openhousing.org.uk/). Old links to the repository and the atlas redirect to the new addresses.
- [GOVERNANCE.md](GOVERNANCE.md) now explains the stewards, how to become one, who owns what, and the rules that protect the main branch. A `CODEOWNERS` file asks the stewards to review every change.

**Accessibility: shapes as well as colours**
- **"Show symbols and larger squares"**, a new switch next to "Colour the model by". It gives every layer value its own shape (dot, bar, triangle, cross, ring, slash or diamond) as well as its colour, in the squares, the key, the layer panel and the activity lists, so the layers no longer rely on colour alone. It also makes the whole-model squares 18 pixels across and 24 pixels apart, so they're easier to point at. It's on automatically if your device asks for more contrast or uses forced colours, it remembers your choice, and `?symbols=1` in a link turns it on.
- **Every square has a visible edge,** in a darker shade of its own colour (lighter in dark mode), with at least 4:1 contrast against the page. Pale colours such as the TSM "upper middle" blue and the "no value" grey were below 3:1 before.
- **No text smaller than 12px:** the specialist "S" badges and request tags were 10.5px and 11.5px.
- **The automatic checks now run in Firefox and WebKit (Safari's engine)** as well as Chromium. They report problems without blocking a pull request until they've run cleanly for a while.
- **The accessibility statement** now says the site is fully compliant with WCAG 2.2 AA as far as we know, explains how the figures meet the colour, contrast and target size criteria, and is still clear that it hasn't been tested by disabled people yet.

**Accessibility**
- **Accessibility statement:** a new page saying how accessible the site is, what doesn't work well yet, how it was tested, and how to report a problem. Linked from a new footer on every page.
- **Tooltips work without a mouse.** Tap something on a touchscreen, or move to it with the keyboard, to see its tooltip; Escape or tapping elsewhere closes it. Screen readers hear the same text in place.
- **The whole-model view works with a keyboard:** it's one tab stop, then the arrow keys, Home and End move between the 673 squares. Each square is named for screen readers, including its value in the layer that's on.
- **Changes are announced:** switching a layer or choosing a service tells screen reader users what changed, and choosing a service moves focus to its detail.
- **Colours that work with colour-blindness:** new colours for the six-colour layers and the governance tiers, and an orange-to-blue scale for TSM quartiles, tested for deuteranopia, protanopia and tritanopia in light and dark mode. Squares have a faint edge so light colours stand out.
- Fixes from an automated WCAG 2.2 AA check, which now passes on every page in light and dark mode: page header and main landmarks, valid states on the layer buttons, a unique name for every "See what's behind it" button, contrast on the "Pay" labels and high-pressure tags, the pressure map's chart and table semantics, and a labelled table header on the patterns page. Function area headings read "01 Customer Contact & Access" rather than "01Customer".
- **Easier to read and use on a phone:** no text smaller than 12px apart from three tiny badges, larger tap targets for "See what's behind it" and "Suggest a change", and grids that shrink to fit a 320px screen.
- **Easier to find your way:** a "New here? How to read the atlas" guide explains services, requests, function areas, functions, activities, layers and specialist provision. "Layer" is now "Colour the model by", and "Model only" is "No layer". A "Sections" button appears once you've scrolled past the contents, and the function index starts closed on phones.
- **Checked on every pull request:** `scripts/check_site.py` runs in the validate workflow. It fails on serious accessibility problems in light or dark mode, or if any page is wider than a phone screen.

**Faster pages**
- **Fonts are hosted with the site** instead of loaded from Google Fonts. Pages no longer wait on two other servers before showing anything, visitors' details aren't sent to Google, and the font download is about 70 KB smaller: Latin characters only, and Literata without its optical-size axis. See `site/fonts/README.md`.
- **The TSM results load only when the TSM view is on.** Before, anyone who had picked a landlord downloaded the 200 KB results file on every visit to the atlas.
- **Figures further down the atlas are laid out only when they're scrolled near.** (Fixed straight after: the first version made the atlas wider than a phone screen.)
- **Tooltips on the whole-model view are built when you hover**, rather than written into all 667 squares every time the view changes.
- **The services × functions matrix is built when "Compare all services" is opened.**
- On a simulated mid-range phone, the atlas first shows content in about 0.5 seconds, against about 1.4 seconds before (allowing 0.6 seconds for Google Fonts), and switching views is about a third faster. On a desktop, switching views is more than twice as fast.

**Regulation register reviewed, 7 December 2026**
- **Awaab's Law:** phase 2 is now in force, covering seven more hazard categories since 30 November 2026.
- **Anti-social Behaviour, Crime and Policing Act 2014:** respect orders, youth injunctions and housing injunctions replaced civil injunctions on 26 October 2026, under the Crime and Policing Act 2026. Closure notices last longer.
- **Domestic abuse and safeguarding:** domestic abuse protection notices and orders have been available across England and Wales since 25 November 2026.
- **Checked with no change to the register:** the Landlord and Tenant Act 1985, the Health and Safety at Work Act 1974, the Housing Act 1988, the Equality Act 2010 and the Town and Country Planning Act 1990 (changes recorded by legislation.gov.uk don't affect landlords' duties described here), the Renters' Rights Act 2025 (Commencement No. 4 brings in the private rented sector database, not the social housing changes), electrical safety and the housing conditions pre-action protocol.

**Layers**
- New layer `tsm` v2026.11: the 22 Tenant Satisfaction Measures, linked to the work that drives or influences each one. Three lenses (TSM theme, link strength and how it's measured), and a list of the measures in the atlas's layer panel. Adds a third layer kind, `measures`.
- **Landlord results in the atlas:** with the TSM layer on, pick any landlord to see its published results for each measure, the middle result of the landlords it's compared with, its quartile and the change on last year. Compare with all landlords, the same size band or the same type of landlord, for tenants or shared owners, in any published year. A fourth lens, **Landlord results**, colours each activity by the weakest result among the measures it drives. Links can name a landlord (`?layer=tsm:results&landlord=L4240`). The build writes the results to `layers/tsm-results.json`, which the atlas loads only when needed.
- New layer `communications` v2026.11: where communications leads the work, shapes the messages other teams send, or needs to plan how a change is explained, and who the audience is. Two lenses: role of communications and audience. A first draft, suggested in [issue #2](https://github.com/openhousing-uk/open-housing-operating-model/issues/2).
- `regulation`: Awaab's Law phase 2 and the electrical safety amendments are now made and come into force on 30 November 2026. The Leasehold and Freehold Reform Act's service charge dates are confirmed (1 April 2027, 1 November 2027, and 1 November 2028 for social landlords). New entry for the Commonhold and Leasehold Reform Bill, linked to leasehold, sales and development. The watcher now leaves out the Regulator's judgements about individual landlords, and local orders that only apply the Planning Act to a single scheme.

**TSM data**
- A new **TSM data** GitHub Action finds every edition of the Regulator of Social Housing's Tenant Satisfaction Measures on GOV.UK, converts each year's full dataset to CSV in `data/tsm/` (results by landlord, tenure and measure, plus landlord details and how each survey was run), and opens a pull request when the data change. Tested against the 2025/26 full dataset: 9,918 results for 356 landlords, all 22 measures. `scripts/fetch_tsm.py --file` converts a dataset you've downloaded yourself. The landlords file no longer lists a landlord twice when a sheet names it without its code, and the CSVs use plain line endings. The Action now opens a new pull request even when one from earlier the same day has already been merged. It runs on Mondays in November and December, and monthly to catch revisions. See `data/tsm/README.md`.

**Navigation**
- The main navigation is now Atlas, Tools, Data and Contribute. A new Tools page lists every tool and overlay with who it's for, and the tool pages share a second row of tabs. A new Data page brings together every download, the layers, versions and how to cite the model.

**Branding**
- A logo: an open outline of a house with tiles inside. The gap is the open part. It's in the navigation bar on every page and at the top of the README, with files and usage rules in `site/brand/`.
- Browser tab and home screen icons, and a preview image with title and description tags, so links to any page show a proper card when shared.

**Ask your AI**
- **New tool, "Ask your AI"**: how to use the model with the AI assistant people already have, such as Copilot, ChatGPT or Claude, with six tested prompts: a falling TSM result, getting ready for a change in the law, choosing a system, explaining how the organisation works, finding where AI could help safely, and finding where information gets lost.
- **`model-for-ai.md`**: the whole model, its layers and the information model in one plain-text file for AI assistants, rebuilt every time the model changes. Linked from the Data page.
- **`llms.txt`** at the root of the atlas, pointing AI tools to that file.

**Tools**
- **Assess:** product coverage now handles several products. Add, rename and remove products, and rate one at a time. The results combine them (the best support any product gives), with a new Figure A3 comparing every product function by function and filters for gaps and overlaps. You can also view the results for one product. Downloads gain a `product` column, and older single-product saves and CSVs still load.
- **Assess:** add a product by typing its name and selecting Add product, rather than getting a numbered placeholder. Each product has its own colour. While you rate, a bar stays at the top of the screen showing which product you're rating, with a quick way to switch, and the function list is edged in that product's colour.

**Information model**
- New `information/` folder: the 29 main records a housing association keeps, in seven groups, each mapped to the HACT UK Housing Data Standard (v3.5) as covered in detail (19), in part (8) or not at all (2). A matrix of which functions create, read and update each record, mapped so far for one flow, void to re-let (19 functions). The build works out the handoffs: in void to re-let, records change hands 16 times between 6 function areas.
- New tool page, **Information model**: the records and their HACT coverage, the void to re-let matrix, the handoffs, and how far the HACT standard reaches. Downloads on the Data page.
- `.github/CODEOWNERS` has entries for the information model and the data standards layer, ready for a data steward.
- **Three more flows** in the information model: **repairs** (including homes in a defects period, spotted at triage), **damp and mould** (Awaab's Law) and **complaints**. The matrix now covers 38 functions, up from 19. A new **Hazard** record holds what was found, how serious it is and when the landlord became aware of it; HACT doesn't cover it. The Information model page has a switch to choose which flow to show, and `?flow=repairs` in a link opens it at that flow.
- New layer `data-standards` v2026.11: where HACT has a data exchange for the work, where it covers neighbouring work, and where there's no sector standard, built from a crosswalk of HACT's 64 exchanges to the model's functions.

**Retrofit and healthy homes** (suggested by AmbueRRM, issue #23)
- **Four new activities in 13.6 Decarbonisation & energy:**
  - 13.6.6 *Commission retrofit assessment, coordination and design (PAS 2035)*
  - 13.6.7 *Manage retrofit installers and their compliance evidence (PAS 2030)*
  - 13.6.8 *Deliver and report on grant-funded retrofit*, alongside the existing *Bid for decarbonisation funding*
  - 13.6.9 *Monitor homes with sensors for temperature, humidity and air quality*
- **One new activity in 11.5 Damp & mould:** 11.5.6 *Refer homes for a retrofit assessment when damp has a fabric, heating or ventilation cause*. A damp and mould report can lead to a healthy homes upgrade, so the model now shows that route.
- **S10.2 "Make my home warmer and cheaper to heat"** now relies on the assessment, installation and sensor activities. **S08.4 "Repair damp and mould"** also relies on sensor monitoring.
- The model now has 678 activities.

**Model**
- Function 17.6 Communications has six new activities (17.6.5 to 17.6.10): planning communications for service changes and rent increases, writing and reviewing resident letters and templates, awareness campaigns, communicating during major incidents, measuring whether communications worked, and brand. Seven requests now link to them, including S14.3 Understand my rent increase and S20.3 Respond to a major works consultation. 673 activities.

**Every file in each release**
- Each GitHub release now also has `open-housing-operating-model-dist.zip`: everything the build publishes, including the layers, the information model, the TSM results and `model-for-ai.md`. Until now a release had only the four core CSV and JSON files. The [Open Housing connector](https://github.com/openhousing-uk/connector), which lets AI assistants look things up in the model, reads its data from this zip.
- `layers/tsm-results.json` now says where its figures come from (the Regulator of Social Housing's page for each year, when it was updated, and the licence, the Open Government Licence v3.0), and what its packed fields mean: each result's measure, part and unit, each tenure, and each landlord field.

**Checks**
- The browser checks run faster: Chrome, Firefox and Safari's engine now run side by side instead of one after another, each pull request is checked once rather than twice, and a newer push cancels the check still running for the older one. Firefox and Safari's engine run axe once per page rather than once per view, and every check waits for the page to finish drawing rather than pausing for a fixed time. A pull request that took about 24 minutes to check should now take a few.

## 0.3.0 - 2026-11-21

**Tools (new)**
- The atlas is now one of four pages, with shared navigation and a "Use the model" section. Each tool page says who it's for and how to use it.
- **Patterns & components:** the six interaction patterns, 15 shared components ranked by how many requests use them, and a grid of which services use which components.
- **Pressure map:** function areas plotted by regulatory change against AI opportunity, with the detail for any area or function, and a sortable table.
- **Assess:** rate your organisation's capability, or a product's coverage, by function or activity. See a heat map and how well the work behind each service is supported. Saved in the browser only, with CSV download and upload and a printable view.
- New `model/components.yaml` and `open-housing-components.csv`.

**Services**
- 16 new requests and one new service, following a review of Anchor Housing's customer journey catalogue, with thanks:
  - S01 Rent a home: check my housing application, update my housing application, ask for a review of a housing decision
  - S08 Repair my home: check or change my repair appointment, check if a repair is my responsibility
  - S09 Keep my home safe: move out while my home is made safe, get help when an emergency affects my building
  - S15 Get help with my finances: get help if I'm facing eviction
  - S18 Keep my details up to date: let someone act on my behalf, get help if I can't go online
  - S20 Manage my lease: challenge my service charge, take over management of my building
  - S25 Get support to live independently: book a guest room, arrange meals or housekeeping
  - S30 Get information from my landlord: get a landlord reference or proof of rent, correct or delete my personal data
  - New service S42 Report tenancy fraud

**Specialist provision (new)**
- New `model/specialist.yaml` lists kinds of provision that only some providers offer: retirement and extra care, supported housing, shared ownership and sales, and commercial property
- Services, requests and functions can be tagged with `specialist`. The CSVs gain a `specialist` column.
- Atlas: a new **Specialist provision** bar. Untick a kind of provision and it drops out of every figure. Links can open with provision switched off (for example `?without=older-people`).

**Layers**

- New optional layers: a point of view on top of the model, kept in `layers/` with its own version, sources and caveats. Layers are validated against the model and published separately (`layers/<id>.csv` and `.json`).
- Layer `regulation` v2026.11: a register of 48 laws, regulatory standards and codes for registered providers in England, with 267 links to functions and activities. Two lenses (legal basis, and what's changing) plus a "Coming up" timeline of dated changes. Not legal advice.
- Regulation watcher: a weekly GitHub Action checks the register against GOV.UK and legislation.gov.uk and opens `regulation-watch` issues for review. It never edits the register. See `layers/regulation/WATCH.md`.
- Layer `ai-impact` v2026.11. AI impact, a governance tier and a suggested route for all 667 activities, drawing on the NHF AI code of practice and the Regulator's statements.
- Atlas: a new **Layer** bar, off by default. Choosing a layer colours activities in every figure, and links can open with a layer applied (for example `?layer=ai-impact:route`).

## 0.2.0 - 2026-10-30

Adds an outside-in view of services, following feedback from a service designer.

**Services (new)**
- New `model/services.yaml`: 41 services and 100 requests, named the way residents and colleagues would say them, in 10 groups
- Every request is tagged with an interaction pattern (Apply, Book, Pay, Request, Tell, Check) and linked to the functions or activities it relies on
- Service names and patterns adapted from the Design Patterns for Social Housing service list (Dave Skinner), with pattern groups from TPXImpact's local government work
- 11 colleague services, alongside 30 for residents, communities and businesses

**Operating model**
- Renamed levels: "service area" is now **function area** and "service" is now **function**. Codes are unchanged.
- Files moved from `model/areas/` to `model/function-areas/`, and the `services:` key is now `functions:`
- Added 10.8 Right to Buy and Right to Acquire, 10.9 Market sales & Rent to Buy, and 13.10 Commercial property
- Added 01.8.4 Record and share compliments and feedback, 08.1.9 Promote home contents insurance, and 22.2.4 Handle residents' claims for damage to their belongings
- Added 14.9 Tenant access to information (STAIRs) (contributed 21 October)
- Renamed 22.3.1 to "Respond to subject access requests"

**Atlas and data**
- New figures: the services people use, and what sits behind each service
- The operating model figure can now show which activities support a service and which are backstage
- New `open-housing-services.csv`; the activities CSV gains a `supports_services` column
- Counts on the atlas and in the README now update automatically
- New "Help improve it" section, with "Suggest a change" links on each service and function area

## 0.1.0 - 2026-10-21

First public draft.

- 2 domains, 22 service areas, 173 services and 643 activities for a generic housing association in England
- Interactive atlas, CSV and JSON outputs
- Contribution guide, suggestion form and automatic validation
