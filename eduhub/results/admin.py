from django.contrib import admin
from django.urls import path
from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import HttpResponseRedirect
from .models import Student, Result
from .utils import import_excel_data, import_marks_data

class ResultInline(admin.StackedInline):
    model = Result
    can_delete = False
    verbose_name_plural = 'Result Information'
    readonly_fields = (
        'first_language_paper_1_grade', 'first_language_paper_2_grade',
        'english_grade', 'hindi_gk_grade', 'social_science_grade',
        'physics_grade', 'chemistry_grade', 'biology_grade',
        'mathematics_grade', 'information_technology_grade',
        'overall_result'
    )

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('name', 'register_number', 'centre_of_examination', 'medium')
    search_fields = ('name', 'register_number')
    inlines = [ResultInline]
    change_list_template = "admin/results/student_changelist.html"

    def get_urls(self):
        urls = super().get_urls()
        my_urls = [
            path('import-students/', self.admin_site.admin_view(self.import_students), name='import_students'),
            path('import-marks/', self.admin_site.admin_view(self.import_marks), name='import_marks'),
        ]
        return my_urls + urls

    def import_students(self, request):
        if request.method == "POST":
            excel_file = request.FILES.get("excel_file")
            if not excel_file:
                self.message_user(request, "Please upload an Excel file.", messages.ERROR)
                return redirect("..")
            
            # Save temporary file
            from django.core.files.storage import default_storage
            from django.core.files.base import ContentFile
            import os
            
            path = default_storage.save('tmp/students.xlsx', ContentFile(excel_file.read()))
            tmp_file = os.path.join(default_storage.location, path)
            
            success, message = import_excel_data(tmp_file)
            
            # Cleanup
            if os.path.exists(tmp_file):
                os.remove(tmp_file)
            
            if success:
                self.message_user(request, message, messages.SUCCESS)
            else:
                self.message_user(request, message, messages.ERROR)
            return redirect("..")
        
        return render(request, "admin/excel_upload.html", {"title": "Import Students"})

    def import_marks(self, request):
        if request.method == "POST":
            excel_file = request.FILES.get("excel_file")
            if not excel_file:
                self.message_user(request, "Please upload an Excel file.", messages.ERROR)
                return redirect("..")
            
            # Save temporary file
            from django.core.files.storage import default_storage
            from django.core.files.base import ContentFile
            import os
            
            path = default_storage.save('tmp/marks.xlsx', ContentFile(excel_file.read()))
            tmp_file = os.path.join(default_storage.location, path)
            
            success, message = import_marks_data(tmp_file)
            
            # Cleanup
            if os.path.exists(tmp_file):
                os.remove(tmp_file)
            
            if success:
                self.message_user(request, message, messages.SUCCESS)
            else:
                self.message_user(request, message, messages.ERROR)
            return redirect("..")
        
        return render(request, "admin/excel_upload.html", {"title": "Import Marks"})

@admin.register(Result)
class ResultAdmin(admin.ModelAdmin):
    list_display = ('student', 'overall_result')
    readonly_fields = (
        'first_language_paper_1_grade', 'first_language_paper_2_grade',
        'english_grade', 'hindi_gk_grade', 'social_science_grade',
        'physics_grade', 'chemistry_grade', 'biology_grade',
        'mathematics_grade', 'information_technology_grade',
        'overall_result'
    )
