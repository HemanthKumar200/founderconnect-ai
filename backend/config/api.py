import os
import re
import smtplib
from email.message import EmailMessage
from datetime import date

import fitz
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.db.models import Q
from django.utils import timezone
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from profiles.models import UserProfile
from startups.models import Startup, Founder
from outreach.models import Outreach


def profile_for_session(request):
    profile_id = request.session.get('profile_id')
    if profile_id:
        try:
            return UserProfile.objects.get(id=profile_id)
        except UserProfile.DoesNotExist:
            pass
    profile = UserProfile.objects.create()
    request.session['profile_id'] = profile.id
    return profile


@api_view(['GET'])
def health(request):
    return Response({'status': 'ok', 'service': 'FounderConnect AI'})


@api_view(['GET', 'POST', 'DELETE'])
def profile_api(request):
    if request.method == 'DELETE':
        profile = profile_for_session(request)
        profile.delete()
        if 'profile_id' in request.session:
            del request.session['profile_id']
        return Response({'status':'deleted'})
    if request.method == 'GET':
        profile = profile_for_session(request)
    else:
        profile = profile_for_session(request)
        fields = ['name','email','education','college','graduation_year','skills','experience','projects','interests','preferred_roles','preferred_locations']
        for field in fields:
            if field in request.data:
                value = request.data[field]
                if isinstance(value, str) and field in ('skills','preferred_roles','preferred_locations'):
                    value = [x.strip() for x in value.split(',') if x.strip()]
                setattr(profile, field, value)
        profile.full_clean(exclude=['name','college','education','experience','projects','interests','graduation_year','skills','preferred_roles','preferred_locations'])
        profile.save()
    return Response(profile_data(profile))


def profile_data(profile):
    return {
        'id': profile.id, 'name': profile.name, 'email': profile.email, 'education': profile.education,
        'college': profile.college, 'graduation_year': profile.graduation_year, 'skills': profile.skills,
        'experience': profile.experience, 'projects': profile.projects, 'interests': profile.interests,
        'preferred_roles': profile.preferred_roles, 'preferred_locations': profile.preferred_locations,
        'updated_at': profile.updated_at,
    }


@api_view(['POST'])
def parse_resume(request):
    upload = request.FILES.get('resume')
    if not upload:
        return Response({'error': 'Resume file is required.'}, status=400)
    if upload.size > 3 * 1024 * 1024:
        return Response({'error': 'Resume must be 3 MB or smaller.'}, status=400)
    if not upload.name.lower().endswith('.pdf'):
        return Response({'error': 'Only PDF resumes are supported.'}, status=400)
    try:
        document = fitz.open(stream=upload.read(), filetype='pdf')
        text = '\n'.join(page.get_text() for page in document)
        document.close()
    except Exception:
        return Response({'error': 'The PDF could not be read. Please enter details manually.'}, status=400)
    if not text.strip():
        return Response({'error': 'No readable text was found in this PDF.'}, status=422)
    return Response({'extracted': extract_profile(text)})


def extract_profile(text):
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    name = lines[0][:200] if lines else ''
    emails = re.findall(r'[\w.+-]+@[\w-]+\.[\w.-]+', text)
    skill_terms = ['python','java','javascript','typescript','react','django','node','sql','postgresql','mysql','machine learning','ai','tensorflow','pytorch','aws','docker','kubernetes','data analysis','product management','marketing','sales','fintech','cybersecurity','robotics','flutter','golang','go','c++','html','css']
    found_skills = [term for term in skill_terms if re.search(r'\b' + re.escape(term) + r'\b', text, re.I)]
    locations = [loc for loc in ['Bengaluru','Bangalore','Mumbai','Delhi','Hyderabad','Chennai','Pune','Remote','India'] if re.search(r'\b'+re.escape(loc)+r'\b', text, re.I)]
    colleges = []
    for line in lines:
        if re.search(r'university|college|institute|iit|bits|iiit', line, re.I):
            colleges.append(line)
    year_matches = re.findall(r'20(?:1[8-9]|2[0-9])', text)
    return {
        'name': name, 'email': emails[0] if emails else '', 'education': '',
        'college': colleges[0][:200] if colleges else '', 'graduation_year': year_matches[-1] if year_matches else '',
        'skills': found_skills, 'experience': '', 'projects': '', 'interests': '',
        'preferred_roles': [], 'preferred_locations': locations,
    }


