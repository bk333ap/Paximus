# Pax-like Prototype - Shared Turn-Based AI Strategy Game

Private two-player online game inspired by Pax Historia, using free Gemini Flash.

## Features (current prototype)
- Real-world 2D map with region-level ownership (partial border changes possible)
- Click country on map → see info → confirm claim
- Turn-based: Player A acts → Player B acts → Jump Forward
- Shared game state (both players see the same world)
- Gemini Flash for simulation (responsive to player choices, not pure chaos)
- Simple web interface

## Deploy Online (easiest way - Render)

### Step 1: Put the project on GitHub
1. Create a free account at https://github.com
2. Create a new repository (name it something like `pax-like`)
3. Upload all the files from this folder (or use Git if you know it)

### Step 2: Deploy on Render
1. Go to https://render.com and sign up (free, you can use your GitHub account)
2. Click **New** → **Web Service**
3. Connect your GitHub repository
4. Render should detect the settings automatically (or use these):
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`
5. Under **Environment Variables**, add:
   - Key: `GOOGLE_API_KEY`
   - Value: your free Gemini API key from https://aistudio.google.com/apikey
6. Click **Create Web Service**

Wait a few minutes. You’ll get a public link like `https://pax-like.onrender.com`.

Open that link on both computers and you can play together.

**Note:** Free Render apps go to sleep after 15 minutes of no use. The first load after sleep takes ~30-60 seconds. This is normal.

## Current Status (prototype)
- Interactive real-world country map (Natural Earth 110m)
- Click country → info panel → Confirm to claim
- Shared turn-based flow (both act → Jump)
- Gemini Flash integration on Jump (requires API key)
- Dark-themed Leaflet map

## Still TODO
- Full region-level (Admin-1) ownership and partial border changes
- Parse Gemini structured output and apply region transfers to the map
- Better date advancement and history summarization
- Persist game state to disk
- Polish UI and error handling

The country selection and basic turn/jump loop are functional. Add your Gemini key and you can test the shared game.