# Production Deployment Setup

This guide details how to deploy the **AI Sales & Inventory Copilot** in a cloud production environment.

---

## 1. Database & Backend Deployment (Render)

### Step 1: Create a PostgreSQL Database on Render
1. Log in to your [Render Dashboard](https://dashboard.render.com).
2. Click **New +** and select **PostgreSQL**.
3. Configure your database:
   * **Name**: `copilot-db`
   * **Database**: `copilot_db`
   * **User**: `postgres`
4. Select the Free tier and click **Create Database**.
5. Once active, copy the **Internal Database URL** (for backend communication) and the **External Database URL** (for database seeding).

### Step 2: Seed the Production Database
Locally, you can seed the newly created Render database by running:
```bash
# Set environment variable temporarily
$env:DATABASE_URL="<YOUR_EXTERNAL_DATABASE_URL>"

# Run data generator and seeder
python data_generation/generate_data.py
python database/seed_data.py
```

### Step 3: Deploy the FastAPI Backend
1. Click **New +** on Render and select **Web Service**.
2. Connect your GitHub repository.
3. Configure the Web Service:
   * **Name**: `copilot-backend`
   * **Runtime**: `Python`
   * **Root Directory**: `backend` (Important: points to backend subfolder)
   * **Build Command**: `pip install -r requirements.txt`
   * **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
4. Expand the **Advanced** section and add the following **Environment Variables**:
   * `DATABASE_URL`: *[Paste the Internal Database URL from Step 1]*
   * `GEMINI_API_KEY`: *[Your Gemini API Key]*
5. Click **Create Web Service**. Copy the service URL (e.g. `https://copilot-backend.onrender.com`).

---

## 2. Frontend Deployment (Vercel)

### Step 1: Initialize Vercel Project
1. Log in to [Vercel](https://vercel.com).
2. Click **Add New** -> **Project**.
3. Import your GitHub repository.

### Step 2: Configure Build Settings
1. Select the project repository.
2. In the configuration panel:
   * **Framework Preset**: `Vite`
   * **Root Directory**: `frontend` (Important: points to frontend subfolder)
3. Expand **Build and Development Settings**:
   * **Build Command**: `vite build`
   * **Output Directory**: `dist`
4. Expand **Environment Variables** and add:
   * `VITE_API_URL`: *[Paste the Render backend URL from Section 1]* (e.g. `https://copilot-backend.onrender.com`)
5. Click **Deploy**.

Vercel will build the React app and serve it via Nginx/CDN, providing a production URL.
