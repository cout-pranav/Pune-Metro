# Project Scope — Sahabhag AI

> **Interactive map-based community discovery for Pune**
> *सहभाग (Sahabhag) — "participation"*

| Item | Detail |
|---|---|
| Project | Sahabhag AI |
| Type | Hackathon / competition project |
| Platform | Responsive web application (desktop and mobile browsers) |
| Geography | Pune city only |
| Launch language | Marathi (English and Hindi in later phases) |
| Status | Scoping |

---

## 1. Project Overview

Sahabhag AI is a civic discovery platform that puts the map first. It helps people in Pune find active local communities, such as book clubs, running and cycling groups, garden collectives and civic volunteer drives, and join them.

Users can explore communities visually on a map of the city. They can also ask in natural language, by typing or speaking in Marathi, for activities that match their interests, area and accessibility needs. An AI matching layer filters local groups, shows the key session details, flies the map to the right spots and links users to the **official registration page** of each community.

Community data is collected automatically by an **AI data agent**. The agent gathers public listings from the web and public APIs, then cleans, categorizes and geolocates them.

### 1.1 Reference & Inspiration — MazePune

The "hyperlocal city map" in the original write-up refers to **[MazePune](https://mazepune.in)** (*"Civic map for Pune & Pimpri-Chinchwad"*). It is a map-first civic platform where citizens view and report civic issues across Pune Municipal Corporation (PMC) and Pimpri-Chinchwad Municipal Corporation (PCMC) areas.

**What MazePune offers** (observed on its public homepage):
| Element | MazePune |
|---|---|
| Purpose | Civic **issue** reporting and tracking map |
| Coverage | PMC + PCMC, with a jurisdiction filter |
| Views | **Map / List** toggle |
| Filters | Severity (Critical, Severe, Medium, Low) and status (Open, Resolved) |
| Location shortcut | **"My Area"** button |
| Contribution | **"Report an Issue"** button (crowd-sourced) |
| Identity | Marathi-English brand ("Mazeपुणे"), language toggle, Instagram and YouTube presence |
| Accessibility | "Skip to the map" link |

**What Sahabhag AI takes from it:**
- Puts the map first, with a **Map / List view toggle** for the same results.
- Covers **PMC and PCMC**, with an optional jurisdiction filter.
- Has a **"My Area"** shortcut to see what's happening nearby.
- Uses **filter chips** that update the map straight away. Sahabhag filters by interest category, day or time, cost and accessibility instead of severity and status.
- Has a **local Marathi identity** and a language toggle.
- Takes accessibility basics seriously, such as skip links and keyboard-friendly controls.
- Offers a **crowd contribution** route in a later phase: **"Suggest a Community"** works like MazePune's "Report an Issue".

**How Sahabhag AI differs:**
| | MazePune | Sahabhag AI |
|---|---|---|
| What's on the map | Civic problems (issues) | Communities and activities (opportunities to take part) |
| Data source | Citizen reports | AI data agent collecting public sources, with user suggestions later |
| Interaction | Browse, filter, report | Browse and filter, plus **AI natural-language and voice search in Marathi** with map fly-to |
| Outcome | Issue raised or tracked | User sent to the community's **official registration page** |

Together the two are complementary: MazePune helps citizens report what is wrong in the city, and Sahabhag helps them join the people working to improve it.

> Note: only MazePune's public homepage was reviewed. Its map and list content load dynamically, so details beyond the visible controls were not examined.

---

## 2. Problem Statement

Pune has many active communities, but they are hard to find:

- **Scattered across closed channels.** Groups are organized in WhatsApp groups, Instagram pages, Telegram channels and Facebook groups. You can only find them if you already know someone inside.
- **Fragmented links.** Registration forms, event pages and announcements are spread over many sites, with no single place to look.
- **Newcomers are left out.** People who have just moved to Pune for work or study have no easy way to find communities near them.
- **Language barrier.** Most discovery platforms are English-only, which excludes many Marathi-speaking citizens, especially seniors and people less comfortable with English or typing.
- **No location context.** Existing lists rarely answer the question "what is happening **near me**?"

---

## 3. Vision & Goals

**Vision:** Every Pune resident can find a community near them in their own language, in seconds.

### Goals
1. Bring Pune's scattered community activities together on one interactive map.
2. Make discovery work in natural language and by voice, starting with Marathi.
3. Match users to communities by **interest, area and accessibility needs**.
4. Send users to **official** registration pages. The platform helps people find communities and does not act as a middleman.
5. Keep listings fresh automatically with an AI data agent.

### Hackathon Success Criteria
- A full demo flow works: pick interests or speak a query in Marathi → the map shows and flies to matching communities → open details → reach the official registration link.
- The map is seeded with real Pune data in at least five interest categories across several neighbourhoods.
- Marathi voice and text queries return relevant results quickly enough to feel live.
- The app works smoothly on a mobile browser during the demo.

---

## 4. Target Users / Personas

| Persona | Description | Key Need |
|---|---|---|
| **Newcomer** | Moved to Pune recently for work or study and knows few people | Find nearby communities quickly to build a social circle |
| **Marathi-speaking citizen** | Long-time resident who is more comfortable in Marathi; may be a senior | Discover activities by speaking in Marathi, without English menus |
| **Student / young professional** | Active, interested in fitness, reading or volunteering, short on time | Filter by interest, area and schedule; register fast |
| **Accessibility-conscious user** | Senior, person with a disability, or parent with young children | Find activities flagged as accessible (wheelchair access, women-only, beginner-friendly, free) |
| **Community organizer** *(indirect stakeholder)* | Runs a club or volunteer drive | Gets more visibility; their official registration page receives the traffic |

---

## 5. Geographic Scope

- **Pune city only.** This covers both Pune Municipal Corporation (PMC) and Pimpri-Chinchwad Municipal Corporation (PCMC) areas, as MazePune does.
- An optional **jurisdiction filter** (PMC / PCMC / both) is available on the map.
- Example neighbourhoods: Kothrud, Baner, Aundh, Hinjewadi, Wakad, Viman Nagar, Kalyani Nagar, Koregaon Park, Shivajinagar, Deccan, Hadapsar, Kharadi, Katraj, Pimple Saudagar.
- **Geofence rule:** any listing or query result whose location is outside the Pune boundary is rejected or ignored.
- The map's default view, bounds and zoom are limited to the Pune region.

---

## 6. Interest Categories

The initial categories are taken from the write-up. The list is configurable, so more can be added without code changes.

| Category | Marathi label (indicative) | Examples |
|---|---|---|
| Reading | वाचन | Book clubs, library meetups, reading circles |
| Running | धावणे | Running groups, marathon training clubs |
| Cycling | सायकलिंग | Weekend rides, cycling clubs |
| Gardens & Nature | बागा व निसर्ग | Garden walks, tree plantation, birdwatching |
| Civic Volunteering | नागरी स्वयंसेवा | Clean-up drives, river restoration, civic campaigns |

Suggested extensions: trekking, arts and crafts, music, heritage walks, tech meetups, yoga and fitness.

---

## 7. Features in Scope

Priority uses MoSCoW: **Must**, **Should** and **Could** have. The exact MVP cut is defined in [`mvp.md`](mvp.md).

### 7.1 Interest Selection
| Feature | Priority |
|---|---|
| Users select one or more interests using chips or checkboxes | Must |
| Selected interests filter the map straight away | Must |
| Interests are remembered in the browser for anonymous users | Should |

### 7.2 Interactive Map
| Feature | Priority |
|---|---|
| Pune map showing community and event pins, with an icon per category | Must |
| Pin clustering when zoomed out, by area | Must |
| Detail card: name, category, description, area or venue, day and time, cost, accessibility tags, **official registration link** | Must |
| Map "fly-to" animation to the AI-matched results | Must |
| Filter panel for area, day or time, free or paid, and accessibility | Should |
| **Map / List view toggle** showing the same filtered results (MazePune pattern) | Should |
| **"My Area"** button that centres the map on the user's location with browser geolocation and their consent (MazePune pattern) | Should |
| PMC / PCMC jurisdiction filter | Could |
| "Skip to the map" and keyboard-accessible controls | Should |

### 7.3 AI Natural-Language Search
| Feature | Priority |
|---|---|
| Free-text query in Marathi (for example: *"कोथरूडमध्ये रविवारी सकाळी धावण्याचा ग्रुप"* — "a running group in Kothrud on Sunday morning") | Must |
| AI pulls out the **interest, area, time and accessibility needs** from the query | Must |
| Matching communities are ranked and shown on the map and in a list | Must |
| A short AI summary highlights the key session details | Should |
| Handles mixed Marathi-English queries | Should |

### 7.4 Voice Input
| Feature | Priority |
|---|---|
| Microphone button → speech-to-text in Marathi | Must |
| The spoken query **selects the user's interests automatically** and runs the search | Must |
| Visual feedback while listening and processing, with a transcript shown | Should |

### 7.5 Multilingual Support
| Feature | Priority |
|---|---|
| Marathi UI and Marathi query handling at launch | Must |
| i18n design ready for English and Hindi (all UI strings stored externally) | Must |
| Language switcher, active once English and Hindi are added | Could (later phase) |

### 7.6 Optional User Accounts
| Feature | Priority |
|---|---|
| Browse, search and use voice with **no login** | Must |
| Optional login to save interests and favourite communities | Should |
| Recent searches saved for logged-in users | Could |

### 7.7 AI Data Agent (Data Collection)
| Feature | Priority |
|---|---|
| Collects public community and event listings from approved web sources and APIs | Must |
| Uses AI to extract structured fields (title, category, schedule, venue, registration link) from unstructured pages | Must |
| Geocodes venues and areas to coordinates, then applies the Pune geofence | Must |
| Removes duplicates of the same community or event found in different sources | Should |
| Refreshes on a schedule and expires stale or past events | Should |
| Gives each listing a confidence score and flags low-confidence ones for review | Should |

Detailed design: [`implementation-plan-agent.md`](implementation-plan-agent.md).

### 7.8 Admin / Moderation
| Feature | Priority |
|---|---|
| Simple admin view to approve, edit or hide flagged or low-confidence listings | Should |
| Manual "add listing" fallback for demo seeding | Could |
| **"Suggest a Community"** button where citizens submit a group for moderation, like MazePune's "Report an Issue" | Could (later phase) |

---

## 8. Out of Scope

- In-app registration, ticketing or payments. The app only links to official pages.
- Chat, messaging, comments or other social-network features.
- Self-service posting by organizers (planned for a future phase).
- Native Android or iOS apps. The product is a responsive web app only.
- Cities other than Pune.
- Scraping private or closed groups, such as private WhatsApp or Facebook groups, or any content behind a login.
- Recommendations based on personal tracking or behavioural profiling.

---

## 9. System Components (High Level)

```mermaid
flowchart LR
    U[User - Browser] -->|text / voice| FE[Web Frontend<br/>Map + UI + i18n]
    FE --> STT[Speech-to-Text<br/>Marathi]
    FE --> API[Backend API]
    API --> AIQ[AI Query Layer<br/>intent + entity extraction, ranking]
    API --> DB[(Database<br/>listings + geo data + users)]
    FE --> MAP[Map Provider<br/>tiles + geocoding]
    AG[AI Data Agent<br/>scrape - extract - geocode - dedupe] --> DB
    SRC[Public Web Sources / APIs] --> AG
    ADM[Admin View] --> API
```

| Component | Responsibility |
|---|---|
| Web frontend | Map, interest selection, search bar, mic button, detail cards, i18n |
| Speech-to-text | Turns spoken Marathi into text |
| Backend API | Serves listings and runs search and filtering; handles auth and favourites |
| AI query layer | Understands natural-language queries and turns them into structured filters and rankings |
| Database | Stores listings with geo coordinates, categories, users and favourites |
| Map provider | Map tiles, markers and geocoding |
| AI data agent | Collects and processes community data from public sources |
| Admin view | Moderation of listings |

Specific technologies are chosen in [`tech-stack.md`](tech-stack.md).

---

## 10. Data Scope

### 10.1 Candidate Sources
Public, accessible sources only, used in line with each source's terms:
- Event and meetup platforms (for example Meetup and public event listing sites)
- Public social media pages of communities (for example public Instagram or Facebook pages), where permitted
- Civic and government portals (for example PMC and Smart City announcements)
- Public websites, blogs and registration forms (such as Google Forms links) of community groups

### 10.2 Listing Data Model (Conceptual)
| Field | Description |
|---|---|
| `id` | Unique identifier |
| `title` | Community or event name |
| `category` | One or more interest categories |
| `description` | Short description, kept in its original language and optionally translated |
| `type` | Recurring community or one-time event |
| `area` | Pune neighbourhood |
| `venue` | Venue name or address |
| `lat`, `lng` | Geocoded coordinates (inside the Pune geofence) |
| `schedule` | Day(s), time, recurrence, start and end date |
| `cost` | Free or paid, with amount if known |
| `language` | Language(s) the activity is run in |
| `accessibility_tags` | For example wheelchair-accessible, beginner-friendly, women-only, senior-friendly, kid-friendly |
| `registration_url` | **Official** registration or join link |
| `source_url` | Where the data was collected |
| `last_verified_at` | When the listing was last confirmed |
| `confidence` | Agent's extraction confidence score |
| `status` | Active, expired, flagged or hidden |

### 10.3 Freshness Rules
- One-time events are hidden automatically once their date has passed.
- Recurring communities are re-checked on a regular refresh cycle.
- Listings not verified within a set time window are flagged or de-ranked.

---

## 11. Non-Functional Requirements

| Area | Requirement |
|---|---|
| Performance | The map loads quickly on a mobile network; search and voice responses feel live (a few seconds at most) |
| Responsiveness | Mobile-first layout that also works on desktop |
| Accessibility | WCAG basics: contrast, large tap targets, screen-reader labels; voice input for users who find typing hard |
| Language rendering | Devanagari (Marathi) fonts display correctly everywhere; Marathi numerals and dates where appropriate |
| Reliability | The demo flow must work dependably, with seeded or cached data as a fallback if live sources fail |
| Scalability | The design allows more categories, languages and sources to be added without rework |
| Security | Secure handling of optional login; API keys never exposed to the client |
| Cost | Stays within free tiers or a small budget for AI, maps and speech APIs during the hackathon |

---

## 12. Legal, Ethical & Privacy Considerations

- **Responsible data collection:** follow `robots.txt`, site terms of service and rate limits; collect only publicly available information; prefer official APIs where they exist.
- **Attribution:** every listing links to its source and to the official registration page; content is not presented as the platform's own.
- **No personal data from sources:** organizers' personal phone numbers or emails are not stored unless they are clearly published as the official contact.
- **User privacy:** minimal data collection, with optional login and no tracking for anonymous users. Voice audio is used only for transcription and is not stored.
- **Compliance awareness:** the design follows India's Digital Personal Data Protection (DPDP) Act, 2023 principles: consent, purpose limitation and data minimisation.
- **Content safety:** low-confidence or inappropriate listings are flagged for moderation before they are shown.

---

## 13. Multilingual Strategy

| Phase | Languages | Notes |
|---|---|---|
| Phase 1 (launch) | **Marathi** | Marathi UI, Marathi text and voice queries |
| Phase 2 | + English | Language switcher enabled; English queries supported |
| Phase 3 | + Hindi | Full trilingual support |

- **UI strings** are stored in locale files from the start, so adding a language does not require code changes.
- **Content** (listing descriptions) is kept in its source language and can be translated on demand by AI.
- **Queries** in mixed Marathi-English (common in everyday Pune speech) should be understood.
- **Category and area names** have curated labels in each language for consistent matching.

---

## 14. Phased Roadmap

| Phase | Focus | Key Deliverables |
|---|---|---|
| **Phase 0 — Hackathon MVP** | Prove the core experience | Marathi UI, interest selection, Pune map with real seeded data, Marathi text and voice search, AI matching with fly-to, official registration links, basic data agent |
| **Phase 1 — Post-hackathon** | Data quality and usability | Scheduled agent refresh, deduplication, admin moderation, optional login and favourites, English language |
| **Phase 2 — Growth** | Reach and engagement | Hindi language, citizen "Suggest a Community" and organizer self-submission with verification, possible tie-up or cross-linking with MazePune (for example, civic volunteering drives linked to reported issues), notifications for new activities near the user, more categories |

Details: [`mvp.md`](mvp.md), [`implementation-plan-application.md`](implementation-plan-application.md), [`implementation-plan-agent.md`](implementation-plan-agent.md).

---

## 15. Assumptions, Constraints & Risks

### Assumptions
- Enough public data about Pune communities exists to fill the map for a demo.
- Users have a modern browser with microphone access for voice input.
- A usable Marathi speech-to-text service is available.

### Constraints
- Hackathon timeline: limited time to build and polish.
- Small or free budget for AI, map and speech APIs.
- Pune-only coverage.

### Risks & Mitigations
| Risk | Impact | Mitigation |
|---|---|---|
| Sources block scraping or forbid it in their terms | Little or no fresh data | Prefer official APIs; use several sources; keep a curated seed dataset as a fallback |
| Marathi speech-to-text is inaccurate (accents, background noise) | Wrong matches | Show the editable transcript; allow text correction; use AI to tolerate errors |
| Informal addresses geocode poorly ("near XYZ chowk") | Pins in the wrong place | Fall back to the area centroid; maintain a Pune landmark and area lookup; flag low confidence |
| AI extraction errors or hallucinated details | Misleading listings | Confidence scores, required source and registration URLs, admin review |
| Stale or expired events | Poor user trust | Expiry rules, refresh cycle, "last verified" shown on cards |
| Live API failure during the demo | Failed demo | Cached responses and seeded data mode |
| API costs exceed free tiers | Service stops | Caching, rate limiting, batching agent runs |

---

## 16. Success Metrics

### Demo / Hackathon
- End-to-end Marathi voice flow completed live without failure.
- Number of real Pune listings on the map (target: 50+ across 5 categories).
- Query relevance: matched results judged correct for sample test queries.
- Response time from query to map fly-to.

### Post-Launch Product
- Weekly active users and number of searches.
- Click-through rate to official registration pages, the main measure of impact.
- Share of searches made by voice and in Marathi.
- Listing freshness: percentage verified within the refresh window.
- Coverage: number of neighbourhoods and categories with active listings.

---

## 17. Related Documents

| Document | Purpose |
|---|---|
| [`write-up.md`](write-up.md) | Original idea and pitch |
| [MazePune](https://mazepune.in) | Reference civic map for Pune and PCMC that inspired the product (see §1.1) |
| [`tech-stack.md`](tech-stack.md) | Technology choices for frontend, backend, AI, speech, maps, database and hosting |
| [`mvp.md`](mvp.md) | Exact feature cut and acceptance criteria for the hackathon MVP |
| [`implementation-plan-application.md`](implementation-plan-application.md) | Step-by-step build plan for the web app (map, search, voice, i18n, auth) |
| [`implementation-plan-agent.md`](implementation-plan-agent.md) | Step-by-step build plan for the AI data agent (sources, extraction, geocoding, refresh) |

---

## 18. Glossary

| Term | Meaning |
|---|---|
| **STT** | Speech-to-text: converts spoken audio into written text |
| **NLU** | Natural language understanding: working out what a user's query means |
| **Geocoding** | Converting an address or place name into map coordinates |
| **Geofence** | A geographic boundary (here, Pune) used to accept or reject locations |
| **Fly-to** | A map animation that moves and zooms to a location |
| **i18n** | Internationalization: designing software so it can support several languages |
| **Deduplication** | Merging or removing duplicate records of the same community or event |
| **MoSCoW** | Prioritization method: Must, Should, Could, Won't have |
| **PMC / PCMC** | Pune Municipal Corporation / Pimpri-Chinchwad Municipal Corporation |
| **DPDP Act** | India's Digital Personal Data Protection Act, 2023 |
