# How StyleAI works

## The problem and the solution

Choosing clothes every morning means weighing three things at once: what you own, the weather, and
where you are going. StyleAI does it in four steps:

1. **See.** A computer vision model recognizes each garment from a photo.
2. **Know.** Each garment is stored with its type, colors, warmth and formality.
3. **Choose.** A scoring algorithm compares every possible outfit for today.
4. **Explain.** A language model says why the outfit works, and answers questions.

Everything runs on your own computer, for free. The only thing sent out is your city, to get the
weather.

## Architecture

```mermaid
flowchart LR
    user((You)) --> web

    subgraph computer[Your computer]
        web[Web app<br/>Next.js]
        subgraph backend[Backend, FastAPI]
            routes[Routes] --> services[Services]
            services --> scorer[Outfit scorer]
            routes --> tagger[Clothing recognition]
            routes --> colors[Color detection]
            services --> stylist[Stylist]
        end
        db[(SQLite)]
        photos[(Photos)]
        ollama[Ollama<br/>Ministral 3]
    end

    web -- HTTP, JSON --> routes
    services --> db
    services --> photos
    stylist --> ollama
    routes -- city --> meteo[Open-Meteo]
```

The backend is split so that each layer has one job (paths are inside `backend/`):

| Layer | Folder | Job | Must not |
|---|---|---|---|
| Routes | `app/api/routes` | Read requests, choose status codes, write French error messages | Contain business rules |
| Services | `app/services` | Business rules: scoring, recommendations, wardrobe, weather | Know about HTTP |
| AI | `app/ai` | Recognition, colors, language model | Touch the database |
| Schemas | `app/schemas` | Validate everything that enters or leaves the API | |
| Database | `app/db`, `migrations` | Tables and their history | |
| Core | `app/core` | Settings and the clothing catalog | |

The split makes the rules testable alone: the scorer's tests need no server, database or model.

### Data

| Table | Holds |
|---|---|
| `wardrobe_items` | One row per garment: type, colors, styles, warmth, formality, times worn |
| `outfit_recommendations` | Each suggested outfit, its weather, explanation and feedback |
| `user_profiles` | The city used for the weather |

## Adding a garment

```mermaid
sequenceDiagram
    participant W as Web app
    participant A as API
    participant R as Recognition
    participant C as Colors
    participant D as Database
    W->>A: photo
    A->>A: check, rotate, shrink, drop metadata
    A->>R: photo
    R-->>A: type, confidence, styles
    A->>C: photo
    C-->>A: main colors
    A->>D: save garment
    A-->>W: garment, confidence
```

1. **Clean the photo** (`services/images.py`). The file is opened as an image, whatever its name says,
   and saved as a new JPEG of at most 1200 px. This rejects fake files and removes metadata such as
   GPS position.
2. **Recognize the type** (`ai/tagger.py`). A neural network turns the photo into a list of numbers
   that describes it. The same model turns the phrases "a photo of a jacket", "a photo of a dress" and
   so on into numbers too, one for each of the 32 types. The closest phrase wins. Styles are found
   the same way.
3. **Find the colors** (`ai/colors.py`). See below.
4. **Fill in the rest** (`core/catalog.py`). Warmth, formality and season come from the type: a coat
   is warm, a T-shirt is relaxed. Correcting the type updates them.

If the model is less than 50% sure, the web app asks you to check the result.

### Colors

Averaging the photo would mostly measure the background, so:

1. **Remove the backdrop.** Starting from the edges, fill every connected pixel of a similar color.
   What is left is the garment. If almost nothing is left (a white shirt on a white wall), use the
   whole photo.
2. **Group** the remaining pixels into 12 shades and measure each one's share.
3. **Name** each shade after the closest of 31 reference colors. Distance is measured in CIELAB, a
   color space built so that numeric distance matches what the eye sees, unlike RGB.
4. **Protect grays.** A shade with almost no tint can only be called white, silver, gray, charcoal or
   black. Otherwise a slightly bluish gray gets called "lavender".

## Choosing the outfit

