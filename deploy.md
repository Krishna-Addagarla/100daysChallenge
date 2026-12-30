# Deployment Guide: 100 Days Challenge

| Part | Runs on |
|---|---|
| Database (accounts, ticks, notes) | Supabase |
| Website (`frontend/`) and backend (`backend/`) | One Vercel project, on one address |

`vercel.json` tells Vercel how: addresses starting with `/api/v1/` go to the backend, everything else to the website.
This uses [Vercel Services](https://vercel.com/docs/services), which is in beta (December 2026).

Type passwords and keys only into Supabase and Vercel, never into a file that goes to GitHub.

## 1. Supabase: the database

1. Create a project at https://supabase.com/dashboard. Save the database password. Remember the region.
2. Click **Connect** at the top and choose **Transaction pooler**. The address uses port **6543**.
   The "Direct connection" address does not work from Vercel.
3. Copy it and replace `[YOUR-PASSWORD]` with your database password.
   If the password has symbols such as `@`, `#` or `/`, reset it to one with only letters and digits.

You do not create any tables. The backend does that, and closes them to Supabase's public web API.

## 2. Vercel: the website and the backend

1. Open https://vercel.com/new and **Import** the `100daysChallenge` repository.
   Do not use a "Clone" page: that makes a second repository.
2. Project name: `100-days-challenge` (small letters only).
3. **Root Directory: leave it at the top of the repository**, not `frontend` or `backend`.
4. **Framework Preset: Services.**
5. Add these environment variables:

| Name | Value |
|---|---|
| `DATABASE_URL` | the Supabase address from step 1 |
| `SECRET_KEY` | your own random text, see below |
| `ALLOWED_EMAILS` | the email you will log in with. Separate several with commas |

Make the secret key on your computer, and use it only for the live site:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

6. Click **Deploy**. Then open `https://<your site>/api/v1/health`. It must show `{"status":"ok"}`.
7. Open the website and **create your account straight away**. Only emails in `ALLOWED_EMAILS` can register,
   but the email is not verified, so the first person to use yours would get the account.
8. In **Settings > Functions**, choose the region closest to your Supabase region, then redeploy.
   Otherwise every click travels between continents.

## If something fails

| What you see | What to check |
|---|---|
| The website opens but `/api/v1/health` is "not found" | Root Directory and Framework Preset, steps 3 and 4 |
| `/api/v1/health` shows a server error | The log in Vercel. A bad `SECRET_KEY` or `DATABASE_URL` is named there |
| "Sign-up is closed for this email address" | `ALLOWED_EMAILS`, then redeploy |
| It stopped after a break | Supabase pauses free projects after a week without use. Restore it in the dashboard |

Every push to `main` on GitHub updates the live site. Ticks made on your own computer stay there:
the live site has its own database.
