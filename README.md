# Resume Tailoring System

A Django-based web application that helps users tailor their resumes for specific job applications using OpenAI's API. The system generates customized resume text based on job descriptions, provides PDF downloads during creation, and stores text for viewing in history.

## Features

- **User Authentication**: Secure registration, login, and profile management
- **AI-Powered Resume Tailoring**: Uses OpenAI GPT-4 to customize resumes for specific jobs
- **Markdown Support**: AI returns formatted text in Markdown, properly converted to PDF
- **Resume Builder**: Easy-to-use form for inputting job details and base resume
- **Resume History**: Browse and search all previously generated resumes
- **Custom AI Prompts**: Personalize the AI's resume tailoring behavior
- **PDF Generation**: Automatic PDF download with preserved Markdown formatting
- **Responsive Design**: Built with Bootstrap 5 for mobile-friendly experience

## Technology Stack

- **Backend**: Django 5.1.5
- **AI**: OpenAI API (GPT-4)
- **PDF Generation**: Markdown → HTML → PDF (using xhtml2pdf)
- **Frontend**: Bootstrap 5, HTML, CSS, JavaScript
- **Database**: SQLite (development) / PostgreSQL (production)

## Project Structure

```
rt-prj/
├── myproject/
│   ├── accounts/          # User authentication & profiles
│   │   ├── models.py      # UserProfile with AI prompt
│   │   ├── views.py       # Login, register, settings
│   │   ├── forms.py       # User forms
│   │   └── urls.py
│   ├── resumes/           # Resume building & history
│   │   ├── models.py      # Resume model
│   │   ├── views.py       # Dashboard, history, detail
│   │   ├── forms.py       # Resume forms
│   │   ├── services.py    # OpenAI integration
│   │   ├── utils.py       # PDF generation
│   │   └── urls.py
│   ├── templates/         # HTML templates
│   │   ├── base.html
│   │   ├── accounts/
│   │   └── resumes/
│   └── myproject/         # Project settings
│       ├── settings.py
│       ├── urls.py
│       └── wsgi.py
├── .env                   # Environment variables
├── requirements.txt       # Python dependencies
└── README.md
```

## Installation & Setup

### Prerequisites

- Python 3.10 or higher
- pip
- Virtual environment (recommended)
- OpenAI API key

### Step 1: Clone or Navigate to Project

```bash
cd d:\rt-prj
```

### Step 2: Create and Activate Virtual Environment

```bash
python -m venv venv
.\venv\Scripts\activate  # Windows
# source venv/bin/activate  # macOS/Linux
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Edit the `.env` file in the root directory:

```env
# OpenAI API - IMPORTANT: Add your API key here!
OPENAI_API_KEY=your-actual-openai-api-key-here
OPENAI_MODEL=gpt-4

# Django Settings
SECRET_KEY=django-insecure-change-this-in-production
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
```

**⚠️ IMPORTANT**: You must add your OpenAI API key to the `.env` file for the application to work!

### Step 5: Run Migrations

```bash
cd myproject
python manage.py migrate
```

### Step 6: Create a Superuser (Admin)

```bash
python manage.py createsuperuser
```

Follow the prompts to create an admin account.

### Step 7: Run the Development Server

```bash
python manage.py runserver
```

The application will be available at: `http://127.0.0.1:8000/`

## Usage

### 1. Register/Login

- Navigate to `http://127.0.0.1:8000/`
- Create a new account or login with existing credentials

### 2. Build a Resume

1. From the dashboard, fill out the form:
   - Enter your name
   - Enter target company and job title
   - Paste the job description
   - Paste your base resume
2. Click "Build Tailored Resume"
3. Wait for processing (usually 10-30 seconds)
4. PDF will download automatically
5. Resume text is saved to your history

### 3. View History

- Click "History" in the navigation
- Browse all your generated resumes
- Search by company or job title
- Filter by status
- Click any resume to view details

### 4. Customize AI Settings

- Click "Settings" in the navigation
- Update your profile information
- Customize the AI prompt for tailoring
- Change your password

## API Keys

### Getting an OpenAI API Key

1. Go to [OpenAI Platform](https://platform.openai.com/)
2. Sign up or log in
3. Navigate to API Keys section
4. Create a new API key
5. Copy and paste into `.env` file

**Note**: OpenAI API usage incurs costs. Check their pricing at [openai.com/pricing](https://openai.com/pricing)

## Markdown Formatting Support

The system automatically converts Markdown formatted text from OpenAI into beautifully formatted PDFs.

### Supported Markdown Features

- **Headers**: `# H1`, `## H2`, `### H3`
- **Bold**: `**bold text**`
- **Italic**: `*italic text*`
- **Lists**: 
  - Bullet lists with `-` or `*`
  - Numbered lists with `1.`, `2.`, etc.
- **Code**: `` `inline code` `` and code blocks with triple backticks
- **Blockquotes**: `> quoted text`
- **Tables**: Full table support with alignment
- **Links**: `[text](url)`

### How It Works

1. OpenAI returns resume in Markdown format
2. System converts Markdown → HTML
3. HTML styled with professional CSS
4. HTML → PDF with preserved formatting
5. PDF downloaded with proper fonts, spacing, and layout

This ensures your resumes look professional with:
- Proper section headers
- Formatted bullet points
- Bold emphasis on key achievements
- Clean, readable layout

## Admin Panel

Access the Django admin panel at `http://127.0.0.1:8000/admin/`

Use the superuser credentials you created to:
- View all users and their profiles
- View all generated resumes
- Manage application data

## Troubleshooting

### Issue: "ModuleNotFoundError: No module named 'django'"

**Solution**: Make sure your virtual environment is activated and dependencies are installed:
```bash
.\venv\Scripts\activate
pip install -r requirements.txt
```

### Issue: "OpenAI API error"

**Solutions**:
- Check that your API key is correctly set in `.env`
- Verify you have API credits in your OpenAI account
- Check your internet connection

### Issue: "Database is locked"

**Solution**: Make sure no other Django process is running:
```bash
# Stop any running servers (Ctrl+C)
# Delete db.sqlite3 if needed and re-run migrations
```

### Issue: "Template not found"

**Solution**: Make sure templates directory exists and settings are correct:
```bash
# Check that TEMPLATES 'DIRS' includes templates folder in settings.py
```

## Database Schema

### User Profile
- Extends Django's built-in User model
- Stores custom AI prompt for each user

### Resume
- User (ForeignKey)
- Profile name
- Target company
- Job title
- Job URL (optional)
- Job description
- Initial resume text
- Tailored resume text
- Status (pending/completed/failed)
- Error message (if failed)
- Timestamps

## Security Notes

- Never commit `.env` file to version control
- Change `SECRET_KEY` in production
- Set `DEBUG=False` in production
- Use PostgreSQL in production
- Use HTTPS in production
- Keep dependencies updated

## Future Enhancements

- PDF download from history (regenerate on-demand)
- Multiple resume templates
- Export to Word format
- Resume comparison feature
- Email notifications
- Batch processing
- Resume scoring/feedback
- Cover letter generation
- Delete resume functionality

## License

This project is for educational and personal use.

## Support

For issues or questions, please refer to the design document at `initial design.md`

---

**Built with ❤️ using Django and OpenAI**
