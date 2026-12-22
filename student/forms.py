from django import forms
from .models import (Blog, 
                     Notice, Teacher, 
                     Authority, Student, 
                     StudentClass, GalleryImage, 
                     Library, MadrasahDocuments,
                       MadrasahInformation, PrincipalMessage,
                    Routine, StudentFeeStructure, FeePayment, AdmissionApplication, AdmissionSettings)

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import (
    validate_password
)

from decimal import Decimal
from django.utils import timezone
import re

User = get_user_model()




class BlogCreate(forms.ModelForm):

    class Meta:
        model = Blog
        fields = ["title", "desc", "img"]

        widgets = {

            'title': forms.TextInput(attrs={
                'class': 'form-control shadow-sm',
                'placeholder': 'Enter blog title',
                'autocomplete': 'off'
            }),

            'desc': forms.Textarea(attrs={
                'class': 'form-control shadow-sm',
                'placeholder': 'Write blog description...',
                'rows': 6
            }),

            'img': forms.FileInput(attrs={
                'class': 'form-control'
            }),
        }

        labels = {
            'title': 'Blog Title',
            'desc': 'Description',
            'img': 'Upload Image'
        }

        help_texts = {
            'img': 'Upload JPG, PNG or JPEG image'
        }

    def clean_title(self):
        title = self.cleaned_data.get('title')

        if len(title) < 3:
            raise forms.ValidationError(
                "Title must be at least 3 characters long."
            )

        return title



class NoticeCreate(forms.ModelForm):

    class Meta:
        model = Notice

        fields = ['title', 'desc']

        widgets = {

            'title': forms.TextInput(attrs={
                'class': 'form-control shadow-sm',
                'placeholder': 'Enter notice title',
                'autocomplete': 'off'
            }),

            'desc': forms.Textarea(attrs={
                'class': 'form-control shadow-sm',
                'placeholder': 'Write notice description...',
                'rows': 5
            }),

        }

        labels = {
            'title': 'Notice Title',
            'desc': 'Description',
            'date': 'Publish Date'
        }

        help_texts = {
            'title': 'Maximum 100 characters'
        }

    def clean_title(self):
        title = self.cleaned_data.get('title')

        if len(title) < 3:
            raise forms.ValidationError(
                "Title must be at least 3 characters long."
            )

        return title



class TeacherCreate(forms.ModelForm):

    class Meta:
        model = Teacher
        fields = [
            'name',
            'position',
            'qualification',
            'contact',
            'img',
            'documents',
            'is_active'
        ]

        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter teacher name'
            }),

            'position': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter position'
            }),

            'qualification': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter qualification'
            }),

            'contact': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter contact number'
            }),

            'is_active': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }



class AuthorityCreate(forms.ModelForm):

    class Meta:
        model = Authority
        fields = [
            'name',
            'position',
            'qualification',
            'contact',
            'img',
            'documents',
            'is_active'
        ]

        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter teacher name'
            }),

            'position': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter position'
            }),

            'qualification': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter qualification'
            }),

            'contact': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter contact number'
            }),

            'is_active': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }






