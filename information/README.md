# Information model

The main things a housing association keeps records about, which parts of the operating model create, read and update them, and where those records pass from one team to another. [See it in the atlas](https://operating-model.openhousing.org.uk/information.html).

It's deliberately high level: 29 records in seven groups (people, places, agreements, money, work, feedback and evidence), not a database design. For the full detail of each record, it points to the **HACT UK Housing Data Standard**.

## Files

| File | What it holds |
|---|---|
| `entities.yaml` | The 29 records, their groups, and how HACT covers each one: in detail, in part, or not at all |
| `matrix.csv` | Which functions create (C), read (R) and update (U) each record. One row per function and record |
| `flows.yaml` | End-to-end flows of work, in order, with the functions that support the whole flow. The build uses them to find handoffs: where a function reads or updates a record that another function area last wrote. A supporting function only counts for the records the flow's own stages use, so a supporting team's other records stay out |
| `hact-exchanges.csv` | HACT's 64 data exchanges, each matched to the functions it serves. The [data standards layer](../layers/data-standards/) is built from it |

The build checks every code and writes `dist/information/` (entities and matrix as CSV, everything as JSON).

## What's mapped so far

The matrix covers 106 functions in 18 flows, each from start to finish:

- **Void to re-let:** from a tenant giving notice to a new tenant settled in.
- **Repairs:** from a report to the repair checked and closed, including homes still in a builder's defects period, which are spotted at triage and passed to the developer.
- **Damp and mould:** from a report to the home made safe, the cause fixed and checked, within Awaab's Law timescales.
- **Complaints:** from a complaint being made to putting things right and learning from it.
- **Information requests (STAIRs):** from a tenant asking for information to a response within 30 calendar days, with personal data about other people removed, and a review or complaint if they challenge it. The information asked for is often held by other teams, such as repairs, building safety and rent, so most of the handoffs are into the information request.
- **Anti-social behaviour:** from a report to the case closed, with the victim supported and risk assessed throughout, the police, council and other agencies involved where needed, legal action if it comes to that, and the victim asked how it was handled (TP12). HACT's standard has no anti-social behaviour case, so most of this flow is outside it.
- **Rent, from setting to collection:** from rents and service charges being set each year to rent collected, with early help for tenants who fall behind, Universal Credit and money advice, recovery, and legal action only as a last resort, then former tenant arrears. HACT covers rent accounts and transactions in detail, but has no payment arrangement, Universal Credit or legal action record.
- **Tenancy changes:** from a tenant asking to change their tenancy, through a succession, an assignment, a change from joint to sole, or a mutual exchange, to the new arrangement in place. It includes fraud checks and the gas and electrical safety checks before a mutual exchange. HACT models leases, but not social tenancy changes, succession or mutual exchange.
- **Building safety checks:** from knowing which homes and buildings need which checks, through booking access, carrying out the checks for gas, electricity, fire, asbestos, water, lifts, and smoke and carbon monoxide alarms, to remedial work done, certificates on file, and results reported to the board and in the building safety measures (BS01 to BS05). It includes what happens when a tenant doesn't let the landlord in. HACT covers certificates and asset components in detail.
- **Service charges for leaseholders:** from planning works and setting the budget to the year-end accounts, for leaseholders and shared owners, with Section 20 consultation for major works, demands and payments, and any challenge through a complaint or tribunal. New service charge duties for social landlords begin in 2027 and 2028, under the Leasehold and Freehold Reform Act 2024. HACT covers income and service charges in part.
- **Aids and adaptations:** from a tenant or occupational therapist asking for an adaptation, through the work and a check that it's right, to the adaptation recorded against the home, so it's matched to someone who needs it when the home is next let. The council's occupational therapists and Disabled Facilities Grant teams are outside the landlord, so some of the most important handoffs are with another organisation. HACT has no adaptation case.
- **Stock condition to planned works:** from surveying the condition and energy performance of homes, through the asset data and the 30-year investment plan, to planned, cyclical and retrofit works done and the results reported, including for the Decent Homes Standard. It's the information that the reformed Decent Homes Standard (2035) and the energy efficiency standard (EPC C from 2030) depend on. HACT covers inspections and components in detail.
- **Estate and communal services:** from inspecting estates and communal areas, through cleaning, grounds, waste, pest control and communal facilities, to repairs passed on, costs charged through service charges, and residents asked what they think. It's the work behind TP10, satisfaction that communal areas are kept clean and well maintained. HACT covers sites and components, but not estate services.
- **Disrepair claims:** from a tenant's solicitor sending a pre-action protocol letter, through inspection, disclosure of repair records and legal advice, to the repairs done, the claim settled and paid, and the causes learned from. It shows how much a claim depends on the repairs and complaints records kept before it. HACT covers work orders, but has no disrepair claim.
- **The end of a tenancy for other reasons:** when a tenancy ends because the tenant has died, has abandoned the home or is evicted, from the landlord finding out, through ending the tenancy and any legal steps, to the home handed to the empty homes team and the former tenant's account closed. Where a family member succeeds to the tenancy, see Tenancy changes. HACT models leases, but not how a social tenancy ends.
- **Reporting Tenant Satisfaction Measures:** from the perception survey and the management data held across the landlord, through calculating, checking and board approval, to the results submitted to the Regulator and published to tenants. Complaint, anti-social behaviour, repairs and building safety records all feed it, so most of its handoffs are into the data team. It's the information behind the published results that Where to look uses.
- **Supported and exempt housing:** from a referral to a supported home, through assessing needs and risk with other agencies, moving in and support, to the funding and reports that depend on evidence of that support, and moving on. The licensing scheme and National Supported Housing Standards under the Supported Housing (Regulatory Oversight) Act 2023 are expected to begin in 2027. HACT's care and support module covers some of this.
- **Shared ownership, from sale to resale:** from selling a shared ownership home, through rent and service charges on the share the landlord keeps, to staircasing, resales and lease extensions. It joins up with Rent and with Service charges for leaseholders. HACT covers income and leases in part.

A function used in more than one flow, such as the contact centre, has one set of rows that applies wherever it appears. Next to map: development from land to handover, and the corporate areas, if a steward wants them.

## Relationship to the HACT standard

HACT's UK Housing Data Standard (v3.5, 2022) has 297 entities, 1,835 attributes and 64 data exchanges across ten modules. It's the sector's standard for exchanging data between systems, and it's detailed where it exists.

This information model doesn't replace or adapt it. It works at the level of the operating model and points to HACT for detail. `entities.yaml` names the HACT entities and modules for each record, so you can find them in HACT's standard, and records where HACT doesn't reach. The biggest gaps are anti-social behaviour, lettings after the first application (offers, viewings, transfers), social tenancy management, hazards such as damp and mould, and the corporate functions.

HACT's standards are free to use under the [Creative Commons Attribution-NoDerivatives 4.0](https://creativecommons.org/licenses/by-nd/4.0/) licence and built on the OSCRE Industry Data Model. This folder names HACT's entities, modules and exchanges in order to refer to them; it doesn't reproduce their definitions, attributes or structure. The mapping is this project's judgement, and HACT isn't responsible for it. Get the standard itself from [HACT](https://hact.org.uk/tools-and-services/uk-housing-data-standards).

## Suggesting changes

The same review times apply as for activities in the model ([GOVERNANCE.md](../GOVERNANCE.md)). Good changes to suggest:
- a function that creates, reads or updates a record and isn't shown, or one that's wrong
- a new flow, with its functions in order
- a record that's missing, or a better match to HACT