`services/outfit_scorer.py` lists every combination of top + bottom + shoes, and one-piece + shoes,
then scores each one:

```
score = 0.40 × weather + 0.35 × occasion + 0.25 × colors − 0.30 × recent wear
```

| Part | How it is measured |
|---|---|
| **Weather** | Compares each garment's warmth with the "feels like" temperature. Between 15 and 22°C everything fits; below, warm clothes win; above, light ones do. Sandals lose most of their points when rain is likely. |
| **Occasion** | Each occasion has a formality range, such as 0.4 to 0.75 for work. Points drop with the distance from the range. |
| **Colors** | Each pair of garments is compared. Neutrals (black, white, navy, beige...) go with everything. Otherwise the hues must be close or opposite on the color wheel. |
| **Recent wear** | Full penalty just after wearing, fading to zero over 7 days. Shoes and coats are exempt, because people do repeat those. |

Weather weighs most because being cold spoils a day more than a daring color match.

If it feels colder than 15°C, or rain is likely, the coat or jacket that scores best is added.

With a large wardrobe the combinations explode (50 tops × 40 bottoms × 20 shoes = 40,000), so only the
20 best pieces of each role are combined.

### Through the day

```mermaid
stateDiagram-v2
    [*] --> Suggested
    Suggested --> Liked: J'aime
    Suggested --> Worn: Je la porte
    Liked --> Worn: Je la porte
    Suggested --> Skipped: Une autre
    Liked --> Skipped: Une autre
    Skipped --> [*]: a new outfit is suggested
    Worn --> [*]
```

`services/recommendations.py` keeps the same outfit all day for each occasion, until it is skipped.
Skipped combinations don't come back that day. If a garment in the outfit is deleted, a new outfit is
chosen.

## The stylist

`ai/stylist.py` sends a small language model the facts it needs: the clothes, the weather and the
occasion. The instructions tell it to mention only the clothes that are listed.

Everything it reads is in French, including garment names (`core/french.py`). With English names, a
model this small translated them badly: "trousers" once became "trous de pantalon".

**The language model never chooses the outfit.** It explains a choice already made. This keeps the
result predictable, limits outfits to clothes you own, and lets the app work when the model is off.

For the chat, the whole wardrobe and the last 20 messages are sent each time, because the model
remembers nothing between questions.

## When something is unavailable

| Missing | What happens |
|---|---|
| Ollama, or its model | Outfits come without an explanation, added once it is back. The chat shows an error. |
| Weather | Outfits ignore the weather, and the page says so. |
| Recognition model | Uploads show an error, and loading is tried again at the next upload. |
| A top, a bottom or shoes | The page names what to add. |
| Any clothes at all | The chat asks for photos itself, without the language model, which would invent clothes. |

## Design decisions

| Decision | Why | Price |
|---|---|---|
| Rules choose outfits, not machine learning | One person's likes are too few to learn from. Rules can be read, tested and adjusted. | Doesn't learn your taste |
| Local models | Free, private, no key | Slower, and simpler writing than large online models |
| A ready-made vision model, not one trained here | Works at once, with no photo collection to download or maintain | Names the right type for about 3 photos in 4, so corrections are made easy |
| One user, no accounts | The app runs on a personal computer | Must not be put online as it is |
| SQLite | Nothing to install or start | One computer only. Postgres is supported for more. |
| Synchronous routes | Simple code. FastAPI runs them in threads, so slow model calls don't block others. | |
| One server process | A simple lock stops two requests from creating two outfits at once | Several processes would need a database constraint |
| Deleted clothes are hidden, not erased | Past outfits still show them | Their photos stay on disk |

## Security

- Secrets and personal data (`.env`, the database, photos) are ignored by git.
- Uploads are decoded and saved again, never stored as received, and limited to 10 MB.
- Only the addresses in `CORS_ORIGINS` may call the API from a browser.
- There is **no login**. Anyone who can reach the API can see and change the wardrobe. Accounts would
  plug in at `get_current_user_id` in `app/api/deps.py`; every query already filters by user.