class StudentForm(forms.ModelForm):

    class Meta:
        model = Student

        fields = [
            # ======================================================
            # 1. Personal Information
            # ======================================================
            "full_name",
            "img",
            "date_of_birth",
            "gender",
            "blood_group",
            "religion",
            "adhaar_number",

            # ======================================================
            # 2. Guardian Information
            # ======================================================
            "father_name",
            "mother_name",
            "contact",
            "father_adhaar",
            "father_voter",

            # ======================================================
            # 3. Address Information
            # ======================================================
            "village",
            "post_office",
            "police_station",
            "district",
            "state",
            "pin",

            # 4. Academic Information

             "programme",
             "student_class",
             "class_roll",
             "previous_class",
            "session",
        ]

        labels = {

            # Personal Information
            "full_name": "Student Full Name",
            "img": "Student Photograph",
            "date_of_birth": "Date of Birth",
            "gender": "Gender",
            "blood_group": "Blood Group",
            "religion": "Religion",
            "adhaar_number": "Student Aadhaar Number",

            # Guardian Information
            "father_name": "Father's Full Name",
            "mother_name": "Mother's Full Name",
            "contact": "Mobile Number",
            "father_adhaar": "Father's Aadhaar Number",
            "father_voter": "Father's Voter ID",

            # Address Information
            "village": "Village",
            "post_office": "Post Office",
            "police_station": "Police Station",
            "district": "District",
            "state": "State",
            "pin": "PIN Code",

            # Academic Information
            # Academic Information

            "programme": "Education Programme",
            "student_class": "Current Class",
            "class_roll": "Class Roll",
            "previous_class": "Previous Class",
            "session": "Academic Session",
        }

        widgets = {

            # ======================================================
            # 1. Personal Information
            # ======================================================

            "full_name": forms.TextInput(attrs={
                "placeholder": "Enter student's full name"
            }),

            "img": forms.ClearableFileInput(),

            "date_of_birth": forms.DateInput(attrs={
                "type": "date"
            }),

            "gender": forms.Select(),

            "blood_group": forms.Select(),

            "religion": forms.TextInput(attrs={
                "placeholder": "Religion"
            }),

            "adhaar_number": forms.TextInput(attrs={
                "placeholder": "12-digit Aadhaar Number"
            }),

            # ======================================================
            # 2. Guardian Information
            # ======================================================

            "father_name": forms.TextInput(attrs={
                "placeholder": "Father's full name"
            }),

            "mother_name": forms.TextInput(attrs={
                "placeholder": "Mother's full name"
            }),

            "contact": forms.TextInput(attrs={
                "placeholder": "10-digit Mobile Number"
            }),

            "father_adhaar": forms.TextInput(attrs={
                "placeholder": "Father's Aadhaar Number"
            }),

            "father_voter": forms.TextInput(attrs={
                "placeholder": "Father's Voter ID (Optional)"
            }),

            # ======================================================
            # 3. Address Information
            # ======================================================

            "village": forms.TextInput(attrs={
                "placeholder": "Village"
            }),

            "post_office": forms.TextInput(attrs={
                "placeholder": "Post Office"
            }),

            "police_station": forms.TextInput(attrs={
                "placeholder": "Police Station"
            }),

            "district": forms.TextInput(attrs={
                "placeholder": "District"
            }),

            "state": forms.TextInput(attrs={
                "placeholder": "State"
            }),

            "pin": forms.TextInput(attrs={
                "placeholder": "PIN Code"
            }),

            # ======================================================
            # 4. Academic Information
            # ======================================================

            "programme": forms.Select(attrs={
                "class": "form-control",
            }),

            "student_class": forms.Select(),

            "class_roll": forms.TextInput(attrs={
                "placeholder": "Class Roll Number"
            }),

            "previous_class": forms.TextInput(attrs={
                "placeholder": "Previous Class (Optional)"
            }),

            "session": forms.TextInput(attrs={
                "placeholder": "2026-27"
            }),
        }



class StudentClassCreate(forms.ModelForm):

    class Meta:
        model = StudentClass
        fields = ["name"]

        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter class name'})
        }



INPUT_CLASS = "w-full px-4 py-2 border border-gray-300 rounded-lg shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
TEXTAREA_CLASS = "w-full px-4 py-2 border border-gray-300 rounded-lg shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 resize-none"
FILE_CLASS = "block w-full text-sm text-gray-600 file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:bg-blue-600 file:text-white hover:file:bg-blue-700"


class GalleryImageForm(forms.ModelForm):
    class Meta:
        model = GalleryImage
        fields = ["title", "img"]
        widgets = {
            "title": forms.TextInput(attrs={
                "class": INPUT_CLASS,
                "placeholder": "Enter image title"
            }),
            "img": forms.FileInput(attrs={
                "class": FILE_CLASS
            }),
        }


class LibraryCreate(forms.ModelForm):
    class Meta:
        model = Library
        fields = ["b_name", "b_img", "author", "desc"]
        widgets = {
            "b_name": forms.TextInput(attrs={
                "class": INPUT_CLASS,
                "placeholder": "Book Name"
            }),
            "author": forms.TextInput(attrs={
                "class": INPUT_CLASS,
                "placeholder": "Author Name"
            }),
            "desc": forms.Textarea(attrs={
                "class": TEXTAREA_CLASS,
                "rows": 4,
                "placeholder": "Book Description"
            }),
            "b_img": forms.FileInput(attrs={
                "class": FILE_CLASS
            }),
        }