@api_view(['GET'])
def startups_api(request):
    qs = Startup.objects.all().prefetch_related('founders')
    search = request.GET.get('search','').strip()
    industry = request.GET.get('industry','').strip()
    location = request.GET.get('location','').strip()
    if search:
        qs = qs.filter(Q(name__icontains=search) | Q(description__icontains=search) | Q(industry__icontains=search))
    if industry:
        qs = qs.filter(industry__icontains=industry)
    if location:
        qs = qs.filter(headquarters__icontains=location)
    return Response([startup_data(s) for s in qs])


def startup_data(startup):
    return {'id': startup.id, 'name': startup.name, 'slug': startup.slug, 'website': startup.website,
            'industry': startup.industry, 'headquarters': startup.headquarters, 'description': startup.description,
            'technologies': startup.technologies, 'source_url': startup.source_url,
            'source_checked_at': startup.source_checked_at, 'founder_count': startup.founders.count(),
            'founders': [{'id': f.id, 'name': f.name, 'designation': f.designation} for f in startup.founders.all()]}


@api_view(['GET'])
def startup_detail(request, pk):
    try:
        return Response(startup_data(Startup.objects.prefetch_related('founders').get(pk=pk)))
    except Startup.DoesNotExist:
        return Response({'error':'Startup not found.'}, status=404)


@api_view(['GET'])
def founders_api(request):
    founders = Founder.objects.select_related('startup').all()
    search = request.GET.get('search','').strip()
    if search:
        founders = founders.filter(Q(name__icontains=search) | Q(startup__name__icontains=search))
    return Response([founder_data(f) for f in founders])


def founder_data(founder):
    return {'id': founder.id, 'name': founder.name, 'designation': founder.designation,
            'biography': founder.biography, 'professional_profile_url': founder.professional_profile_url,
            'professional_email': founder.professional_email, 'email_source': founder.email_source,
            'email_verification_status': founder.email_verification_status, 'source_url': founder.source_url,
            'source_checked_at': founder.source_checked_at, 'startup': {
                'id': founder.startup.id, 'name': founder.startup.name, 'slug': founder.startup.slug,
                'website': founder.startup.website, 'industry': founder.startup.industry,
                'headquarters': founder.startup.headquarters, 'description': founder.startup.description,
                'technologies': founder.startup.technologies, 'source_url': founder.startup.source_url,
                'source_checked_at': founder.startup.source_checked_at,
            }}


@api_view(['GET'])
def founder_detail(request, pk):
    try:
        return Response(founder_data(Founder.objects.select_related('startup').get(pk=pk)))
    except Founder.DoesNotExist:
        return Response({'error':'Founder not found.'}, status=404)


def tokens(value):
    if isinstance(value, list):
        value = ' '.join(str(v) for v in value)
    return set(re.findall(r'[a-z0-9+#.]+', str(value).lower()))


