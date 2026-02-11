# Resume Tailoring System - Design Document

## Overview
A Django-based web application that helps users tailor their resumes for specific job applications using OpenAI's API. The system generates customized resumes, provides PDF downloads during creation, and stores text for viewing in history.

---

## Core Features

### 1. User Authentication
- User registration and login
- Session management using Django's built-in authentication
- Password reset functionality
- Secure password storage (hashed)

### 2. Resume Building (Main Feature)
- Input form for job application details
- AI-powered resume tailoring using OpenAI
- Generate PDF and automatic download
- Save resume text to database for history

### 3. Resume History
- Browse all previously generated resumes
- View tailored resume text
- Search and filter functionality

### 4. User Profile Settings
- Edit username and email
- Change password
- Customize AI prompt for resume generation
- View account statistics

---

## User Workflow

### Step 1: Authentication
1. User signs up or logs in
2. Redirected to dashboard/resume builder

### Step 2: Build Resume
1. User fills out the form:
   - **Profile Name** (single input field)
   - **Target Company** name
   - **Job Title** they're applying for
   - **Job URL** (optional)
   - **Job Description** (paste full description)
   - **Initial Resume** (base resume content)
2. User clicks "Build Resume" button
3. System processes:
   - Saves all input data to database
   - Sends request to OpenAI with:
     - Initial resume
     - Job description
     - User's custom AI prompt (from settings)
   - Receives tailored resume text
   - Saves tailored text to database
   - Generates PDF from the tailored text
   - Triggers automatic PDF download
4. User receives customized resume PDF (file is not stored on server)

### Step 3: View History
1. Navigate to "Resume History" page
2. See list of all generated resumes with:
   - Company name
   - Job title
   - Creation date
   - View button
3. Click any resume to view the tailored resume text

### Step 4: Manage Settings
1. Navigate to "Profile Settings" page
2. Update personal information
3. Modify AI prompt for custom tailoring instructions
4. Change password if needed

---

## Database Schema

### User Table
```
users
├── id (Primary Key, Auto)
├── username (CharField, Unique)
├── email (EmailField, Unique)
├── password (CharField, Hashed)
├── first_name (CharField)
├── last_name (CharField)
├── ai_prompt (TextField, Default: system default prompt)
├── date_joined (DateTimeField, Auto)
├── last_login (DateTimeField, Auto)
└── is_active (BooleanField, Default: True)
```

### Resume Table
```
resumes
├── id (Primary Key, Auto)
├── user_id (ForeignKey -> User, CASCADE)
├── profile_name (CharField) // User's name for this application
├── target_company (CharField)
├── job_title (CharField)
├── job_url (URLField, Optional)
├── job_description (TextField)
├── initial_resume_text (TextField)
├── tailored_resume_text (TextField)
├── created_at (DateTimeField, Auto)
├── updated_at (DateTimeField, Auto)
├── status (CharField) // 'pending', 'completed', 'failed'
└── error_message (TextField, Optional)
```

### Optional: AI Prompt History Table
```
prompt_history
├── id (Primary Key, Auto)
├── user_id (ForeignKey -> User, CASCADE)
├── prompt_text (TextField)
├── created_at (DateTimeField, Auto)
└── is_active (BooleanField)
```

---

## Pages Structure

### 1. Authentication Pages
- **Login Page** (`/login/`)
  - Username/email field
  - Password field
  - "Remember me" checkbox
  - "Forgot password?" link
  - Register link

- **Register Page** (`/register/`)
  - Username
  - Email
  - Password
  - Confirm password
  - Terms acceptance

- **Password Reset** (`/password-reset/`)

### 2. Dashboard/Resume Builder (`/` or `/dashboard/`)
- Navigation bar with:
  - Home
  - History
  - Settings
  - Logout
- Main form with sections:
  - **Your Profile**
    - Name input field
  - **Job Details**
    - Company name input
    - Job title input
    - Job URL input
    - Job description textarea
  - **Your Base Resume**
    - Large textarea for initial resume
- **Build Resume** button (primary action)
- Loading spinner during processing
- Success/error notifications (PDF download starts automatically after completion)