class MadrasahDocumentForm(forms.ModelForm):
    class Meta:
        model = MadrasahDocuments
        fields = ["title", "document_img", "desc"]
        widgets = {
            "title": forms.TextInput(attrs={
                "class": INPUT_CLASS,
                "placeholder": "Document Title"
            }),
            "desc": forms.Textarea(attrs={
                "class": TEXTAREA_CLASS,
                "rows": 4,
                "placeholder": "Document Description"
            }),
            "document_img": forms.FileInput(attrs={
                "class": FILE_CLASS
            }),
        }


class PrincipalMassegeForm(forms.ModelForm):
    class Meta:
        model = PrincipalMessage
        fields = ["title", "description", "admission_message"]
        widgets = {
            "title": forms.TextInput(attrs={
                "class": INPUT_CLASS,
                "placeholder": "Message Title"
            }),
            "description": forms.Textarea(attrs={
                "class": TEXTAREA_CLASS,
                "rows": 5,
                "placeholder": "Principal Message"
            }),
            "admission_massege": forms.Textarea(attrs={
                "class": TEXTAREA_CLASS,
                "rows": 5,
                "placeholder": "Admission Message"
            }),
        }


class MadrasahInformationForm(forms.ModelForm):
    class Meta:
        model = MadrasahInformation
        fields = [
            "m_ests",
            "m_about",
            "m_course",
            "m_vision",
            "m_phone",
            "m_email",
            "m_logo",
            "m_name",
        ]
        widgets = {
            "m_name": forms.TextInput(attrs={
                "class": INPUT_CLASS,
                "placeholder": "Madrasah Name"
            }),
            "m_phone": forms.TextInput(attrs={
                "class": INPUT_CLASS,
                "placeholder": "Phone Number"
            }),
            "m_email": forms.EmailInput(attrs={
                "class": INPUT_CLASS,
                "placeholder": "Email Address"
            }),
            "m_ests": forms.TextInput(attrs={
                "class": INPUT_CLASS,
                "placeholder": "Established Year"
            }),
            "m_about": forms.Textarea(attrs={
                "class": TEXTAREA_CLASS,
                "rows": 4,
                "placeholder": "About Madrasah"
            }),
            "m_course": forms.Textarea(attrs={
                "class": TEXTAREA_CLASS,
                "rows": 4,
                "placeholder": "Courses"
            }),
            "m_vision": forms.Textarea(attrs={
                "class": TEXTAREA_CLASS,
                "rows": 4,
                "placeholder": "Vision"
            }),
            "m_logo": forms.FileInput(attrs={
                "class": FILE_CLASS
            }),
        }


class RoutineForm(forms.ModelForm):
    class Meta:
        model = Routine
        fields = "__all__"

        widgets = {
            "teacher": forms.Select(attrs={
                "class": "w-full border rounded-lg p-2"
            }),

            "student_class": forms.Select(attrs={
                "class": "w-full border rounded-lg p-2"
            }),

            "subject": forms.TextInput(attrs={
                "class": "w-full border rounded-lg p-2",
                "placeholder": "Enter Subject"
            }),

            "period": forms.NumberInput(attrs={
                "class": "w-full border rounded-lg p-2",
                "placeholder": "Enter Period"
            }),
        }







class LoginForm(forms.Form):

    ROLE_CHOICES = [
        ("admin", "Administrator"),
        ("teacher", "Teacher"),
        ("student", "Student"),
    ]

    user_type = forms.ChoiceField(
        choices=ROLE_CHOICES
    )

    username = forms.CharField(
        max_length=150
    )

    password = forms.CharField(
        strip=False,
        widget=forms.PasswordInput()
    )


