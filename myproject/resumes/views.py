from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from .models import Resume
from .forms import ResumeBuilderForm, ResumeSearchForm
from .services import ResumeAIService
from .utils import PDFGenerator
import markdown
import html


@login_required
def dashboard(request):
    """
    Main dashboard view - Resume builder page
    """
    if request.method == 'POST':
        form = ResumeBuilderForm(request.POST)
        if form.is_valid():
            # Create resume instance but don't save yet
            resume = form.save(commit=False)
            resume.user = request.user
            resume.status = 'pending'
            resume.job_title = 'Position'  # Default value since we removed the input
            resume.save()
            
            try:
                # Use AI service to tailor resume
                ai_service = ResumeAIService()
                tailored_text = ai_service.tailor_resume(
                    initial_resume=resume.initial_resume_text,
                    job_description=resume.job_description
                )
                
                # Update resume with tailored content
                resume.tailored_resume_text = tailored_text
                resume.status = 'completed'
                resume.save()
                
                # Generate and return PDF directly
                return PDFGenerator.generate_resume_pdf(
                    profile_name=resume.profile_name,
                    company_name=resume.target_company,
                    job_title=resume.job_title or 'Position',
                    tailored_resume_text=resume.tailored_resume_text
                )
                
            except Exception as e:
                # Mark resume as failed and save error
                resume.status = 'failed'
                resume.error_message = str(e)
                resume.save()
                messages.error(request, f'Failed to generate resume: {str(e)}')
                return redirect('dashboard')
    else:
        # GET request: show the form with pre-loaded data from user profile
        initial_data = {}
        
        # Load default name from user profile, fallback to 'Matthew'
        if hasattr(request.user, 'profile') and request.user.profile.default_name:
            initial_data['profile_name'] = request.user.profile.default_name
        else:
            initial_data['profile_name'] = 'Matthew'  # Fallback default
        
        # Load default base resume from user profile only
        if hasattr(request.user, 'profile') and request.user.profile.default_base_resume:
            initial_data['initial_resume_text'] = request.user.profile.default_base_resume
        
        form = ResumeBuilderForm(initial=initial_data)
    
    # Get recent resumes for display
    recent_resumes = Resume.objects.filter(user=request.user)[:5]
    
    context = {
        'form': form,
        'recent_resumes': recent_resumes,
    }
    
    return render(request, 'resumes/dashboard.html', context)


@login_required
def resume_history(request):
    """
    Resume history list view with search and filtering
    """
    # Get all user's resumes
    resumes = Resume.objects.filter(user=request.user)
    
    # Handle search and filtering
    search_form = ResumeSearchForm(request.GET)
    if search_form.is_valid():
        search_query = search_form.cleaned_data.get('search')
        status_filter = search_form.cleaned_data.get('status')
        
        if search_query:
            resumes = resumes.filter(
                Q(target_company__icontains=search_query) |
                Q(job_title__icontains=search_query) |
                Q(profile_name__icontains=search_query)
            )
        
        if status_filter:
            resumes = resumes.filter(status=status_filter)
    
    # Pagination
    paginator = Paginator(resumes, 10)  # 10 resumes per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_form': search_form,
        'total_count': resumes.count(),
    }
    
    return render(request, 'resumes/history.html', context)


