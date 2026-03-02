from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Student, Result

def login_view(request):
    if request.method == 'POST':
        register_number = request.POST.get('register_number')
        dob_str = request.POST.get('dob')
        
        try:
            from datetime import datetime
            dob = datetime.strptime(dob_str, '%d/%m/%Y').date()
            student = Student.objects.get(register_number=register_number, dob=dob)
            request.session['student_id'] = student.id
            return redirect('results:result_detail')
        except (ValueError, Student.DoesNotExist):
            messages.error(request, "Invalid Register Number or Date of Birth.")
            
    return render(request, 'results/login.html')

def result_detail_view(request):
    student_id = request.session.get('student_id')
    if not student_id:
        return redirect('results:login')
        
    student = get_object_or_404(Student, id=student_id)
    result = getattr(student, 'result', None)
    
    return render(request, 'results/result_detail.html', {
        'student': student,
        'result': result
    })

def logout_view(request):
    if 'student_id' in request.session:
        del request.session['student_id']
    return redirect('results:login')
