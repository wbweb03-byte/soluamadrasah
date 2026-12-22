from django.db import models

from django.core.validators import RegexValidator
from django.utils import timezone
from django.conf import settings
from decimal import Decimal
from django.core.validators import MinValueValidator
from django.core.exceptions import ValidationError
from django.db.models import Sum
import uuid

# Create your models here.

# blog section 
class Blog(models.Model):
    title = models.CharField(max_length=100)
    desc = models.CharField(max_length=500)
    img = models.ImageField(upload_to='about/')

    def __str__(self):
        return self.title

class Notice(models.Model):
    title = models.CharField(max_length=100)
    desc = models.TextField(max_length=500)
    date = models.DateField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title


class Teacher(models.Model):

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="teacher_profile"
    )

    name = models.CharField(max_length=100)
    position = models.CharField(max_length=100)
    qualification = models.CharField(max_length=150)
    contact = models.CharField(max_length=15)
    img = models.ImageField(upload_to='teachers/profile/')
    documents = models.FileField(upload_to='teachers/documents/')
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Teacher'
        verbose_name_plural = 'Teachers'

    def __str__(self):
        return self.name
    

class Authority(models.Model):

    name = models.CharField(max_length=100)
    position = models.CharField(max_length=100)
    qualification = models.CharField(max_length=150)
    contact = models.CharField(max_length=15)
    img = models.ImageField(upload_to='authorities/profile/')
    documents = models.FileField(upload_to='authorities/documents/', null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering =  ['name']
        verbose_name = 'Authority'
        verbose_name_plural = 'Authorities'

    def __str__(self):
        return self.name

class StudentClass(models.Model):
    name = models.CharField(max_length=10)
    def __str__(self):
        return self.name


aadhaar_validator = RegexValidator(
        regex=r'^\d{12}$',
        message='Aadhaar number must contain exactly 12 digits.'
    )

pin_validator = RegexValidator(
        regex=r'^\d{6}$',
        message='PIN code must contain exactly 6 digits.'
    )

phone_validator = RegexValidator(
            regex=r'^[6-9]\d{9}$',
            message="Enter a valid 10-digit mobile number."
        )

contact = models.CharField(
        max_length=10,
        unique=True,
        validators=[phone_validator],
    )

class Student(models.Model):

    user = models.OneToOneField(
    settings.AUTH_USER_MODEL,
    on_delete=models.SET_NULL,
    null=True,
    blank=True,
    related_name="student_profile"
    )

    # ======================================================
    # 1. Personal Information
    # ======================================================

    full_name = models.CharField(max_length=200)

    img = models.ImageField(upload_to="student/")

    date_of_birth = models.DateField()

    GENDER_CHOICES = [
        ("male", "Male"),
        ("female", "Female"),
    ]

    gender = models.CharField(
        max_length=10,
        choices=GENDER_CHOICES,
        default="male",
    )

    BLOOD_GROUP_CHOICES = [
        ("A+", "A+"),
        ("A-", "A-"),
        ("B+", "B+"),
        ("B-", "B-"),
        ("AB+", "AB+"),
        ("AB-", "AB-"),
        ("O+", "O+"),
        ("O-", "O-"),
    ]

    blood_group = models.CharField(
        max_length=3,
        choices=BLOOD_GROUP_CHOICES,
        blank=True,
        null=True,
    )

    religion = models.CharField(
        max_length=30,
        default="Islam",
    )

    adhaar_number = models.CharField(
        max_length=12,
        validators=[aadhaar_validator],
    )

    # ======================================================
    # 2. Guardian Information
    # ======================================================

    father_name = models.CharField(max_length=200)

    mother_name = models.CharField(max_length=200)

    contact = models.CharField(
    max_length=10,
    blank=True,
    null=True,
    db_index=True,
    validators=[phone_validator],
    )

    father_adhaar = models.CharField(
        max_length=12,
        validators=[aadhaar_validator],
    )

    father_voter = models.CharField(
        max_length=100,
        blank=True,
        null=True,
    )

    # ======================================================
    # 3. Address Information
    # ======================================================

    village = models.CharField(max_length=100)

    post_office = models.CharField(max_length=100)

    police_station = models.CharField(max_length=100)

    district = models.CharField(max_length=100)

    state = models.CharField(max_length=100)

    pin = models.CharField(
        max_length=6,
        validators=[pin_validator],
    )



    # ======================================================
    # 4. Academic Information
    # ======================================================
    # ======================================================
# STUDENT EDUCATION PROGRAMME
# ======================================================

    PROGRAMME_CHOICES = [
        ("madrasah", "Madrasah Education"),
        ("coaching", "School Coaching"),
    ]

    programme = models.CharField(
        max_length=20,
        choices=PROGRAMME_CHOICES,
        default="madrasah",
        db_index=True,
    )

    student_class = models.ForeignKey(
    "StudentClass",
    on_delete=models.PROTECT,
    related_name="students",
    )

    class_roll = models.CharField(max_length=10)

    previous_class = models.CharField(
        max_length=10,
        blank=True,
        null=True,
    )

    session = models.CharField(
        max_length=9,
        default="2026-27",
    )

    # ======================================================
    # 5. Registration & System Information
    # ======================================================

    admission_no = models.CharField(
        max_length=20,
        unique=True,
        blank=True,
        null=True,
    )

    registration_no = models.CharField(
        max_length=20,
        unique=True,
        blank=True,
        null=True,
    )

    admission_date = models.DateField(
        auto_now_add=True,
    )

    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("registered", "Registered"),
        ("inactive", "Inactive"),
        ("tc", "Transfer Certificate"),
    ]

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="draft",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    def __str__(self):
        return self.full_name
    
   