class AccountCreateForm(forms.Form):

    ROLE_CHOICES = [
        ("student", "Student"),
        ("teacher", "Teacher"),
    ]

    role = forms.ChoiceField(
        choices=ROLE_CHOICES
    )

    profile_id = forms.IntegerField(
        min_value=1,
        label="Student / Teacher ID"
    )

    username = forms.CharField(
        max_length=150,
        required=False,
        label="Teacher Username"
    )

    password = forms.CharField(
        strip=False,
        widget=forms.PasswordInput()
    )

    confirm_password = forms.CharField(
        strip=False,
        widget=forms.PasswordInput()
    )

    def clean(self):

        cleaned_data = super().clean()

        role = cleaned_data.get("role")
        profile_id = cleaned_data.get("profile_id")
        username = cleaned_data.get("username")
        password = cleaned_data.get("password")
        confirm = cleaned_data.get("confirm_password")

        if password and confirm and password != confirm:
            self.add_error(
                "confirm_password",
                "Passwords do not match."
            )

        if not role or not profile_id:
            return cleaned_data

        if role == "student":

            profile = Student.objects.filter(
                pk=profile_id,
                status="registered"
            ).first()

            if not profile:
                raise forms.ValidationError(
                    "Registered student not found."
                )

            if not profile.registration_no:
                raise forms.ValidationError(
                    "Registration number is missing."
                )

            username = profile.registration_no

        else:

            profile = Teacher.objects.filter(
                pk=profile_id,
                is_active=True
            ).first()

            if not profile:
                raise forms.ValidationError(
                    "Active teacher not found."
                )

            if not username:
                self.add_error(
                    "username",
                    "Teacher username is required."
                )
                return cleaned_data

        if profile.user_id:
            raise forms.ValidationError(
                "This profile already has an account."
            )

        username_field = User._meta.get_field("username")

        try:
            username = username_field.clean(
                username,
                User()
            )
        except forms.ValidationError as error:
            self.add_error("username", error)
            return cleaned_data

        if User.objects.filter(
            username__iexact=username
        ).exists():
            self.add_error(
                "username",
                "Username already exists."
            )

        if password:

            try:
                validate_password(
                    password,
                    user=User(username=username)
                )

            except forms.ValidationError as error:
                self.add_error("password", error)

        cleaned_data["username"] = username
        cleaned_data["profile"] = profile

        return cleaned_data



# fees section
# ======================================================
# STUDENT FEES SETUP FORM
# ======================================================

class StudentFeeStructureForm(forms.ModelForm):

    effective_from = forms.DateField(
        input_formats=["%Y-%m", "%Y-%m-%d"],
        widget=forms.DateInput(
            format="%Y-%m",
            attrs={
                "type": "month",
                "class": "w-full border rounded-lg px-3 py-2"
            }
        )
    )

    class Meta:

        model = StudentFeeStructure

        fields = [
            "monthly_amount",
            "effective_from"
        ]

        widgets = {
            "monthly_amount": forms.NumberInput(
                attrs={
                    "class": "w-full border rounded-lg px-3 py-2",
                    "placeholder": "Enter monthly fees",
                    "min": "0",
                    "step": "0.01"
                }
            )
        }

    def clean_effective_from(self):

        value = self.cleaned_data["effective_from"]

        return value.replace(day=1)


# ======================================================
# FEE MONTH SELECTION FORM
# ======================================================

class FeeMonthForm(forms.Form):

    month = forms.DateField(
        input_formats=["%Y-%m", "%Y-%m-%d"],
        initial=lambda: timezone.localdate().replace(day=1),
        widget=forms.DateInput(
            format="%Y-%m",
            attrs={
                "type": "month",
                "class": "w-full border rounded-lg px-3 py-2"
            }
        )
    )

    def clean_month(self):

        return self.cleaned_data["month"].replace(day=1)



# ======================================================
# FEE COLLECTION FORM
# ======================================================

class FeeCollectionForm(forms.Form):

    amount = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=Decimal("0.01"),
        widget=forms.NumberInput(
            attrs={
                "class": "w-full border rounded-lg px-3 py-2",
                "placeholder": "Enter amount",
                "min": "0.01",
                "step": "0.01"
            }
        )
    )

    payment_method = forms.ChoiceField(
        choices=FeePayment.PAYMENT_METHODS,
        initial="cash",
        widget=forms.Select(
            attrs={
                "class": "w-full border rounded-lg px-3 py-2"
            }
        )
    )

    remarks = forms.CharField(
        required=False,
        widget=forms.Textarea(
            attrs={
                "class": "w-full border rounded-lg px-3 py-2",
                "rows": 2,
                "placeholder": "Optional remarks"
            }
        )
    )