@api_view(['POST'])
def recommendations(request):
    profile = profile_for_session(request)
    profile_terms = tokens(profile.skills) | tokens(profile.projects) | tokens(profile.experience) | tokens(profile.interests)
    role_terms = tokens(profile.preferred_roles)
    location_terms = tokens(profile.preferred_locations)
    scored = []
    for founder in Founder.objects.select_related('startup').all():
        startup = founder.startup
        text = ' '.join([startup.industry, startup.description, ' '.join(startup.technologies), startup.headquarters])
        text_terms = tokens(text)
        skill_overlap = tokens(profile.skills) & text_terms
        skill_score = len(skill_overlap) / max(len(tokens(profile.skills)), 1)
        industry_score = 1 if any(t in text_terms for t in tokens(profile.interests)) else 0
        role_score = 1 if role_terms and role_terms & text_terms else 0
        experience_score = len(profile_terms & text_terms) / max(len(profile_terms), 1)
        location_score = 1 if location_terms and (tokens(startup.headquarters) & location_terms) else 0
        score = round((skill_score * 40 + industry_score * 25 + role_score * 20 + experience_score * 10 + location_score * 5), 1)
        score = max(0, min(100, round(score * 100 / 40 if score <= 40 else score, 1)))
        reasons = []
        if skill_overlap: reasons.append('Matching skills: ' + ', '.join(sorted(skill_overlap)[:5]))
        if industry_score: reasons.append('Relevant industry and interests')
        if role_score: reasons.append('Relevant preferred role')
        if experience_score: reasons.append('Some projects or experience relate to the company domain')
        if location_score: reasons.append('Matches a preferred location')
        if not reasons: reasons.append('General alignment based on the startup domain')
        item = founder_data(founder)
        item.update({'match_score': score, 'matching_skills': sorted(skill_overlap), 'relevant_experience': profile.experience[:180] if profile.experience else '', 'why_recommended': ' '.join(reasons)})
        scored.append(item)
    scored.sort(key=lambda x: x['match_score'], reverse=True)
    return Response(scored)


@api_view(['POST'])
def generate_email(request):
    profile = profile_for_session(request)
    founder_id = request.data.get('founder_id')
    try:
        founder = Founder.objects.select_related('startup').get(id=founder_id)
    except Founder.DoesNotExist:
        return Response({'error':'Founder not found.'}, status=404)
    tone = request.data.get('tone', 'Professional')
    purpose = request.data.get('purpose', 'Internship opportunity')
    skills = ', '.join(profile.skills[:5]) if profile.skills else 'my technical and professional interests'
    company = founder.startup.name
    industry = founder.startup.industry
    name = profile.name or 'Hello'
    greeting = f'Dear {founder.name},'
    opening = f'I am reaching out regarding an {purpose.lower()} at {company}.'
    if tone == 'Concise':
        opening = f'I am interested in an {purpose.lower()} at {company}.'
    body = (
        f"{opening}\n\n"
        f"I am {name if name != 'Hello' else 'a student or early-career professional'} with a background in {skills}. "
        f"I am particularly interested in {industry.lower()} and {company}'s work in {founder.startup.description.split('.')[0].lower() if founder.startup.description else 'its field'}.\n\n"
        f"My experience and projects include {profile.projects or 'work relevant to this domain'}; "
        f"{'my preferred role is ' + ', '.join(profile.preferred_roles) + '.' if profile.preferred_roles else 'I would welcome the chance to contribute to a strong technical team.'}\n\n"
        f"Would you be open to a brief conversation about suitable opportunities or ways I could contribute? "
        f"I would be glad to share my resume or discuss a relevant project.\n\n"
        f"Regards,\n{name or 'Candidate'}\n{profile.email}"
    )
    subject = f"{purpose}: Interest in {company}"
    return Response({'subject': subject, 'email_body': body, 'evidence': {
        'skills': profile.skills, 'projects': profile.projects, 'industry': industry,
        'company': company, 'founder_source': founder.source_url
    }})


@api_view(['POST'])
def test_send(request):
    recipient = request.data.get('recipient')
    subject = request.data.get('subject', 'FounderConnect AI test')
    body = request.data.get('email_body', '')
    configured_recipient = os.getenv('TEST_RECIPIENT_EMAIL')
    smtp_host = os.getenv('SMTP_HOST')
    smtp_user = os.getenv('SMTP_USER')
    smtp_password = os.getenv('SMTP_PASSWORD')
    if not recipient:
        return Response({'error':'A test recipient is required.'}, status=400)
    try:
        validate_email(recipient)
    except ValidationError:
        return Response({'error':'Invalid test recipient email.'}, status=400)
    if configured_recipient and recipient.lower() != configured_recipient.lower():
        return Response({'error':'Sending is restricted to the configured TEST_RECIPIENT_EMAIL.'}, status=403)
    if not configured_recipient:
        return Response({'status':'preview_only', 'delivered':False, 'message':'SMTP/test recipient is not configured. This is a preview, not a sent email.'})
    if not all([smtp_host, smtp_user, smtp_password]):
        return Response({'status':'preview_only', 'delivered':False, 'message':'SMTP credentials are missing. This is a preview, not a sent email.'})
    try:
        message = EmailMessage()
        message['Subject'] = '[TEST] ' + subject
        message['From'] = smtp_user
        message['To'] = recipient
        message.set_content(body)
        port = int(os.getenv('SMTP_PORT', '587'))
        with smtplib.SMTP(smtp_host, port, timeout=15) as server:
            server.starttls()
            server.login(smtp_user, smtp_password)
            server.send_message(message)
        return Response({'status':'sent', 'delivered':True, 'message':'Test email sent successfully.'})
    except Exception as exc:
        return Response({'status':'failed', 'delivered':False, 'message':f'Test email failed: {type(exc).__name__}'}, status=502)