class GalleryImage(models.Model):
    title = models.CharField(max_length=100, blank=True)
    img = models.ImageField(upload_to="gallery/")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title or self.img.name


class MadrasahInformation(models.Model):
    
    m_ests = models.IntegerField(default=1977)
    m_about = models.TextField(max_length=1000)
    m_course = models.TextField(max_length=1000)
    m_vision = models.TextField(max_length=1000)
    m_phone = models.CharField(max_length=13)
    m_email = models.EmailField(default="soluamadrasahaofficial12@gmail.com")
    m_logo = models.ImageField(upload_to='logo/')
    m_name = models.CharField(max_length=200, default="Solua Madrasah Darul Quran")
   

    def __str__(self):
        return self.m_name

class PrincipalMessage(models.Model):
    title = models.CharField(max_length=100)

    description = models.TextField()

    admission_message = models.TextField()

    published = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
    


class MadrasahDocuments(models.Model):
    title = models.CharField(max_length=200)
    document_img = models.ImageField(upload_to="mad_docu/")
    desc = models.TextField(blank=True)
    created_at = models.DateField(auto_now_add=True)    

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Madrasah Document"
        verbose_name_plural = "Madrasah Documents"

    def __str__(self):
        return self.title


class Library(models.Model):
    b_name = models.CharField(max_length=200)
    b_img = models.ImageField(upload_to="books/")
    author = models.CharField(max_length=300)
    desc = models.TextField(blank=True)
    created_at = models.DateField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Library"
        verbose_name_plural = "Libraries"

    def __str__(self):
        return self.b_name
    
class Subject(models.Model):
    student_class = models.ForeignKey(
    StudentClass,
    on_delete=models.PROTECT,
    related_name="subjects"
    )

    name = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.student_class.name} - {self.name}"

    
class Routine(models.Model):
    teacher = models.ForeignKey(Teacher,on_delete=models.CASCADE,related_name="routines")

    student_class = models.ForeignKey(
    StudentClass,
    on_delete=models.PROTECT,
    related_name="routines",
    )

    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name="routines"
    )

    period = models.PositiveIntegerField()

    class Meta:
        constraints = [models.UniqueConstraint(fields=["student_class", "period"],name="unique_class_period")]

    def __str__(self):
        return f"{self.student_class.name} - Period {self.period} - {self.subject}"


class StudentMark(models.Model):
    TERM_CHOICES = [
        ("HY", "Half Yearly"),
        ("AN", "Annual"),
    ]

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name="marks"
    )

    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name="marks"
    )

    term = models.CharField(
        max_length=2,
        choices=TERM_CHOICES,
    )

    full_mark = models.PositiveIntegerField(default=100)
    pass_mark = models.PositiveIntegerField(default=33)
    obtain_mark = models.PositiveIntegerField()

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["student", "subject", "term"],
                name="unique_student_subject_term"
            )
        ]

    def __str__(self):
        return f"{self.student.full_name} - {self.subject.name}"



    
