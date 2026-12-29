# 🚀 Deployment Guide: 100 Days Challenge

## 1. Backend (FastAPI) Deployment
We recommend deploying the backend on **Railway**, **Render**, or **Heroku**.

### Steps for Railway:
1. Push your repository to GitHub.
2. Go to [Railway.app](https://railway.app/) and create a new project.
3. Provision a **PostgreSQL** database from the Railway dashboard.
4. Add your GitHub repository as a new service.
5. In the backend service, go to **Variables** and add:
   - `DATABASE_URL` = (Connection URL from the Railway PostgreSQL service, changed to start with `postgresql+asyncpg://` instead of `postgresql://`)
   - `SECRET_KEY` = (Generate a strong random string)
   - `DEBUG` = `false`
   - `FRONTEND_URL` = (Your frontend URL, e.g., `https://my-frontend.vercel.app`)
6. Set the Root Directory to `backend`, and ensure your start command is `uvicorn app.main:app --host 0.0.0.0 --port $PORT`.

## 2. Frontend (Next.js) Deployment
We recommend deploying the frontend on **Vercel** for seamless Next.js support.

### Steps for Vercel:
1. Go to [Vercel.com](https://vercel.com/) and import your GitHub repository.
2. Set the Root Directory to `frontend`.
3. In the **Environment Variables** section, add:
   - `NEXT_PUBLIC_API_URL` = (Your deployed backend URL, e.g., `https://my-backend.up.railway.app/api/v1`)
4. Click **Deploy**. Vercel will automatically build and host your Next.js application.

## 3. Database
Nothing to run. The backend creates its tables when it starts.

Your 100 Days Challenge is now fully live! 🎉
