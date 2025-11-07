import re
from django.db import models
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator, MinValueValidator, MaxValueValidator, EmailValidator, RegexValidator
from django.utils.translation import gettext_lazy as _
from datetime import datetime
import uuid
current_year = datetime.now().year

def validate_no_numbers(value):
    if any(char.isdigit() for char in value):
        raise ValidationError(_('لا يمكن أن يحتوي الاسم  على أرقام'))
    

def validate_two_decimal_places(value):
    value_str = f"{value}"
    # Match integers with exactly two decimals, e.g. 12.00, 12.03
    if not re.match(r'^\d+\.\d{2}$', value_str):
        raise ValidationError(
            _('يجب إدخال رقم مع منزلتين عشريتين، مثل 12.00 أو 12.03'),
            params={'value': value},
        )
    
# --- Helper: Validate file size ---
def validate_file_size(value):
    limit = 5 * 1024 * 1024  # 5MB
    if value.size > limit:
        raise ValidationError(_('حجم الملف كبير جدًا. الحد الأقصى هو 5 ميغابايت.'))

# --- MyData Model ---
class MyData(models.Model):
    STATUS_CHOICES = [
        ('pending', 'في الانتظار'),
        ('approved', 'مقبول'),
        ('rejected', 'مرفوض'),
    ]
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    first_name = models.CharField(
        max_length=50,
        blank=False,
        validators=[validate_no_numbers],
        error_messages={'blank': _('الاسم الشخصي مطلوب'), 'max_length': _('الاسم الشخصي طويل جدًا')}
    )
    second_name = models.CharField(
        max_length=50,
        blank=False,
        validators=[validate_no_numbers],
        error_messages={'blank': _('الاسم العائلي مطلوب'), 'max_length': _('الاسم العائلي طويل جدًا')}
    )
    number_phone = models.CharField(
    max_length=10,
    validators=[
        RegexValidator(
            regex=r'^\d{10}$',
            message=_('الرجاء إدخال رقم هاتف صالح مكون من 10 أرقام')
        )
    ],
    error_messages={'blank': _('رقم الهاتف مطلوب')}
)


    adresse = models.CharField(
        max_length=50,
        error_messages={'blank': _('العنوان مطلوب'), 'max_length': _('العنوان طويل جدًا')}
    )
    
    cart_nationale = models.CharField(
    max_length=8,  
    unique=True,
    validators=[
        RegexValidator(
            regex=r'^[A-Za-z]{1,2}\d{1,5}$',
            message=_('رقم البطاقة الوطنية يجب أن يحتوي على حرف أو حرفين متبوعين بـ 5 أو 6 أرقام')
        )
    ],
    error_messages={
        'unique': _('رقم البطاقة الوطنية مستخدم بالفعل'),
        'blank': _('رقم البطاقة الوطنية مطلوب')
    }
)
   
    email = models.EmailField(
        max_length=254,
        unique=True,
        validators=[EmailValidator(message=_('الرجاء إدخال بريد إلكتروني صالح'))],
        error_messages={'unique': _('هذا البريد الإلكتروني مستخدم بالفعل')}

    )
  

    code = models.CharField(max_length=10, unique=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.code:
            self.code = uuid.uuid4().hex[:10].upper()
        super().save(*args, **kwargs)



    def __str__(self):
        return f"{self.first_name} {self.second_name}"

    class Meta:
        verbose_name = "معلومات الطالب"
        ordering = ['first_name']

# --- StudentInfo Model ---
class StudentInfo(models.Model):
    CHAAEBA_CHOICES = [
        ('علوم رياضية', 'علوم رياضية'),
        ('علوم تجريبية', 'علوم تجريبية'),
        ('علوم اقتصادية', 'علوم اقتصادية'),
        ('آداب وعلوم إنسانية', 'آداب وعلوم إنسانية'),
        ('فنون تطبيقية', 'فنون تطبيقية'),
        ('علوم وتقنيات كهربائية', 'علوم وتقنيات كهربائية'),
        ('علوم وتقنيات ميكانيكية', 'علوم وتقنيات ميكانيكية'),
    ]

    MASLAK_CHOICES = [
        ('مسلك العلوم الرياضية أ', 'مسلك العلوم الرياضية أ'),
        ('مسلك العلوم الرياضية ب', 'مسلك العلوم الرياضية ب'),
        ('مسلك العلوم الفيزيائية', 'مسلك العلوم الفيزيائية'),
        ('مسلك علوم الحياة والأرض', 'مسلك علوم الحياة والأرض'),
        ('مسلك العلوم الزراعية', 'مسلك العلوم الزراعية'),
        ('مسلك العلوم الاقتصادية', 'مسلك العلوم الاقتصادية'),
        ('مسلك تقنيات المحاسبة', 'مسلك تقنيات المحاسبة'),
        ('مسلك الآداب', 'مسلك الآداب'),
        ('مسلك العلوم الإنسانية', 'مسلك العلوم الإنسانية'),
        ('مسلك الفنون التطبيقية', 'مسلك الفنون التطبيقية'),
        ('مسلك العلوم والتقنيات الكهربائية', 'مسلك العلوم والتقنيات الكهربائية'),
        ('مسلك العلوم والتقنيات الميكانيكية', 'مسلك العلوم والتقنيات الميكانيكية'),
    ]

    YEAR_CHOICES = [(str(year), str(year)) for year in range((current_year - 5), (current_year + 2))]

    REGION = [
        # ('جهة طنجة - تطوان - الحسيمة', 'جهة طنجة - تطوان - الحسيمة'),
        # ('جهة الشرق', 'جهة الشرق'),
        # ('جهة فاس - مكناس', 'جهة فاس - مكناس'),
        # ('جهة الرباط - سلا - القنيطرة', 'جهة الرباط - سلا - القنيطرة'),
        # ('جهة بني ملال - خنيفرة', 'جهة بني ملال - خنيفرة'),
        # ('جهة الدار البيضاء - سطات', 'جهة الدار البيضاء - سطات'),
        # ('جهة مراكش - آسفي', 'جهة مراكش - آسفي'),
        # ('جهة درعة - تافيلالت', 'جهة درعة - تافيلالت'),
        # ('جهة سوس - ماسة', 'جهة سوس - ماسة'),
        # ('جهة كلميم - واد نون', 'جهة كلميم - واد نون'),
        # ('جهة العيون - الساقية الحمراء', 'جهة العيون - الساقية الحمراء'),
        ('جهة الداخلة - وادي الذهب', 'جهة الداخلة - وادي الذهب'),
    ]

    student = models.OneToOneField(MyData, on_delete=models.CASCADE, related_name='student_info')
    chaaeba = models.CharField(max_length=100, choices=CHAAEBA_CHOICES)
    maslak = models.CharField(max_length=100, choices=MASLAK_CHOICES)
    sana = models.CharField(max_length=4, choices=YEAR_CHOICES)
    dowra = models.CharField(max_length=50, choices=[('استدراكية', 'استدراكية'), ('عادية', 'عادية')])
    national_exam_score = models.DecimalField(
        max_digits=4, decimal_places=2,
        validators=[
            MinValueValidator(1, message=_('يجب أن تكون النتيجة أكبر من 1')),
            MaxValueValidator(20, message=_('يجب أن تكون النتيجة أقل من أو تساوي 20')),
            validate_two_decimal_places

        ]
        
    )
    regional_exam_score = models.DecimalField(
        max_digits=5, decimal_places=2,
        validators=[
            MinValueValidator(1, message=_('يجب أن تكون النتيجة أكبر من 1')),
            MaxValueValidator(20, message=_('يجب أن تكون النتيجة أقل من أو تساوي 20')),
            validate_two_decimal_places
        ]
    )


    institution = models.CharField(
        max_length=150,
        error_messages={'blank': _('اسم المؤسسة مطلوب')}
    )
    region = models.CharField(max_length=150, choices=REGION)

    def clean(self):
        valid_maslaks = {
            'علوم رياضية': ['مسلك العلوم الرياضية أ', 'مسلك العلوم الرياضية ب'],
            'علوم تجريبية': ['مسلك العلوم الفيزيائية', 'مسلك علوم الحياة والأرض', 'مسلك العلوم الزراعية'],
            'علوم اقتصادية': ['مسلك العلوم الاقتصادية', 'مسلك تقنيات المحاسبة'],
            'آداب وعلوم إنسانية': ['مسلك الآداب', 'مسلك العلوم الإنسانية'],
            'فنون تطبيقية': ['مسلك الفنون التطبيقية'],
            'علوم وتقنيات كهربائية': ['مسلك العلوم والتقنيات الكهربائية'],
            'علوم وتقنيات ميكانيكية': ['مسلك العلوم والتقنيات الميكانيكية'],
        }
        if self.maslak not in valid_maslaks.get(self.chaaeba, []):
            raise ValidationError(_(f"المسلك '{self.maslak}' لا ينتمي إلى الشعبة '{self.chaaeba}'"))

    def __str__(self):
        return f"{self.student.first_name} - {self.student.cart_nationale}"

    class Meta:
        verbose_name = "معلومات البكالوريا"

# --- DesiredSpecialty Model ---
class DesiredSpecialty(models.Model):
    SPECIALTY_CHOICES = [
        ('الطب العام', 'الطب العام'),
        ('الأقسام التحضيرية المدمجة', 'الأقسام التحضيرية المدمجة'),
        ('الهندسة الطبية الحيوية', 'الهندسة الطبية الحيوية'),
        ('الحوسبة القرارية في الصحة الرقمية', 'الحوسبة القرارية في الصحة الرقمية'),
        ('ممرض في غرفة العمليات', 'ممرض في غرفة العمليات'),
        ('ممرض في التخدير والإنعاش', 'ممرض في التخدير والإنعاش'),
        ('ممرض متعدد التخصصات', 'ممرض متعدد التخصصات'),
        ('الترويض الطبي', 'الترويض الطبي'),
    ]

    student = models.OneToOneField(MyData, on_delete=models.CASCADE, related_name='desired_specialty')
    specialty = models.CharField(max_length=100, choices=SPECIALTY_CHOICES)

    def __str__(self):
        return f"{self.student.first_name} - {self.student.cart_nationale}"

    class Meta:
        verbose_name = "التخصص المطلوب"

# --- ApplicationDocuments Model ---
class ApplicationDocuments(models.Model):
    student = models.OneToOneField(MyData, on_delete=models.CASCADE, related_name='application_documents')

    request_letter = models.FileField(
        upload_to='documents/',
        blank=False, null=False,

        validators=[
            FileExtensionValidator(allowed_extensions=['pdf',"png",'jpg'], message=_('يجب أن يكون الملف بصيغة PDF أو PNG أو JPG فقط')),
            validate_file_size
        ]
    )
    baccalaureate_copy = models.FileField(upload_to='documents/', blank=False, null=False,
        validators=[FileExtensionValidator(['pdf', 'png', 'jpg'], message=_('يجب أن يكون الملف بصيغة PDF أو PNG أو JPG فقط')), validate_file_size])
    bac_grades_copy = models.FileField(upload_to='documents/', blank=False, null=False,
        validators=[FileExtensionValidator(['pdf', 'png', 'jpg'], message=_('يجب أن يكون الملف بصيغة PDF أو PNG أو JPG فقط')), validate_file_size])
    acceptance_certificate = models.FileField(upload_to='documents/', blank=False, null=False,
        validators=[FileExtensionValidator(['pdf', 'png', 'jpg'], message=_('يجب أن يكون الملف بصيغة PDF أو PNG أو JPG فقط')), validate_file_size])
    national_card_copy = models.FileField(upload_to='documents/', blank=False, null=False,
        validators=[FileExtensionValidator(['pdf', 'png', 'jpg'], message=_('يجب أن يكون الملف بصيغة PDF أو PNG أو JPG فقط')), validate_file_size])
    guardian_card_copy = models.FileField(upload_to='documents/', blank=False, null=False,
        validators=[FileExtensionValidator(['pdf', 'png', 'jpg'], message=_('يجب أن يكون الملف بصيغة PDF أو PNG أو JPG فقط')), validate_file_size])

    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student.cart_nationale}"

    def has_all_documents(self):
        return all([
            self.request_letter,
            self.baccalaureate_copy,
            self.bac_grades_copy,
            self.acceptance_certificate,
            self.national_card_copy,
            self.guardian_card_copy
        ])

    class Meta:
        verbose_name = "الوثائق المرفقة"

