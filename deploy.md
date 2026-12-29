# Deployment Guide: 100 Days Challenge

| Part | Runs on |
|---|---|
| Database (accounts, ticks, notes) | Supabase |
| Backend (`backend/`) | Vercel project 1 |
| Website (`frontend/`) | Vercel project 2 |

Both Vercel projects come from the same GitHub repository. Do the steps in this order.
Type passwords and keys only into Supabase and Vercel, never into a file that goes to GitHub.

## 1. Supabase: the database

1. Create a project at https://supabase.com/dashboard. Save the database password. Remember the region.
2. Click **Connect** at the top and choose **Transaction pooler**. The address uses port **6543**.
   The "Direct connection" address does not work from Vercel.
3. Copy it and replace `[YOUR-PASSWORD]` with your database password.
   If the password has symbols such as `@`, `#` or `/`, reset it to one with only letters and digits.

You do not create any tables. The backend does that, and closes them to Supabase's public web API.

## 2. Vercel project 1: the backend

1. Open https://vercel.com/new and **Import** the `100daysChallenge` repository.
   Do not use a "Clone" page: that makes a second repository.
2. Project name: `100-days-challenge-api`. Root Directory: `backend`.
3. Add these environment variables:

| Name | Value |
|---|---|
| `DATABASE_URL` | the Supabase address from step 1 |
| `SECRET_KEY` | your own random text, see below |
| `ALLOWED_EMAILS` | the email you will log in with. Separate several with commas |
| `FRONTEND_URL` | `https://100-days-challenge.vercel.app` (correct it in step 4 if yours differs) |

Make the secret key on your computer, and use it only for the live site:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

4. Click **Deploy**. Then open `https://<your backend>/api/v1/health`. It must show `{"status":"ok"}`.
5. In **Settings > Functions**, choose the region closest to your Supabase region, then redeploy.
   Otherwise every click travels between continents.

## 3. Vercel project 2: the website

1. Import the same repository again. Project name: `100-days-challenge`. Root Directory: `frontend`.
2. Add `NEXT_PUBLIC_API_URL` = `https://<your backend>/api/v1`
3. Click **Deploy**.

## 4. Connect the two

1. Copy the website's real address. If it differs from `FRONTEND_URL` in project 1, correct it there and redeploy project 1.
2. Open the website and **create your account straight away**. Only emails in `ALLOWED_EMAILS` can register,
   but the email is not verified, so the first person to use yours would get the account.

## If something fails

| What you see | What to check |
|---|---|
| Backend page shows a server error | The log in Vercel. A bad `SECRET_KEY` or `DATABASE_URL` is named there |
| "Can't reach the backend" | `NEXT_PUBLIC_API_URL` in project 2, `FRONTEND_URL` in project 1. Redeploy after a change |
| "Sign-up is closed for this email address" | `ALLOWED_EMAILS` in project 1, then redeploy |
| It stopped after a break | Supabase pauses free projects after a week without use. Restore it in the dashboard |

Every push to `main` on GitHub updates both projects. Ticks made on your own computer stay there:
the live site has its own database.