# ======================================================
# ONLINE ADMISSION APPLICATION FORM
# ======================================================

class AdmissionApplicationForm(forms.ModelForm):

    PROGRAMME_OPTIONS = [
        ("", "শিক্ষা বিভাগ নির্বাচন করুন"),
        ("madrasah", "মাদ্রাসা শিক্ষা বিভাগ"),
        ("coaching", "স্কুল কোচিং বিভাগ"),
    ]
    CLASS_OPTIONS = [
        ("", "শ্রেণি নির্বাচন করুন"),
        ("1", "প্রথম শ্রেণি (I)"),
        ("2", "দ্বিতীয় শ্রেণি (II)"),
        ("3", "তৃতীয় শ্রেণি (III)"),
        ("4", "চতুর্থ শ্রেণি (IV)"),
        ("5", "পঞ্চম শ্রেণি (V) — Adna"),
        ("6", "ষষ্ঠ শ্রেণি (VI) — Ula"),
        ("7", "সপ্তম শ্রেণি (VII) — Sania"),
        ("8", "অষ্টম শ্রেণি (VIII) — Salesha"),
        ("9", "নবম শ্রেণি (IX) — Rabea"),
        ("10", "দশম শ্রেণি (X) — Khamesa"),
    ]

    declaration = forms.BooleanField(
    required=True,
    label="অভিভাবকের ঘোষণা",
    error_messages={
        "required": "অভিভাবকের ঘোষণা গ্রহণ করা আবশ্যক।"
    },
    )

    programme = forms.ChoiceField(
        choices=PROGRAMME_OPTIONS,
        label="শিক্ষা বিভাগ",
    )

    admission_class = forms.ChoiceField(
        choices=CLASS_OPTIONS,
        label="যে শ্রেণিতে ভর্তি হতে ইচ্ছুক",
    )

    class Meta:

        model = AdmissionApplication

        fields = [
            "programme",
            "admission_class",

            "full_name",
            "date_of_birth",
            "gender",

            "father_name",
            "mother_name",
            "contact",

            "village",
            "post_office",
            "police_station",
            "district",
            "state",
            "pin",

            "previous_school",
            "previous_class",
        ]

        labels = {
            "full_name": "শিক্ষার্থীর সম্পূর্ণ নাম",
            "date_of_birth": "জন্মতারিখ",
            "gender": "লিঙ্গ",

            "father_name": "পিতার নাম",
            "mother_name": "মাতার নাম",
            "contact": "অভিভাবকের মোবাইল নম্বর",

            "village": "গ্রাম",
            "post_office": "ডাকঘর",
            "police_station": "থানা",
            "district": "জেলা",
            "state": "রাজ্য",
            "pin": "পিন কোড",

            "previous_school": "পূর্ববর্তী শিক্ষা প্রতিষ্ঠানের নাম",
            "previous_class": "পূর্ববর্তী শ্রেণি",
        }

        widgets = {

            "full_name": forms.TextInput(attrs={
                "placeholder": "শিক্ষার্থীর সম্পূর্ণ নাম",
            }),

            "date_of_birth": forms.DateInput(
                format="%Y-%m-%d",
                attrs={
                    "type": "date",
                }
            ),

            "gender": forms.Select(),

            "father_name": forms.TextInput(attrs={
                "placeholder": "পিতার সম্পূর্ণ নাম",
            }),

            "mother_name": forms.TextInput(attrs={
                "placeholder": "মাতার সম্পূর্ণ নাম",
            }),

            "contact": forms.TextInput(attrs={
                "placeholder": "১০ সংখ্যার মোবাইল নম্বর",
                "maxlength": "10",
                "inputmode": "numeric",
                "autocomplete": "tel-national",
                "pattern": "[0-9]{10}",
            }),

            "village": forms.TextInput(attrs={
                "placeholder": "গ্রামের নাম",
            }),

            "post_office": forms.TextInput(attrs={
                "placeholder": "ডাকঘরের নাম",
            }),

            "police_station": forms.TextInput(attrs={
                "placeholder": "থানার নাম",
            }),

            "district": forms.TextInput(attrs={
                "placeholder": "জেলার নাম",
            }),

            "state": forms.TextInput(attrs={
                "placeholder": "রাজ্যের নাম",
            }),

            "pin": forms.TextInput(attrs={
                "placeholder": "৬ সংখ্যার পিন কোড",
                "maxlength": "6",
                "inputmode": "numeric",
                "pattern": "[0-9]{6}",
            }),

            "previous_school": forms.TextInput(attrs={
                "placeholder": "পূর্ববর্তী স্কুল / মাদ্রাসার নাম",
            }),

            "previous_class": forms.TextInput(attrs={
                "placeholder": "পূর্ববর্তী শ্রেণি",
            }),
        }

    # ==================================================
    # FORM INITIALIZATION
    # ==================================================

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields["date_of_birth"].widget.attrs["max"] = (
            timezone.localdate().isoformat()
        )

        self.fields["date_of_birth"].input_formats = [
            "%Y-%m-%d",
        ]

        self.fields["gender"].choices = [
            ("", "লিঙ্গ নির্বাচন করুন"),
            ("male", "ছাত্র"),
            ("female", "ছাত্রী"),
        ]

        self.fields["previous_school"].required = False
        self.fields["previous_class"].required = False

        # Default address values

        if not self.is_bound:

            self.initial.setdefault(
                "state", "West Bengal"
            )

            self.initial.setdefault(
                "district", "Murshidabad"
            )

        # Common CSS and validation messages

        for field_name, field in self.fields.items():

            field.widget.attrs.update({
                "class": "admission-input",
            })

            field.error_messages.update({
                "required": "এই তথ্যটি প্রদান করা আবশ্যক।",
                "invalid": "সঠিক তথ্য প্রদান করুন।",
                "invalid_choice": "সঠিক বিকল্প নির্বাচন করুন।",
                "max_length": "অনুমোদিত সীমার চেয়ে বেশি অক্ষর রয়েছে।",
            })

                    # Declaration validation message

        self.fields["declaration"].error_messages[
            "required"
        ] = "অভিভাবকের ঘোষণা গ্রহণ করা আবশ্যক।"

        self.fields["declaration"].widget.attrs.pop(
            "class", None
        )
    # ==================================================
    # STUDENT NAME VALIDATION
    # ==================================================

    def clean_full_name(self):

        full_name = self.cleaned_data.get(
            "full_name", ""
        ).strip()

        if len(full_name) < 2:

            raise forms.ValidationError(
                "শিক্ষার্থীর সঠিক নাম প্রদান করুন।"
            )

        return full_name

    # ==================================================
    # DATE OF BIRTH VALIDATION
    # ==================================================

    def clean_date_of_birth(self):

        date_of_birth = self.cleaned_data.get(
            "date_of_birth"
        )

        if (
            date_of_birth
            and date_of_birth >= timezone.localdate()
        ):

            raise forms.ValidationError(
                "সঠিক জন্মতারিখ প্রদান করুন।"
            )

        return date_of_birth

    # ==================================================
    # MOBILE NUMBER VALIDATION
    # ==================================================

    def clean_contact(self):

        contact = self.cleaned_data.get(
            "contact", ""
        ).strip()

        if (
            len(contact) != 10
            or not contact.isascii()
            or not contact.isdigit()
        ):

            raise forms.ValidationError(
                "সঠিক ১০ সংখ্যার মোবাইল নম্বর প্রদান করুন।"
            )

        return contact

    # ==================================================
    # PIN CODE VALIDATION
    # ==================================================

    def clean_pin(self):

        pin = self.cleaned_data.get(
            "pin", ""
        ).strip()

        if (
            len(pin) != 6
            or not pin.isascii()
            or not pin.isdigit()
        ):

            raise forms.ValidationError(
                "সঠিক ৬ সংখ্যার পিন কোড প্রদান করুন।"
            )

        return pin

    # ==================================================
    # PROGRAMME & CLASS VALIDATION
    # ==================================================

    # ==================================================