class StudentIDCard(models.Model):

    student = models.OneToOneField(
        "Student",
        on_delete=models.CASCADE,
        related_name="id_card"
    )

    issue_date = models.DateField(
        default=timezone.localdate
    )

    valid_until = models.DateField(
        null=True,
        blank=True
    )

    is_active = models.BooleanField(
        default=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return self.student.full_name

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Student ID Card"
        verbose_name_plural = "Student ID Cards"





class TransferCertificate(models.Model):

    student = models.OneToOneField(
        Student,
        on_delete=models.PROTECT,
        related_name="transfer_certificate"
    )

    tc_no = models.CharField(
        max_length=30,
        unique=True,
        editable=False
    )

    last_class = models.CharField(
        max_length=20
    )

    issue_date = models.DateField(
        default=timezone.localdate
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Transfer Certificate"
        verbose_name_plural = "Transfer Certificates"

    def __str__(self):
        return f"{self.tc_no} - {self.student.full_name}"





#fees section 
# ======================================================
# 1. STUDENT FEE STRUCTURE
# ======================================================

class StudentFeeStructure(models.Model):

    student = models.ForeignKey(
        Student,
        on_delete=models.PROTECT,
        related_name="fee_structures"
    )

    monthly_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))]
    )

    effective_from = models.DateField(
        help_text="Month from which this fee will apply"
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ["-effective_from"]

        constraints = [
            models.UniqueConstraint(
                fields=["student", "effective_from"],
                name="unique_student_fee_effective_date"
            )
        ]

        verbose_name = "Student Fee Structure"
        verbose_name_plural = "Student Fee Structures"

    def clean(self):

        super().clean()

        if self.effective_from and self.effective_from.day != 1:
            raise ValidationError({
                "effective_from": "Select the first day of the month."
            })

    def __str__(self):
        return (
            f"{self.student.full_name} - "
            f"Rs. {self.monthly_amount}"
        )



# ======================================================
# 2. MONTHLY FEE
# ======================================================

class MonthlyFee(models.Model):

    student = models.ForeignKey(
        Student,
        on_delete=models.PROTECT,
        related_name="monthly_fees"
    )

    student_class = models.ForeignKey(
        StudentClass,
        on_delete=models.PROTECT,
        related_name="monthly_fees"
    )

    class_roll = models.CharField(
        max_length=10
    )

    session = models.CharField(
        max_length=9
    )

    month = models.DateField(
        help_text="First day of the fee month"
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))]
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ["month", "class_roll"]

        constraints = [
            models.UniqueConstraint(
                fields=["student", "month"],
                name="unique_student_monthly_fee"
            )
        ]

        indexes = [
            models.Index(
                fields=["student_class", "month"]
            ),
            models.Index(
                fields=["student", "month"]
            )
        ]

        verbose_name = "Monthly Fee"
        verbose_name_plural = "Monthly Fees"

    def clean(self):

        super().clean()

        if self.month and self.month.day != 1:
            raise ValidationError({
                "month": "Fee month must start on the first day."
            })

    # Total paid amount
    @property
    def paid_amount(self):

        if not self.pk:
            return Decimal("0.00")

        total = self.payment_items.aggregate(
            total=Sum("amount")
        )["total"]

        return total or Decimal("0.00")

    # Remaining due amount
    @property
    def due_amount(self):

        return self.amount - self.paid_amount

    # Automatic payment status
    @property
    def status(self):

        if self.amount == 0:
            return "free"

        paid = self.paid_amount

        if paid >= self.amount:
            return "paid"

        if paid > 0:
            return "partial"

        return "unpaid"

    # Check previous month dues
    @property
    def is_locked(self):

        previous_fees = MonthlyFee.objects.filter(
            student=self.student,
            month__lt=self.month
        )

        return any(
            fee.due_amount > 0
            for fee in previous_fees
        )

    def __str__(self):

        return (
            f"{self.student.full_name} - "
            f"{self.month:%B %Y}"
        )


