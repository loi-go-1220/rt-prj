# Quick Start Guide - Resume Tailoring System

## ⚡ Get Started in 5 Minutes

### 1. Add Your OpenAI API Key

Edit `.env` file and add your OpenAI API key:

```env
OPENAI_API_KEY=sk-your-actual-key-here
```

Don't have an API key? Get one at [platform.openai.com/api-keys](https://platform.openai.com/api-keys)

### 2. Create a Superuser (Optional but Recommended)

```bash
cd myproject
python manage.py createsuperuser
```

Enter a username, email, and password when prompted.

### 3. Start the Server

```bash
python manage.py runserver
```

### 4. Open Your Browser

Navigate to: **http://127.0.0.1:8000/**

### 5. Register and Start Building Resumes!

1. Click "Register" and create an account
2. Fill out the resume builder form
3. Click "Build Tailored Resume"
4. Download your tailored resume PDF!

---

## 🎯 What's Next?

### Customize Your AI Prompt

1. Go to **Settings** in the navigation
2. Scroll to "AI Prompt Settings"
3. Customize the prompt to match your style
4. Save changes

### View Your History

1. Click **History** in the navigation
2. Browse all your generated resumes
3. Click any resume to view full details
4. Use the regenerate button to download PDF again

### Access Admin Panel

Go to: **http://127.0.0.1:8000/admin/**

Login with your superuser credentials to:
- View all users and resumes
- Manage application data
- Monitor system activity

---

## 📝 Tips

- **Save Time**: Keep your base resume in a text file for easy copy/paste
- **Be Specific**: More detailed job descriptions = better tailored resumes
- **Experiment**: Try different AI prompts to find your perfect style
- **Review**: Always review the generated resume before using it

---

## ⚠️ Common Issues

**"OpenAI API error"**
- Check your API key in `.env`
- Verify you have credits in your OpenAI account

**"Server won't start"**
- Make sure virtual environment is activated: `.\venv\Scripts\activate`
- Check that port 8000 is not in use

**"Can't log in"**
- Make sure you registered an account first
- Use the superuser account if you created one

---

## 🚀 Ready to Go!

Your Resume Tailoring System is ready to use. Start creating tailored resumes and land your dream job!

For detailed documentation, see `README.md`