# PROGRAMME & CLASS VALIDATION
# ==================================================

    def clean(self):

        cleaned_data = super().clean()

        programme = cleaned_data.get("programme")

        admission_class = cleaned_data.get(
            "admission_class"
        )

        allowed_classes = {

            "madrasah": [
                "5", "6", "7", "8", "9", "10"
            ],

            "coaching": [
                "1", "2", "3", "4"
            ],

        }

        if programme and admission_class:

            if admission_class not in allowed_classes.get(
                programme, []
            ):

                self.add_error(
                    "admission_class",
                    "নির্বাচিত শিক্ষা বিভাগের জন্য "
                    "এই শ্রেণিটি প্রযোজ্য নয়।"
                )

        return cleaned_data




# ======================================================
# ADMISSION SETTINGS FORM
# ======================================================

class AdmissionSettingsForm(forms.ModelForm):

    class Meta:

        model = AdmissionSettings

        fields = [
            "session",
            "madrasah_open",
            "coaching_open",
            "start_date",
            "end_date",
            "coaching_admission_fee",
            "coaching_monthly_fee",
            "instructions",
        ]

        labels = {

            "session": "Academic Session",

            "madrasah_open": "Enable Madrasah Admission",

            "coaching_open": "Enable Coaching Admission",

            "start_date": "Admission Start Date",

            "end_date": "Admission End Date",

            "coaching_admission_fee": "Admission Fee (₹)",

            "coaching_monthly_fee": "Monthly Fee (₹)",

            "instructions": "Public Admission Instructions",

        }

        widgets = {

            "session": forms.TextInput(attrs={
                "class": "ads-input",
                "placeholder": "2026-27",
                "maxlength": "7",
            }),

            "madrasah_open": forms.CheckboxInput(attrs={
                "class": "ads-switch",
            }),

            "coaching_open": forms.CheckboxInput(attrs={
                "class": "ads-switch",
            }),

            "start_date": forms.DateInput(
                format="%Y-%m-%d",
                attrs={
                    "class": "ads-input",
                    "type": "date",
                }
            ),

            "end_date": forms.DateInput(
                format="%Y-%m-%d",
                attrs={
                    "class": "ads-input",
                    "type": "date",
                }
            ),

            "coaching_admission_fee": forms.NumberInput(
                attrs={
                    "class": "ads-input",
                    "min": "0",
                    "step": "1",
                }
            ),

            "coaching_monthly_fee": forms.NumberInput(
                attrs={
                    "class": "ads-input",
                    "min": "0",
                    "step": "1",
                }
            ),

            "instructions": forms.Textarea(attrs={
                "class": "ads-textarea",
                "rows": "5",
                "maxlength": "3000",
                "placeholder": "ভর্তি সংক্রান্ত নির্দেশাবলী লিখুন...",
            }),

        }


    # ==================================================
    # INITIAL FORM SETTINGS
    # ==================================================

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields["start_date"].required = False

        self.fields["end_date"].required = False

        self.fields["instructions"].required = False

        self.fields["start_date"].input_formats = [
            "%Y-%m-%d"
        ]

        self.fields["end_date"].input_formats = [
            "%Y-%m-%d"
        ]

        self.fields["coaching_admission_fee"].min_value = 0

        self.fields["coaching_monthly_fee"].min_value = 0

        # Existing session cannot be renamed.
        # This protects previously submitted applications.

        if self.instance.pk:

            self.fields["session"].disabled = True


    # ==================================================
    # ACADEMIC SESSION VALIDATION
    # ==================================================

    def clean_session(self):

        session = self.cleaned_data["session"].strip()

        if not re.fullmatch(r"\d{4}-\d{2}", session):

            raise forms.ValidationError(
                "Enter a valid session, e.g. 2026-27."
            )

        start_year = int(session[:4])

        end_year = int(session[-2:])

        if (start_year + 1) % 100 != end_year:

            raise forms.ValidationError(
                "Academic session must cover consecutive years."
            )

        return session


    # ==================================================
    # ADMISSION FEE VALIDATION
    # ==================================================

    def clean_coaching_admission_fee(self):

        fee = self.cleaned_data["coaching_admission_fee"]

        if fee < 0:

            raise forms.ValidationError(
                "Admission fee cannot be negative."
            )

        return fee


    def clean_coaching_monthly_fee(self):

        fee = self.cleaned_data["coaching_monthly_fee"]

        if fee < 0:

            raise forms.ValidationError(
                "Monthly fee cannot be negative."
            )

        return fee


    # ==================================================
    # INSTRUCTIONS VALIDATION
    # ==================================================

    def clean_instructions(self):

        instructions = self.cleaned_data.get(
            "instructions", ""
        ).strip()

        if len(instructions) > 3000:

            raise forms.ValidationError(
                "Instructions cannot exceed 3000 characters."
            )

        return instructions


    # ==================================================
    # DATE VALIDATION
    # ==================================================

    def clean(self):

        cleaned_data = super().clean()

        start_date = cleaned_data.get("start_date")

        end_date = cleaned_data.get("end_date")

        if start_date and end_date:

            if end_date < start_date:

                self.add_error(
                    "end_date",
                    "End date cannot be before start date."
                )

        return cleaned_data



