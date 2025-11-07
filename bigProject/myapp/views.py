from decimal import Decimal
from django.shortcuts import render, redirect
from django.views import View
from django.contrib import messages
from django.urls import reverse
from django.http import JsonResponse
from .models import MyData, StudentInfo, DesiredSpecialty, ApplicationDocuments
from .forms import MyDataForm, StudentInfoForm, DesiredSpecialtyForm, ApplicationDocumentsForm
from django.shortcuts import render, redirect
from django.db import models 
from datetime import datetime

current_year = datetime.now().year

def check_status(request):
    """Render the initial status check form"""
    return render(request, 'check_status.html')

def check_result(request):
    """Handle the status check submission and show results"""
    if request.method == 'POST':
        code = request.POST.get('code', '').strip()
        
        try:
            # Check both code and national ID
            student = MyData.objects.get(
                models.Q(code=code) | models.Q(cart_nationale=code)
            )
            return render(request, 'check_result.html', {
                'found': True,
                'student': student,
                'status': student.status
            })
        except MyData.DoesNotExist:
            return render(request, 'check_result.html', {
                'found': False,
                'searched_code': code  # Pass back the searched code
            })
    
    # If not POST, redirect to check status page
    return redirect('applications:check_status')



def convert_decimals(obj):
    """Convert Decimal objects to floats for JSON serialization"""
    if isinstance(obj, dict):
        return {k: convert_decimals(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [convert_decimals(i) for i in obj]
    elif isinstance(obj, Decimal):
        return float(obj)
    else:
        return obj

class MultiStepFormView(View):
    forms = [MyDataForm, StudentInfoForm, DesiredSpecialtyForm, ApplicationDocumentsForm]
    template_name = "reviews.html"

    def get(self, request):
        step = int(request.GET.get('step', 0))

        # Check if previous steps are completed
        for i in range(step):
            if f"step_{i}_data" not in request.session:
                return redirect('/')

        session_data = request.session.get(f"step_{step}_data", {})
        if step == 0:
            session_data.setdefault('status', 'pending')

        form = self.forms[step](initial=session_data)
        progress = int(((step + 1) / len(self.forms)) * 100)
        years = list(range(2015, 2025))

        return render(request, self.template_name, {
            "form": form,
            "step": step,
            "progress": progress,
            "student_id": request.session.get("student_id"),
            "years": years
        })
    def post(self, request):
        step = int(request.POST.get('step', 0))
        form_class = self.forms[step]
        form = form_class(request.POST, request.FILES) if step == 3 else form_class(request.POST)

        if form.is_valid():
            data = convert_decimals(form.cleaned_data)

            if step == 0 and 'status' not in data:
                data['status'] = 'pending'

            request.session[f"step_{step}_data"] = data

            # Save to DB at the final step
            if step == 3:
                try:
                    my_data = request.session.get("step_0_data", {})
                    student_info = request.session.get("step_1_data", {})
                    desired_specialty = request.session.get("step_2_data", {})
                    application_docs = request.session.get("step_3_data", {})

                    student, _ = MyData.objects.update_or_create(
                        cart_nationale=my_data['cart_nationale'],
                        defaults=my_data
                    )
                    registration_code = student.code
                    student_id = my_data['cart_nationale']

                    # Save related models
                    StudentInfo.objects.update_or_create(student=student, defaults=student_info)
                    DesiredSpecialty.objects.update_or_create(student=student, defaults=desired_specialty)
                    ApplicationDocuments.objects.update_or_create(student=student, defaults=application_docs)

                    # Clear session data
                    for i in range(4):
                        request.session.pop(f"step_{i}_data", None)

                    return redirect(
                        'applications:thank_you',
                        student_id=student_id,
                        registration_code=registration_code
                    )
                except Exception as e:
                    print(f"Error in form submission: {e}")
                    messages.error(request, "Error saving your application. Please try again.")
                    return redirect('applications:home')
            
            # If not final step, go to next step
            return redirect(f"{request.path}?step={step + 1}")

        # Form invalid – re-render with errors
        progress = int(((step + 1) / len(self.forms)) * 100)
        years = list(range(2015, 2025))
        return render(request, self.template_name, {
            "form": form,
            "step": step,
            "progress": progress,
            "student_id": request.session.get("student_id"),
            "years": years
        })

    def _is_ajax(self, request):
        return request.headers.get('x-requested-with') == 'XMLHttpRequest'


def thank_you(request, student_id, registration_code):
    try:
        student = MyData.objects.get(cart_nationale=student_id)
        return render(request, "success.html", {
            "student": student,
            "registration_code": registration_code,
        })
    except MyData.DoesNotExist:
        messages.error(request, "Application not found.")
        return redirect('applications:home')
    
def home(request):
    return render(request,"ind.html", {
        'this_year':current_year,
    })