@api_view(['GET','POST'])
def outreach_api(request):
    profile = profile_for_session(request)
    if request.method == 'GET':
        qs = Outreach.objects.filter(profile=profile).select_related('founder','founder__startup').order_by('-updated_at')
        status_filter = request.GET.get('status')
        search = request.GET.get('search')
        if status_filter:
            qs = qs.filter(status=status_filter)
        if search:
            qs = qs.filter(Q(founder__name__icontains=search) | Q(founder__startup__name__icontains=search) | Q(subject__icontains=search))
        return Response([outreach_data(o) for o in qs])
    founder_id = request.data.get('founder_id')
    try:
        founder = Founder.objects.select_related('startup').get(id=founder_id)
    except Founder.DoesNotExist:
        return Response({'error':'Founder not found.'}, status=404)
    subject = request.data.get('subject','')
    body = request.data.get('email_body','')
    if not subject or not body:
        return Response({'error':'Subject and email body are required.'}, status=400)
    outreach = Outreach.objects.create(profile=profile, founder=founder, subject=subject,
                                       email_body=body, match_score=request.data.get('match_score',0),
                                       status=request.data.get('status','Draft'),
                                       test_recipient=request.data.get('test_recipient',''))
    return Response(outreach_data(outreach), status=201)


def outreach_data(outreach):
    return {'id':outreach.id,'founder_id':outreach.founder.id,'founder':outreach.founder.name,
            'startup':outreach.founder.startup.name,'subject':outreach.subject,'email_body':outreach.email_body,
            'status':outreach.status,'match_score':outreach.match_score,'test_recipient':outreach.test_recipient,
            'sent_at':outreach.sent_at,'created_at':outreach.created_at,'updated_at':outreach.updated_at}


@api_view(['PATCH','DELETE'])
def outreach_detail(request, pk):
    profile = profile_for_session(request)
    try:
        outreach = Outreach.objects.get(pk=pk, profile=profile)
    except Outreach.DoesNotExist:
        return Response({'error':'Outreach not found.'}, status=404)
    if request.method == 'DELETE':
        outreach.status = 'Archived'
        outreach.save(update_fields=['status','updated_at'])
        return Response({'status':'Archived'})
    for field in ('subject','email_body','status','test_recipient'):
        if field in request.data:
            setattr(outreach, field, request.data[field])
    outreach.save()
    return Response(outreach_data(outreach))


@api_view(['GET'])
def dashboard(request):
    profile = profile_for_session(request)
    outreach = Outreach.objects.filter(profile=profile)
    profile_fields = [profile.name, profile.email, profile.education, profile.college, profile.skills,
                      profile.projects, profile.preferred_roles]
    completion = round(sum(1 for v in profile_fields if v) / len(profile_fields) * 100)
    return Response({
        'total_startups': Startup.objects.count(),
        'recommended_founders': Founder.objects.count(),
        'saved_drafts': outreach.exclude(status='Archived').count(),
        'outreach_activity': outreach.exclude(status='Draft').count(),
        'profile_completion': completion,
        'recent_activity': [outreach_data(o) for o in outreach.select_related('founder','founder__startup').order_by('-updated_at')[:5]],
    })