### 3. Resume History Page (`/history/`)
- Page title: "My Resume History"
- Search bar (search by company or job title)
- Filter options:
  - Date range
  - Company name
  - Status
- Resume list (cards or table):
  - Company name
  - Job title
  - Date created
  - Status badge
  - Actions:
    - View details (eye icon)
- Pagination
- Empty state message if no resumes

### 4. Resume Detail Page (`/history/<id>/`)
- Back button to history
- Resume information display:
  - Profile name
  - Company name
  - Job title
  - Job URL
  - Job description (read-only)
  - Initial resume text (read-only)
  - Tailored resume text (formatted display)
- Regenerate option (reprocess with current settings and download PDF again)

### 5. User Settings Page (`/settings/`)
- Tabs or sections:
  - **Account Information**
    - Username (editable)
    - Email (editable)
    - First name, Last name
    - Save button
  - **Change Password**
    - Current password
    - New password
    - Confirm new password
    - Update button
  - **AI Settings**
    - Custom prompt textarea with placeholder/example
    - Explanation of how it works
    - Reset to default button
    - Save button
  - **Account Statistics** (optional)
    - Total resumes created
    - Date joined
    - Last login

---

## Technical Implementation

### Django Apps Structure
```
project/
├── accounts/           # User authentication & profiles
│   ├── models.py      # User profile extension
│   ├── views.py       # Login, register, settings
│   ├── forms.py       # User forms
│   └── urls.py
├── resumes/           # Resume building & history
│   ├── models.py      # Resume model
│   ├── views.py       # Builder, history, detail
│   ├── forms.py       # Resume input form
│   ├── services.py    # OpenAI integration
│   ├── utils.py       # PDF generation (for building only)
│   └── urls.py
└── core/              # Main project settings
    ├── settings.py
    ├── urls.py
    └── wsgi.py
```

### Key Technologies
- **Backend**: Django 4.x+
- **Database**: PostgreSQL (or SQLite for development)
- **AI Integration**: OpenAI API (GPT-4 or GPT-3.5-turbo)
- **PDF Generation**: ReportLab or WeasyPrint (generated on-demand during resume building, not stored)
- **Frontend**: Django Templates + Bootstrap 5 (or Tailwind CSS)
- **Forms**: Django Forms with validation

### OpenAI Integration
```python
# pseudocode for resume tailoring
def tailor_resume(initial_resume, job_description, user_prompt):
    system_prompt = user_prompt or DEFAULT_PROMPT
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"Initial Resume:\n{initial_resume}\n\nJob Description:\n{job_description}\n\nPlease tailor this resume."}
    ]
    response = openai.ChatCompletion.create(
        model="gpt-4",
        messages=messages,
        temperature=0.7
    )
    return response.choices[0].message.content
```

### PDF Generation (During Resume Building Only)
```python
# pseudocode for PDF generation (on-demand, not stored)
def generate_pdf_download(tailored_resume_text, profile_name):
    pdf = create_pdf_document()
    pdf.add_header(profile_name)
    pdf.add_content(tailored_resume_text)
    # Return as HTTP response for immediate download, file not saved to disk
    response = HttpResponse(pdf.output(), content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="resume_{profile_name}.pdf"'
    return response
```

---

## Environment Variables
```
SECRET_KEY=django-secret-key
DEBUG=True
DATABASE_URL=postgresql://user:pass@localhost/dbname
OPENAI_API_KEY=sk-...
ALLOWED_HOSTS=localhost,127.0.0.1
```

---

## Security Considerations
- CSRF protection on all forms
- Rate limiting on OpenAI API calls
- Input validation and sanitization (especially for text inputs)
- User data isolation (users can only access their own resumes)
- Environment variables for sensitive data
- HTTPS in production

---

## Future Enhancements
- PDF download from history (regenerate PDF from stored text)
- Multiple resume templates
- Export to Word format
- Resume comparison feature
- Collaboration (share resumes with mentors)
- Analytics (track which resumes get interviews)
- Email notifications when resume is ready
- Batch processing multiple job applications
- Resume scoring/feedback
- Cover letter generation
- LinkedIn profile optimization
- Delete resume history entries