# ======================================================
# 3. FEE PAYMENT
# ======================================================

class FeePayment(models.Model):

    PAYMENT_METHODS = [
        ("cash", "Cash"),
        ("upi", "UPI"),
        ("bank", "Bank Transfer"),
    ]

    student = models.ForeignKey(
        Student,
        on_delete=models.PROTECT,
        related_name="fee_payments"
    )

    receipt_no = models.CharField(
        max_length=40,
        unique=True,
        editable=False
    )

    payment_date = models.DateField(
        default=timezone.localdate
    )

    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_METHODS,
        default="cash"
    )

    remarks = models.TextField(
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ["-created_at"]

        verbose_name = "Fee Payment"
        verbose_name_plural = "Fee Payments"

    @property
    def total_amount(self):

        if not self.pk:
            return Decimal("0.00")

        total = self.items.aggregate(
            total=Sum("amount")
        )["total"]

        return total or Decimal("0.00")

    def __str__(self):

        return (
            f"{self.receipt_no} - "
            f"{self.student.full_name}"
        )




# ======================================================
# 4. FEE PAYMENT ITEM
# ======================================================

class FeePaymentItem(models.Model):

    payment = models.ForeignKey(
        FeePayment,
        on_delete=models.PROTECT,
        related_name="items"
    )

    monthly_fee = models.ForeignKey(
        MonthlyFee,
        on_delete=models.PROTECT,
        related_name="payment_items"
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[
            MinValueValidator(Decimal("0.01"))
        ]
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:

        constraints = [
            models.UniqueConstraint(
                fields=["payment", "monthly_fee"],
                name="unique_payment_monthly_fee"
            )
        ]

        verbose_name = "Fee Payment Item"
        verbose_name_plural = "Fee Payment Items"

    def clean(self):

        super().clean()

        if not self.payment_id or not self.monthly_fee_id:
            return

        # Payment and fee must belong to same student
        if self.payment.student_id != self.monthly_fee.student_id:

            raise ValidationError(
                "Payment and monthly fee must belong "
                "to the same student."
            )

        # Previous month due validation
        if self.monthly_fee.is_locked:

            raise ValidationError(
                "Complete previous month fees first."
            )

        # Calculate already paid amount
        existing_items = FeePaymentItem.objects.filter(
            monthly_fee=self.monthly_fee
        ).exclude(pk=self.pk)

        already_paid = existing_items.aggregate(
            total=Sum("amount")
        )["total"] or Decimal("0.00")

        remaining_due = (
            self.monthly_fee.amount - already_paid
        )

        # Prevent excess payment
        if self.amount is not None:

            if self.amount <= 0:
                raise ValidationError({
                    "amount": "Payment must be greater than zero."
                })

            if self.amount > remaining_due:
                raise ValidationError({
                    "amount": "Payment cannot exceed remaining due."
                })

    def save(self, *args, **kwargs):

        self.full_clean()

        super().save(*args, **kwargs)

    def __str__(self):

        return (
            f"{self.payment.receipt_no} - "
            f"{self.monthly_fee.month:%B %Y} - "
            f"Rs. {self.amount}"
        )




# ======================================================
# ONLINE ADMISSION SETTINGS
# ======================================================

class AdmissionSettings(models.Model):

    session = models.CharField(
        max_length=9,
        unique=True,
    )

    madrasah_open = models.BooleanField(
        default=False,
    )

    coaching_open = models.BooleanField(
        default=False,
    )

    start_date = models.DateField(
        null=True,
        blank=True,
    )

    end_date = models.DateField(
        null=True,
        blank=True,
    )

    coaching_admission_fee = models.PositiveIntegerField(
        default=500,
    )

    coaching_monthly_fee = models.PositiveIntegerField(
        default=200,
    )

    instructions = models.TextField(
        blank=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        verbose_name = "Admission Setting"
        verbose_name_plural = "Admission Settings"
        ordering = ["-session"]

    def __str__(self):
        return self.session




# ======================================================
# ONLINE ADMISSION APPLICATION
# ======================================================

class AdmissionApplication(models.Model):

    # ==================================================
    # 01. CHOICES
    # ==================================================

    PROGRAMME_CHOICES = [
        ("madrasah", "মাদ্রাসা শিক্ষা বিভাগ"),
        ("coaching", "স্কুল কোচিং বিভাগ"),
    ]

    CLASS_CHOICES = [
        ("1", "প্রথম শ্রেণি"),
        ("2", "দ্বিতীয় শ্রেণি"),
        ("3", "তৃতীয় শ্রেণি"),
        ("4", "চতুর্থ শ্রেণি"),
        ("5", "পঞ্চম শ্রেণি"),
        ("6", "ষষ্ঠ শ্রেণি"),
        ("7", "সপ্তম শ্রেণি"),
        ("8", "অষ্টম শ্রেণি"),
        ("9", "নবম শ্রেণি"),
        ("10", "দশম শ্রেণি"),
    ]

    GENDER_CHOICES = [
        ("male", "ছাত্র"),
        ("female", "ছাত্রী"),
    ]

    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
    ]

    # ==================================================
    # 02. APPLICATION INFORMATION
    # ==================================================

    application_no = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
    )

    programme = models.CharField(
        max_length=20,
        choices=PROGRAMME_CHOICES,
    )

    admission_class = models.CharField(
        max_length=2,
        choices=CLASS_CHOICES,
    )

    session = models.CharField(
        max_length=9,
    )

    # ==================================================
    # 03. PERSONAL INFORMATION
    # ==================================================

    full_name = models.CharField(
        max_length=200,
    )

    date_of_birth = models.DateField()

    gender = models.CharField(
        max_length=10,
        choices=GENDER_CHOICES,
    )

    # ==================================================
    # 04. GUARDIAN INFORMATION
    # ==================================================

    father_name = models.CharField(
        max_length=200,
    )

    mother_name = models.CharField(
        max_length=200,
    )

    contact = models.CharField(
        max_length=10,
        validators=[phone_validator],
    )

    # ==================================================
    # 05. ADDRESS INFORMATION
    # ==================================================

    village = models.CharField(
        max_length=100,
    )

    post_office = models.CharField(
        max_length=100,
    )

    police_station = models.CharField(
        max_length=100,
    )

    district = models.CharField(
        max_length=100,
    )

    state = models.CharField(
        max_length=100,
        default="West Bengal",
    )

    pin = models.CharField(
        max_length=6,
        validators=[pin_validator],
    )

    # ==================================================
    # 06. PREVIOUS ACADEMIC INFORMATION
    # ==================================================

    previous_school = models.CharField(
        max_length=200,
        blank=True,
    )

    previous_class = models.CharField(
        max_length=20,
        blank=True,
    )

    # ==================================================
    # 07. APPLICATION STATUS
    # ==================================================

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending",
        db_index=True,
    )

    admin_remarks = models.TextField(
        blank=True,
    )

    reviewed_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    # ==================================================
    # 08. STUDENT CONNECTION
    # ==================================================

    student = models.OneToOneField(
        "Student",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="online_application",
    )

    # ==================================================
    # 09. SYSTEM INFORMATION
    # ==================================================

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    # ==================================================
    # 10. VALIDATION
    # ==================================================
def clean(self):

    from django.core.exceptions import ValidationError

    super().clean()

    allowed_classes = {

        "madrasah": [
            "5", "6", "7", "8", "9", "10"
        ],

        "coaching": [
            "1", "2", "3", "4"
        ],

    }

    if self.admission_class not in allowed_classes.get(
        self.programme, []
    ):

        raise ValidationError({

            "admission_class":
                "নির্বাচিত বিভাগের জন্য এই শ্রেণি প্রযোজ্য নয়।"

        })

    if (
        self.date_of_birth
        and self.date_of_birth >= timezone.localdate()
    ):

        raise ValidationError({

            "date_of_birth":
                "সঠিক জন্মতারিখ প্রদান করুন।"

        })

    # ==================================================
    # 11. META INFORMATION
    # ==================================================

    class Meta:

        ordering = ["-created_at"]

        verbose_name = "Admission Application"

        verbose_name_plural = "Admission Applications"

    def __str__(self):

        return f"{self.full_name} - {self.application_no}"