# ======================================================
# APPROVED APPLICATION TO STUDENT FORM
# ======================================================

# ======================================================
# APPROVED APPLICATION TO DRAFT STUDENT FORM
# ======================================================

class AdmissionConversionForm(StudentForm):

    # ==================================================
    # CLASS MAPPING
    # ==================================================

    CLASS_MAPPING = {
        "1": "I",
        "2": "II",
        "3": "III",
        "4": "IV",
        "5": "V",
        "6": "VI",
        "7": "VII",
        "8": "VIII",
        "9": "IX",
        "10": "X",
    }

    ALLOWED_CLASSES = {
        "madrasah": [
            "5", "6", "7", "8", "9", "10"
        ],

        "coaching": [
            "1", "2", "3", "4"
        ],
    }

    # ==================================================
    # FORM INITIALIZATION
    # ==================================================

    def __init__(self, *args, application, **kwargs):

        self.application = application

        # ==============================================
        # AUTOMATIC CLASS MAPPING
        # ==============================================

        class_name = self.CLASS_MAPPING.get(
            application.admission_class
        )

        allowed_classes = self.ALLOWED_CLASSES.get(
            application.programme, []
        )

        class_queryset = StudentClass.objects.none()

        self.mapped_class = None

        if (
            class_name
            and application.admission_class in allowed_classes
        ):

            class_queryset = StudentClass.objects.filter(
                name=class_name
            )

            if class_queryset.count() == 1:

                self.mapped_class = class_queryset.first()

        # ==============================================
        # AUTO-FILL APPLICATION INFORMATION
        # ==============================================

        initial = kwargs.pop("initial", {})

        initial.update({

            # Personal Information

            "full_name": application.full_name,

            "date_of_birth": application.date_of_birth,

            "gender": application.gender,

            # Guardian Information

            "father_name": application.father_name,

            "mother_name": application.mother_name,

            "contact": application.contact,

            # Address Information

            "village": application.village,

            "post_office": application.post_office,

            "police_station": application.police_station,

            "district": application.district,

            "state": application.state,

            "pin": application.pin,

            # Academic Information

            "programme": application.programme,

            "student_class": (
                self.mapped_class.pk
                if self.mapped_class
                else None
            ),

            "previous_class": application.previous_class,

            "session": application.session,

        })

        kwargs["initial"] = initial

        super().__init__(*args, **kwargs)

        # ==============================================
        # LOCK ACADEMIC INFORMATION
        # ==============================================

        self.fields["programme"].disabled = True

        self.fields["session"].disabled = True

        self.fields["student_class"].disabled = True

        self.fields["student_class"].queryset = (
            class_queryset
        )

        # ==============================================
        # DATE INPUT FORMAT
        # ==============================================

        self.fields["date_of_birth"].widget = forms.DateInput(
            format="%Y-%m-%d",
            attrs={
                "type": "date",
                "class": "form-control",
            }
        )

        self.fields["date_of_birth"].input_formats = [
            "%Y-%m-%d",
        ]

    # ==================================================
    # SERVER-SIDE VALIDATION
    # ==================================================

    def clean(self):

        cleaned_data = super().clean()

        # Only approved applications

        if self.application.status != "approved":

            raise forms.ValidationError(
                "Only approved applications can be converted."
            )

        # Prevent repeated conversion

        if self.application.student_id:

            raise forms.ValidationError(
                "This application is already linked to a student."
            )

        # Validate automatic class mapping

        if not self.mapped_class:

            self.add_error(
                "student_class",
                "Invalid application class mapping. "
                "Please verify the application class."
            )

        return cleaned_data
