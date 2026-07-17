# Pharmacy AI Support Chatbot

A ready-to-demo customer support chatbot for pharmacies / medical shops.
Built as a portfolio + freelance sales project — sell this same codebase to
any small business by swapping the knowledge base.

## What it does

- Answers customer questions about store timings, delivery, prescriptions,
  returns, and product availability
- Works in two modes:
  - **Fallback mode** (default, no cost): rule-based answers from `data/knowledge_base.json`
  - **Smart mode**: if you add an `OPENAI_API_KEY`, it uses GPT to answer
    naturally and handle follow-up questions, while still staying grounded
    in the store's own info
- Clean, branded chat widget (works on desktop and mobile)

## Run it locally

```bash
pip install -r requirements.txt
uvicorn app:app --reload
```

Open `http://localhost:8000` in your browser.

To enable smart mode, set your OpenAI key before running:

```bash
export OPENAI_API_KEY="sk-..."      # Mac/Linux
set OPENAI_API_KEY=sk-...           # Windows cmd
uvicorn app:app --reload
```

## Deploy it for free (for demos or a real client)

**Render.com** (easiest, free tier):
1. Push this folder to a GitHub repo
2. On render.com → New → Web Service → connect the repo
3. Build command: `pip install -r requirements.txt`
4. Start command: `uvicorn app:app --host 0.0.0.0 --port $PORT`
5. Add `OPENAI_API_KEY` under Environment if using smart mode

**Railway.app** works the same way and is also free to start.

Once deployed you'll get a public URL like `https://your-app.onrender.com`
— that's what you demo to clients or embed on their site with an `<iframe>`.

## How to customize this for a new client (this is your product to resell)

1. Edit `data/knowledge_base.json` with their store info, policies, and products
2. Edit the header title/colors in `static/index.html` to match their branding
3. Deploy a fresh copy under their name
4. Charge for: setup + knowledge base customization + branding + (optional)
   OpenAI key wiring + monthly maintenance

## Using this to get freelance clients

**Portfolio listing (Freelancer/Fiverr):**
- Title: "I will build a custom AI support chatbot for your business website"
- Show the live demo link + a screen recording of a conversation
- List starting price at $15-25 for your first jobs (to build reviews),
  then raise it once you have 3-5 reviews

**Who to pitch:**
- Local pharmacies, clinics, small retail shops, restaurants — any small
  business that answers the same customer questions repeatedly
- Search job boards for "chatbot", "customer support bot", "FAQ bot"

**What to say in proposals:**
Keep it short, reference their actual business, and link the live demo
directly — don't make them imagine it. Example opener:

> "I built a working AI support chatbot for a pharmacy — happy to share
> the live demo. I can customize the same system with your business's
> info (hours, products, policies) and have it live on your site within
> 2-3 days."

## Project structure

```
pharmacy-chatbot/
├── app.py                  # FastAPI backend (chat logic + API)
├── data/
│   └── knowledge_base.json # Store info — edit this per client
├── static/
│   └── index.html          # Chat widget UI (embeddable)
├── requirements.txt
└── README.md
```
