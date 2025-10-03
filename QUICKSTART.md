# Quick Start Guide

Get your NIW Application Assistant running in 10 minutes!

## Prerequisites Checklist

Before you begin, make sure you have:

- [ ] Python 3.11 or higher installed
- [ ] Supabase account created (free at https://supabase.com)
- [ ] OpenAI API key (from https://platform.openai.com)
- [ ] Anthropic API key (from https://console.anthropic.com)

## Step-by-Step Setup

### 1. Run Setup Script (5 minutes)

```bash
cd /Users/bennyjiang/Desktop/project/us_green_card
./setup.sh
```

This will:
- Create a Python virtual environment
- Install all dependencies
- Download required AI models
- Create necessary directories
- Generate a `.env` template

### 2. Configure API Keys (2 minutes)

Edit the `.env` file:

```bash
nano .env
# or use your favorite editor
```

Add your credentials:

```env
SUPABASE_URL=https://xxxxx.supabase.co
SUPABASE_KEY=eyJxxxxxxxxxxxx
OPENAI_API_KEY=sk-xxxxxxxxxxxxx
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxx
```

### 3. Setup Supabase Database (3 minutes)

1. Go to your Supabase project dashboard
2. Click on "SQL Editor" in the left sidebar
3. Create a new query
4. Copy the entire contents of `database/schema.sql`
5. Paste and click "Run"

You should see: "Success. No rows returned"

### 4. Run the Application

```bash
./run.sh
```

Or manually:

```bash
source venv/bin/activate
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## First-Time Usage Flow

### 1. Create Account (1 minute)
- Enter your email and full name in the sidebar
- Click "Continue"

### 2. Upload Your CV (2 minutes)
- Click "Upload Documents" in sidebar
- Upload your CV (PDF or DOCX)
- Select "cv" as document type
- Click "Process Document"
- Wait for AI parsing to complete

### 3. Fill Profile (2 minutes)
- Click "Profile & CV" in sidebar
- Enter:
  - Field of expertise
  - Current position
  - Nationality
  - Research interests
- Click "Save Profile"

### 4. Generate Petition (5 minutes)
- Click "Generate Petition" in sidebar
- Click "Generate Arguments"
  - AI analyzes your profile and creates 3-prong NIW arguments
  - Review the generated arguments
- Click "Generate Petition Letter"
  - AI drafts a complete petition letter (this takes ~1 minute)
  - Review and edit the letter as needed
- Click "Save Edits"

### 5. Find Referees (5 minutes)
- Click "Find Referees" in sidebar
- Enter your full name (as it appears on publications)
- Click "Find Referees"
  - AI searches Google Scholar and Semantic Scholar
  - Finds coauthors, people who cited your work
  - Ranks them by relevance
- Review the list and update statuses
- Click "Generate Request Email" for each referee you want to contact

### 6. Export (1 minute)
- Click "Export" in sidebar
- Click "Download Petition Letter PDF"
- Save the PDF to your computer

## Common Issues

### "Database connection failed"
- Check your `SUPABASE_URL` and `SUPABASE_KEY` in `.env`
- Verify your Supabase project is active
- Run the schema.sql if you haven't already

### "API key invalid"
- Verify OpenAI and Anthropic API keys are correct
- Check that you have credits/billing set up
- Make sure there are no extra spaces in the `.env` file

### "Module not found"
- Make sure you activated the virtual environment: `source venv/bin/activate`
- Re-run setup: `./setup.sh`

### Document parsing fails
- Check that your PDF isn't password-protected
- Try a different file format (DOCX instead of PDF)
- Make sure the file isn't corrupted

### Referee discovery returns no results
- Use your name exactly as it appears on publications
- Check that you have publications uploaded
- Google Scholar may be rate-limiting (wait a minute and try again)

## Tips for Best Results

### 📄 Document Upload
- Upload high-quality PDFs (not scanned images)
- Include all publications, even older ones
- Upload awards, patents, media coverage

### 📝 Profile
- Be specific about your field and expertise
- List research interests that align with US national priorities
- Keep position titles formal and clear

### ✍️ Petition Letter
- Review and edit AI-generated content
- Add specific numbers (publications, citations, impact)
- Personalize the narrative to your story
- Have someone proofread before finalizing

### 👥 Referees
- Aim for 3-5 strong letters
- Mix of independent experts and collaborators
- Prefer senior researchers with high h-index
- Personalize each request email

### 📦 Export
- Download and save all PDFs
- Keep copies of all source documents
- Organize exhibits systematically

## Next Steps After Using the App

1. **Legal Review**: Have an immigration attorney review your petition
2. **Evidence Gathering**: Collect physical copies of all exhibits
3. **Reference Letters**: Follow up with referees, provide guidelines
4. **Form I-140**: Fill out the official USCIS form
5. **Submission**: File your complete petition package

## Cost Estimates

### One-Time Setup
- Supabase: Free (up to 500MB database, 1GB file storage)
- Semantic Scholar API: Free

### Per-Use Costs
- Document parsing (GPT-4o): ~$0.02-0.05 per document
- Petition generation (Claude 3.5): ~$0.20-0.50 per letter
- Referee discovery (GPT-4o + APIs): ~$0.05-0.10 per search

**Total for complete petition**: ~$1-2 in API costs

## Support

For issues, questions, or suggestions:
- Check the main [README.md](README.md)
- Review the troubleshooting section above
- Check your console/terminal for error messages

## What's Next?

Once you're comfortable with the basic flow:
- Upload more supporting documents (publications, awards)
- Generate multiple petition letter versions
- Export reference letter templates
- Organize your evidence list

---

**Remember**: This is an AI assistant tool. Always have a qualified immigration attorney review your petition before submission!

Good luck with your NIW petition! 🍀
