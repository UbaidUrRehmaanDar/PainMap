# API Keys Setup Guide

## 🔑 Required API Keys

### 1. Reddit API (PRAW) - 2 keys needed

**Where to get:**
1. Visit: https://www.reddit.com/prefs/apps
2. Scroll to bottom and click **"Create App"** or **"Create Another App"**

**Configuration:**
```
Name: PainMap
App type: ⚪ web app  ⚪ installed app  🔘 script  ⚪ personal use
Description: Market research tool for hackathon
About URL: (leave blank)
Redirect URI: http://localhost:8000
```

3. Click **"Create app"**

**What to copy:**
- **Client ID**: The string under "personal use script" (looks like: `abc123XYZ`)
- **Client Secret**: The "secret" field (looks like: `xyz789ABC-def456`)

**Add to `.env`:**
```env
REDDIT_CLIENT_ID=abc123XYZ
REDDIT_CLIENT_SECRET=xyz789ABC-def456
```

---

### 2. Google Gemini API - 3 keys needed (for rate limit handling)

**Where to get:**
1. Visit: https://aistudio.google.com/app/apikey
2. Sign in with your Google account
3. Click **"Create API Key"**
4. Select a Google Cloud project (or click "Create new project")
5. Copy the API key (looks like: `AIzaSyA...`)
6. **Repeat steps 3-5 two more times** to get 3 total keys

**Why 3 keys?**
- Gemini free tier: 15 requests/minute per key
- With 3 keys: 45 requests/minute total
- Automatic rotation when rate limits hit

**Add to `.env`:**
```env
GEMINI_API_KEY_1=AIzaSyA_your_first_key_here
GEMINI_API_KEY_2=AIzaSyB_your_second_key_here
GEMINI_API_KEY_3=AIzaSyC_your_third_key_here
```

**Optional:** Add more keys (up to 9 supported):
```env
GEMINI_API_KEY_4=AIzaSyD_your_fourth_key_here
GEMINI_API_KEY_5=AIzaSyE_your_fifth_key_here
```

---

## 📝 Complete `.env` Template

```env
# Reddit API Credentials
REDDIT_CLIENT_ID=your_reddit_client_id_here
REDDIT_CLIENT_SECRET=your_reddit_secret_here
REDDIT_USER_AGENT=painmap/1.0

# Google Gemini API Keys (Multiple keys for rate limit handling)
# Using gemini-2.0-flash-exp model
GEMINI_API_KEY_1=your_first_gemini_key_here
GEMINI_API_KEY_2=your_second_gemini_key_here
GEMINI_API_KEY_3=your_third_gemini_key_here
```

---

## ✅ Verification

After adding keys, run:

```bash
cd backend
python verify_setup.py
```

Expected output:
```
✓ REDDIT_CLIENT_ID: abc123XYZ...
✓ REDDIT_CLIENT_SECRET: xyz789ABC...
✓ GEMINI_API_KEY_1: AIzaSyA...
✓ GEMINI_API_KEY_2: AIzaSyB...
✓ GEMINI_API_KEY_3: AIzaSyC...
✓ Found 3 valid Gemini API key(s)
```

---

## 🚨 Important Notes

### Security
- ❌ **NEVER commit `.env` to git**
- ✅ `.env` is already in `.gitignore`
- ✅ `.env.example` is safe to commit (has placeholders only)

### Reddit API
- Free tier: 60 requests/minute
- No credit card required
- Instant activation

### Gemini API
- Free tier: 15 requests/minute per key
- 1,500 requests/day per key
- No credit card required
- May require phone verification

### Rate Limits
If you see "Rate limit exceeded":
- The system will automatically rotate to next Gemini key
- Reddit has fixture fallback if rate limited
- All sources have fallback mechanisms

---

## 🔧 Testing Individual APIs

### Test Reddit API:
```python
import praw
import os

reddit = praw.Reddit(
    client_id="your_client_id",
    client_secret="your_client_secret",
    user_agent="painmap/1.0"
)

# Test fetch
for post in reddit.subreddit("test").hot(limit=3):
    print(post.title)
```

### Test Gemini API:
```python
import google.generativeai as genai

genai.configure(api_key="your_api_key")
model = genai.GenerativeModel("gemini-2.0-flash-exp")
response = model.generate_content("Say hello")
print(response.text)
```

---

## 📞 Support

### Reddit API Issues:
- Documentation: https://praw.readthedocs.io/
- Reddit API docs: https://www.reddit.com/dev/api

### Gemini API Issues:
- Documentation: https://ai.google.dev/docs
- API Studio: https://aistudio.google.com/

### Common Errors:

**"Invalid credentials"** (Reddit)
- Double-check client ID and secret
- Ensure app type is "script"
- Verify redirect URI is set

**"API key not valid"** (Gemini)
- Check key is copied completely
- Verify project has Gemini API enabled
- Try regenerating the key

**"Rate limit exceeded"**
- Wait 60 seconds and retry
- Add more Gemini keys
- System will auto-rotate keys
