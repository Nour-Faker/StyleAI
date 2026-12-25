# StyleAI web app

Next.js and Tailwind CSS. See the [main README](../README.md) for setup.

- `app/`: one folder per page
- `components/`: interface pieces used by the pages
- `lib/api.js`: every call to the backend
- `lib/labels.js`: French names for the values the API returns
- `app/globals.css`: colors, fonts and shared styles

Set `NEXT_PUBLIC_API_URL` in `.env.local` if the API is not on `http://localhost:8000`.
