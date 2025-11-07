from django.contrib import admin
from django.urls import path
from django.shortcuts import redirect
from django.utils.html import format_html
from .models import MyData, StudentInfo, DesiredSpecialty, ApplicationDocuments


@admin.register(MyData)
class MyDataAdmin(admin.ModelAdmin):
    list_display = ('first_name', 'second_name', 'cart_nationale', 'status', 'accept_reject_links')
    list_filter = ('status',)
    search_fields = ('first_name', 'second_name', 'cart_nationale')

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('<int:student_id>/approve/', self.admin_site.admin_view(self.approve_student), name='mydata-approve'),
            path('<int:student_id>/reject/', self.admin_site.admin_view(self.reject_student), name='mydata-reject'),
        ]
        return custom_urls + urls

    def approve_student(self, request, student_id):
        student = MyData.objects.get(pk=student_id)
        student.status = 'approved'
        student.save()
        self.message_user(request, f"تم قبول الطالب {student.first_name} {student.second_name}")
        return redirect('..')

    def reject_student(self, request, student_id):
        student = MyData.objects.get(pk=student_id)
        student.status = 'rejected'
        student.save()
        self.message_user(request, f"تم رفض الطالب {student.first_name} {student.second_name}")
        return redirect('..')

    def accept_reject_links(self, obj):
        return format_html(
            '<a class="button" style="color:green;" href="{}/approve/">قبول</a>&nbsp;'
            '<a class="button" style="color:red;" href="{}/reject/">رفض</a>',
            obj.pk,
            obj.pk,
        )
    accept_reject_links.short_description = 'الإجراءات'


@admin.register(StudentInfo)
class StudentInfoAdmin(admin.ModelAdmin):
    list_display = ('student', 'chaaeba', 'maslak', 'sana')
    search_fields = ('student__first_name', 'student__second_name', 'student__cart_nationale')
    list_filter = ('chaaeba', 'maslak', 'sana')


@admin.register(DesiredSpecialty)
class DesiredSpecialtyAdmin(admin.ModelAdmin):
    list_display = ('student', 'specialty')
    search_fields = ('student__first_name', 'student__second_name', 'student__cart_nationale')
    list_filter = ('specialty',)


@admin.register(ApplicationDocuments)
class ApplicationDocumentsAdmin(admin.ModelAdmin):
    list_display = (
        'student', 'uploaded_at',
        'request_letter_link',
        'baccalaureate_copy_link',
        'bac_grades_copy_link',
        'acceptance_certificate_link',
        'national_card_copy_link',
        'guardian_card_copy_link'
    )
    search_fields = (
        'student__first_name',
        'student__second_name',
        'student__cart_nationale',
    )
    def file_link(self, file):
        if file:
            return format_html("<a href='{}' target='_blank'>عرض الملف</a>", file.url)
        return "لا يوجد"

    def request_letter_link(self, obj):
        return self.file_link(obj.request_letter)
    request_letter_link.short_description = "طلب خطي"

    def baccalaureate_copy_link(self, obj):
        return self.file_link(obj.baccalaureate_copy)
    baccalaureate_copy_link.short_description = "نسخة البكالوريا"

    def bac_grades_copy_link(self, obj):
        return self.file_link(obj.bac_grades_copy)
    bac_grades_copy_link.short_description = "بيان نقط البكالوريا"

    def acceptance_certificate_link(self, obj):
        return self.file_link(obj.acceptance_certificate)
    acceptance_certificate_link.short_description = "شهادة القبول"

    def national_card_copy_link(self, obj):
        return self.file_link(obj.national_card_copy)
    national_card_copy_link.short_description = "نسخة البطاقة الوطنية"

    def guardian_card_copy_link(self, obj):
        return self.file_link(obj.guardian_card_copy)
    guardian_card_copy_link.short_description = "بطاقة ولي الأمر"
