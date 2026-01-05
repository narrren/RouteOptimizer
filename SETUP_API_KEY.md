# Google Maps API Key Setup Guide

## Step 1: Get Your API Key

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Sign in with your Google account
3. Create a new project (or select an existing one)
4. Click on "APIs & Services" > "Library"
5. Search for and enable these APIs:
   - **Maps JavaScript API**
   - **Geocoding API**
   - **Directions API**

## Step 2: Create API Key

1. Go to "APIs & Services" > "Credentials"
2. Click "Create Credentials" > "API Key"
3. Copy your API key

## Step 3: Configure in FleetSync

### Option A: Using .env file (Recommended)

1. Open the `.env` file in the project folder:
   ```
   C:\Users\naren\Desktop\RouteOptimizer\.env
   ```

2. Add your API key:
   ```
   GOOGLE_MAPS_API_KEY=YOUR_ACTUAL_API_KEY_HERE
   ```

3. Save the file

4. Restart the server (close and restart the PowerShell window running the app)

### Option B: Using Environment Variable

**Windows PowerShell:**
```powershell
$env:GOOGLE_MAPS_API_KEY="YOUR_ACTUAL_API_KEY_HERE"
python app.py
```

**Windows Command Prompt:**
```cmd
set GOOGLE_MAPS_API_KEY=YOUR_ACTUAL_API_KEY_HERE
python app.py
```

## Step 4: Restrict Your API Key (Recommended for Security)

1. In Google Cloud Console, go to "APIs & Services" > "Credentials"
2. Click on your API key
3. Under "API restrictions", select "Restrict key"
4. Select only these APIs:
   - Maps JavaScript API
   - Geocoding API
   - Directions API
5. Under "Application restrictions", you can restrict by HTTP referrer (for web apps)

## Troubleshooting

- **"API key not valid"**: Make sure you've enabled all three required APIs
- **"This API project is not authorized"**: Enable the APIs in the API Library
- **Map not loading**: Check browser console for errors (F12)
- **Routes not calculating**: Verify Directions API is enabled

## Free Tier Limits

Google Maps offers a free tier with $200 credit per month, which typically covers:
- 28,000 map loads
- 40,000 geocoding requests
- 2,500 directions requests

This is usually sufficient for development and small-scale use.