@login_required
def resume_detail(request, pk):
    """
    Resume detail view - Shows full resume information
    """
    resume = get_object_or_404(Resume, pk=pk, user=request.user)
    
    # Handle PDF download (no regeneration)
    if request.method == 'POST' and 'download' in request.POST:
        if resume.status == 'completed' and resume.tailored_resume_text:
            return PDFGenerator.generate_resume_pdf(
                profile_name=resume.profile_name,
                company_name=resume.target_company,
                job_title=resume.job_title or 'Position',
                tailored_resume_text=resume.tailored_resume_text
            )
        else:
            messages.error(request, 'Resume is not ready for download.')
    
    # Handle regeneration (calls OpenAI again)
    if request.method == 'POST' and 'regenerate' in request.POST:
        try:
            # Use AI service to re-tailor resume
            ai_service = ResumeAIService()
            tailored_text = ai_service.tailor_resume(
                initial_resume=resume.initial_resume_text,
                job_description=resume.job_description
            )
            
            # Update resume
            resume.tailored_resume_text = tailored_text
            resume.status = 'completed'
            resume.error_message = None
            resume.save()
            
            messages.success(request, 'Resume regenerated successfully! PDF download will start automatically.')
            
            # Generate and return PDF
            return PDFGenerator.generate_resume_pdf(
                profile_name=resume.profile_name,
                company_name=resume.target_company,
                job_title=resume.job_title or 'Position',
                tailored_resume_text=resume.tailored_resume_text
            )
            
        except Exception as e:
            resume.status = 'failed'
            resume.error_message = str(e)
            resume.save()
            messages.error(request, f'Failed to regenerate resume: {str(e)}')
    
    # Handle question answering
    if request.method == 'POST' and ('generate_answer' in request.POST or 
                                     (request.POST.get('form_type') == 'question_form' and 
                                      'clear_answer' not in request.POST)):
        question = request.POST.get('question', '').strip()
        
        if question and resume.status == 'completed' and resume.tailored_resume_text:
            try:
                ai_service = ResumeAIService()
                generated_answer = ai_service.generate_question_answer(
                    job_description=resume.job_description,
                    tailored_resume=resume.tailored_resume_text,
                    question=question
                )
                
                # Store the question and answer in session
                request.session[f'question_answer_{resume.id}'] = {
                    'question': question,
                    'answer': generated_answer
                }
                messages.success(request, 'Answer generated successfully!')
                return redirect('resume_detail', pk=resume.id)
                
            except Exception as e:
                messages.error(request, f'Failed to generate answer: {str(e)}')
        else:
            if not question:
                messages.error(request, 'Please enter a question.')
            else:
                messages.error(request, 'Resume must be completed before generating answers.')
    
    # Handle clearing question and answer
    if request.method == 'POST' and 'clear_answer' in request.POST:
        session_key = f'question_answer_{resume.id}'
        if session_key in request.session:
            del request.session[session_key]
        messages.info(request, 'Question and answer cleared.')
        return redirect('resume_detail', pk=resume.id)
    
    # Handle cover letter generation
    if request.method == 'POST' and ('generate_cover_letter' in request.POST or 
                                     request.POST.get('form_type') == 'cover_letter_form'):
        if resume.status == 'completed' and resume.tailored_resume_text:
            try:
                ai_service = ResumeAIService()
                cover_letter_text = ai_service.generate_cover_letter(
                    job_description=resume.job_description,
                    tailored_resume=resume.tailored_resume_text,
                    company_name=resume.target_company
                )
                
                # Generate and return text file directly
                return PDFGenerator.generate_cover_letter_txt(
                    profile_name=resume.profile_name,
                    company_name=resume.target_company,
                    cover_letter_text=cover_letter_text
                )
                
            except Exception as e:
                messages.error(request, f'Failed to generate cover letter: {str(e)}')
        else:
            messages.error(request, 'Resume must be completed before generating cover letter.')
    
    # Get stored question and answer from session
    session_key = f'question_answer_{resume.id}'
    question_answer_data = request.session.get(session_key)
    question_answer = question_answer_data['answer'] if question_answer_data else None
    stored_question = question_answer_data['question'] if question_answer_data else None
    
    # Convert markdown text to HTML for display
    job_description_html = None
    initial_resume_html = None
    tailored_resume_html = None
    
    if resume.job_description:
        # Unescape HTML entities and convert markdown to HTML
        job_description_html = markdown.markdown(
            html.unescape(resume.job_description),
            extensions=['nl2br', 'fenced_code']
        )
    
    if resume.initial_resume_text:
        initial_resume_html = markdown.markdown(
            html.unescape(resume.initial_resume_text),
            extensions=['nl2br', 'fenced_code']
        )
    
    if resume.tailored_resume_text:
        tailored_resume_html = markdown.markdown(
            html.unescape(resume.tailored_resume_text),
            extensions=['nl2br', 'fenced_code']
        )
    
    # Convert question answer to HTML if it exists
    question_answer_html = None
    if question_answer:
        question_answer_html = markdown.markdown(
            html.unescape(question_answer),
            extensions=['nl2br', 'fenced_code']
        )
    
    context = {
        'resume': resume,
        'job_description_html': job_description_html,
        'initial_resume_html': initial_resume_html,
        'tailored_resume_html': tailored_resume_html,
        'question_answer_html': question_answer_html,
        'stored_question': stored_question,
    }
    
    return render(request, 'resumes/detail.html', context)
