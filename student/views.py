# ======================================================
# 1. Python Standard Library
# ======================================================

from decimal import Decimal


# ======================================================
# 2. Django Imports
# ======================================================

from django.shortcuts import render, redirect, get_object_or_404
from django.http import Http404
from django.forms import modelformset_factory
from django.contrib import messages
from django.db import transaction, IntegrityError
from django.db.models import Q, Sum
from django.core.exceptions import PermissionDenied, ValidationError
from django.urls import reverse
from django.utils import timezone
from django.utils.http import urlencode


# ======================================================
# 3. Authentication & Authorization
# ======================================================

from django.contrib.auth import (
    authenticate,
    login,
    logout,
    get_user_model,
    update_session_auth_hash,
)

from django.contrib.auth.models import Group
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required


# ======================================================
# 4. Django View Decorators
# ======================================================

from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST, require_safe


# ======================================================
# 5. Models
# ======================================================

from .models import (
    Blog,
    Notice,
    Teacher,
    Authority,
    Student,
    StudentClass,
    GalleryImage,
    Library,
    MadrasahDocuments,
    PrincipalMessage,
    MadrasahInformation,
    Routine,
    Subject,
    StudentMark,
    TransferCertificate,
    StudentFeeStructure,
    MonthlyFee,
    FeePayment,
    FeePaymentItem,
    AdmissionSettings,
    AdmissionApplication
)


# ======================================================
# 6. Forms
# ======================================================

from .forms import (
    TeacherCreate,
    NoticeCreate,
    BlogCreate,
    AuthorityCreate,
    StudentForm,
    StudentClassCreate,
    GalleryImageForm,
    LibraryCreate,
    MadrasahDocumentForm,
    PrincipalMassegeForm,
    MadrasahInformationForm,
    RoutineForm,
    LoginForm,
    AccountCreateForm,
    StudentFeeStructureForm,
    FeeMonthForm,
    FeeCollectionForm,
    AdmissionApplicationForm,
    AdmissionSettingsForm,
    AdmissionConversionForm,

)


# ======================================================
# 7. Custom Decorators
# ======================================================

from .decorators import (
    get_user_role,
    admin_required,
    teacher_required,
    student_required,
)


# ======================================================
# 8. Utility Functions
# ======================================================

from .utils import (
    generate_admission_number,
    generate_registration_number,
)


# ======================================================
# 9. Fee Management Services
# ======================================================

from .services import (
    set_student_monthly_fee,
    generate_student_monthly_fees,
    generate_class_monthly_fees,
    get_applicable_fee_structure,
    get_oldest_unpaid_fee,
    get_previous_due,
    collect_student_fee,
    get_class_fee_summary,
)


# ======================================================
# addition form security
# ======================================================
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_protect


from django.views.decorators.http import require_GET, require_POST
from django.core.paginator import Paginator
from django.db.models import Count


# ======================================================
# Create your views here
# ======================================================

User = get_user_model()


@never_cache
def user_login(request):

    if request.user.is_authenticated:

        role = get_user_role(request.user)

        if role == "admin":
            return redirect("dashboard")

        if role == "teacher":
            return redirect("teacher_dash")

        if role == "student":
            return redirect("student_dash")

        logout(request)

    form = LoginForm(request.POST or None)

    if request.method == "POST":

        if form.is_valid():

            user_type = form.cleaned_data["user_type"]
            username = form.cleaned_data["username"]
            password = form.cleaned_data["password"]

            user = authenticate(
                request,
                username=username,
                password=password
            )

            if user is not None:

                actual_role = get_user_role(user)

                if actual_role == user_type:

                    login(request, user)

                    messages.success(
                        request,
                        "Login successful."
                    )

                    if actual_role == "admin":
                        return redirect("dashboard")

                    elif actual_role == "teacher":
                        return redirect("teacher_dash")

                    elif actual_role == "student":
                        return redirect("student_dash")

            form.add_error(
                None,
                "Invalid credentials or account type."
            )

    return render(
        request,
        "login_new/login.html",
        {"form": form}
    )



@never_cache
@student_required
def student_dash(request):

    student = get_object_or_404(
        Student.objects.select_related("student_class"),
        user=request.user,
        status="registered"
    )

    routines = Routine.objects.filter(
        student_class=student.student_class
    ).select_related(
        "teacher",
        "subject"
    ).order_by("period")

    context = {
        "student": student,
        "routines": routines,
        "notices": Notice.objects.all()[:5],
    }

    return render(
        request,
        "student_dash/home.html",
        context
    )


@never_cache
@teacher_required
def teacher_dash(request):

    teacher = get_object_or_404(
        Teacher,
        user=request.user,
        is_active=True
    )

    routines = Routine.objects.filter(
        teacher=teacher
    ).select_related(
        "student_class",
        "subject"
    ).order_by("period")

    context = {
        "teacher": teacher,
        "routines": routines,

        "total_classes": routines.values(
            "student_class"
        ).distinct().count(),

        "total_periods": routines.count(),

        "notices": Notice.objects.all()[:5],
    }

    return render(
        request,
        "teacher_dash/dashboard.html",
        context
    )




@require_POST
@login_required(login_url="login_view")
def user_logout(request):

    logout(request)

    messages.success(
        request,
        "You have been logged out."
    )

    return redirect("login_view")





@never_cache
@admin_required
def create_account(request):

    form = AccountCreateForm(request.POST or None)

    if request.method == "POST":

        if form.is_valid():

            role = form.cleaned_data["role"]
            username = form.cleaned_data["username"]
            password = form.cleaned_data["password"]
            profile = form.cleaned_data["profile"]

            try:

                with transaction.atomic():

                    profile = type(profile).objects.select_for_update().get(
                        pk=profile.pk
                    )

                    if profile.user_id:
                        raise ValueError(
                            "Account already exists."
                        )

                    if role == "student":

                        if profile.status != "registered":
                            raise ValueError(
                                "Student is not registered."
                            )

                        if profile.registration_no != username:
                            raise ValueError(
                                "Registration number has changed."
                            )

                    elif not profile.is_active:
                        raise ValueError(
                            "Teacher is inactive."
                        )

                    user = User.objects.create_user(
                        username=username,
                        password=password
                    )

                    group, created = Group.objects.get_or_create(
                        name=role.capitalize()
                    )

                    user.groups.add(group)

                    profile.user = user

                    profile.save(
                        update_fields=["user"]
                    )

                messages.success(
                    request,
                    f"Account created for {username}."
                )

                return redirect("create_account")

            except (IntegrityError, ValueError):

                form.add_error(
                    None,
                    "Account could not be created. "
                    "Check the profile and username."
                )

    context = {
        "form": form,

        "students": Student.objects.filter(
            user__isnull=True,
            status="registered"
        ).exclude(
            registration_no__isnull=True
        ).exclude(
            registration_no=""
        ).order_by("full_name"),

        "teachers": Teacher.objects.filter(
            user__isnull=True,
            is_active=True
        ).order_by("name"),
    }

    return render(
        request,
        "accounts/create_account.html",
        context
    )



@never_cache
@login_required(login_url="login_view")
def change_password(request):

    if get_user_role(request.user) is None:
        raise PermissionDenied

    form = PasswordChangeForm(
        request.user,
        request.POST or None
    )

    if request.method == "POST":

        if form.is_valid():

            user = form.save()

            update_session_auth_hash(
                request,
                user
            )

            messages.success(
                request,
                "Password changed successfully."
            )

            return redirect("change_password")

    return render(
        request,
        "login_new/change_password.html",
        {"form": form}
    )





# dash board 
def pre_dash(request):
    return render(request, 'pre_dash.html')



@never_cache
@admin_required
def dashboard(request):

    context = {
        "total_students": Student.objects.count(),

        "registered_students": Student.objects.filter(
            status="registered"
        ).count(),

        "total_teachers": Teacher.objects.filter(
            is_active=True
        ).count(),

        "total_classes": StudentClass.objects.count(),

        "total_notices": Notice.objects.count(),

        "total_accounts": User.objects.count(),
    }

    return render(
        request,
        "admin/dashboard.html",
        context
    )



# blog views 
def blog_view(request):
    abouts = Blog.objects.all()
    notices = Notice.objects.all()
    teachers = Teacher.objects.all()
    authority = Authority.objects.all()
    images = GalleryImage.objects.order_by('-created_at') 
    context = {
        'principal':teachers.filter(position = "principal").first(),
        'assistance_principal':teachers.filter(position = "Assistant Principal").first(),
        'clerk':teachers.filter(position = "clerk").first(),
        'precident':authority.filter(position = "Precident").first(),
        'accountant':authority.filter(position__icontains = "Accountant").first(),
        'secratory':authority.filter(position__iexact = "Secretary").first(),
        'abouts': abouts,
        'notices':notices,
        'images':images,
        
    }
    return render(request, 'home/blog.html', context)


# about add 
@login_required
def blog_add(request):

    if request.method == 'POST':
        form = BlogCreate(request.POST, request.FILES )
        if form.is_valid():
            form.save()
            return redirect('/')   
    else:
        form = BlogCreate()
  
    return render(request, 'blog/b_add.html', {'form':form})

def blog_list(request):
    blogs = Blog.objects.all()
    return render(request, 'blog/b_list.html',{'blogs':blogs} )

def blog_details(request, id):
    blog  = get_object_or_404(Blog, id=id)
    
    context = {'blog':blog}
    return render(request, 'blog/b_details.html', context )

@login_required
def blog_update(request, id):
    blogs = get_object_or_404(Blog, id=id)
    if request.method == 'POST':
        form = BlogCreate(request.POST, request.FILES, instance=blogs)
        if form.is_valid():
            form.save()
            return redirect('blog_list')   
    else:
        form = BlogCreate(instance=blogs)

    context = {'form':form, "blogs":blogs}

  
    return render(request, 'blog/b_add.html', context)

@login_required
def blog_delete(request, id):
    blog = get_object_or_404(Blog, id=id)
    
    if request.method == "POST":
        blog.delete()
        messages.success(request, f"Blog '{blog.title}' deleted successfully!")
        return redirect("blog_list")
    
    return render(request, 'blog/b_delete.html', {'blog': blog})


    # notice

@login_required
def notice_add(request):
    if request.method == 'POST':
        form = NoticeCreate(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('/')
    else:
        form = NoticeCreate()
    return render(request, 'notice/n_add.html', {'form':form})


def notice_list(request):
    notices = Notice.objects.all()
    return render(request, 'notice/n_list.html',{'notices':notices} )



def notice_details(request, id):
    notice  = get_object_or_404(Notice, id=id)
    
    context = {'notice':notice}
    return render(request, 'notice/n_details.html', context )

@login_required
def notice_update(request, id):
    notice = get_object_or_404(Notice, id=id)
    if request.method == 'POST':
        form = NoticeCreate(request.POST, request.FILES, instance=notice)
        if form.is_valid():
            form.save()
            return redirect('notice_list')   
    else:
        form = NoticeCreate(instance=notice)

    context = {'form':form, "notice":notice}

  
    return render(request, 'notice/n_add.html', context) 

@login_required
def notice_delete(request, id):
    notice = get_object_or_404(Notice, id=id)
    
    if request.method == "POST":
        notice.delete()
        messages.success(request, f"notice '{notice.title}' deleted successfully!")
        return redirect("notice_list")
    
    return render(request, 'notice/n_delete.html', {'notice': notice})


#blog 
@login_required
def teacher_list(request):
    teachers = Teacher.objects.all()
    return render(request, 'teacher/t_list.html',{'teachers':teachers} )

@login_required
def teacher_add(request):
    if request.method == 'POST':
        form = TeacherCreate(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('teacher_list')
    else:
        form = TeacherCreate()
    return render(request, 'teacher/t_add.html', {'form':form})

def teacher_details(request, id):
    teacher  = get_object_or_404(Teacher, id=id)
    
    context = {'teacher':teacher}
    return render(request, 'teacher/t_details.html', context )

@login_required
def teacher_update(request, id):
    teacher = get_object_or_404(Teacher, id=id)
    if request.method == 'POST':
        form = TeacherCreate(request.POST, request.FILES, instance=teacher)
        if form.is_valid():
            form.save()
            return redirect('teacher_list')   
    else:
        form = TeacherCreate(instance=teacher)

    context = {'form':form, "teacher":teacher}
    return render(request, 'teacher/t_add.html', context )


# authority

@login_required
def authority_add(request):
    if request.method == 'POST':
        form = AuthorityCreate(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('/')
    else:
        form = AuthorityCreate()
    return render(request, 'authority/a_add.html', {'form':form})


def authority_list(request):
    authorities = Authority.objects.all()
    return render(request, 'authority/a_list.html',{'authorities':authorities} )


def authority_details(request, id):
    authority  = get_object_or_404(Authority, id=id)
    
    context = {'authority':authority}
    return render(request, 'authority/a_details.html', context )

@login_required
def authority_update(request, id):
    authority = get_object_or_404(Authority, id=id)
    if request.method == 'POST':
        form = AuthorityCreate(request.POST, request.FILES, instance=authority)
        if form.is_valid():
            form.save()
            return redirect('authority_list')   
    else:
        form = AuthorityCreate(instance=authority)

    context = {'form':form, "authority":authority}
    return render(request, 'authority/a_add.html', context )

def student_details(request, student_id):

    student = get_object_or_404(Student, id=student_id)
    
    return render(request, 'student/student_details.html',{"student":student} )



@login_required
def student_list(request):

    search_query = request.GET.get("search", "").strip()
    selected_class = request.GET.get("student_class", "")
    selected_programme = request.GET.get("programme", "")
    selected_status = request.GET.get("status", "")

    all_students = Student.objects.all()

    students = all_students.select_related("student_class")

    # Statistics
    total_students = all_students.count()

    registered_students = all_students.filter(
        status="registered"
    ).count()

    draft_students = all_students.filter(
        status="draft"
    ).count()

    tc_students = all_students.filter(
        status="tc"
    ).count()

    madrasah_students = all_students.filter(
        programme="madrasah"
    ).count()

    coaching_students = all_students.filter(
        programme="coaching"
    ).count()

    # Search
    if search_query:
        students = students.filter(
            Q(full_name__icontains=search_query) |
            Q(adhaar_number__icontains=search_query) |
            Q(class_roll__icontains=search_query) |
            Q(registration_no__icontains=search_query) |
            Q(admission_no__icontains=search_query)
        )

    # Programme Filter
    if selected_programme in ["madrasah", "coaching"]:
        students = students.filter(
            programme=selected_programme
        )

    # Class Filter
    if selected_class.isdigit():
        students = students.filter(
            student_class_id=selected_class
        )

    # Status Filter
    if selected_status in [
        "registered",
        "draft",
        "tc",
        "inactive"
    ]:
        students = students.filter(
            status=selected_status
        )

    context = {
        "students": students,

        # Filters
        "search_query": search_query,
        "selected_class": selected_class,
        "selected_programme": selected_programme,
        "selected_status": selected_status,

        "student_class": StudentClass.objects.all(),
        "programme_choices": Student.PROGRAMME_CHOICES,

        # Statistics
        "total_students": total_students,
        "registered_students": registered_students,
        "draft_students": draft_students,
        "tc_students": tc_students,
        "madrasah_students": madrasah_students,
        "coaching_students": coaching_students,
        "total_classes": StudentClass.objects.count(),
    }

    return render(request, "student/list.html", context)


@login_required
def student_update(request, id):
    student = get_object_or_404(Student, id=id)

    if request.method == "POST":
        form = StudentForm(request.POST, request.FILES, instance=student)
        if form.is_valid():
            form.save()
            return redirect("student_list")
    else:
        form = StudentForm(instance=student)

    return render(request, "student/add.html", {
        "form": form,
    })


@login_required
def student_add(request):
    if request.method == "POST":
        form = StudentForm(request.POST, request.FILES)

        if form.is_valid():
            form.save()
            return redirect("student_list")

        print(form.errors)          # ← এটা যোগ করো
        print(request.POST)         # ← এটাও যোগ করো

    else:
        form = StudentForm()

    return render(request, "student/add.html", {"form": form})


#class
@login_required

def class_add(request):

    if request.method == "POST":

        name = request.POST.get("name", "").strip().upper()

        if not name:
            messages.error(request, "Class name is required.")

        elif StudentClass.objects.filter(name__iexact=name).exists():
            messages.error(request, f'"{name}" already exists.')

        else:
            StudentClass.objects.create(name=name)
            messages.success(request, f'"{name}" added successfully.')
            return redirect("class_add")

    context = {
        "classes": StudentClass.objects.values("name")
    }

    return render(request, "classes/c_add.html", context)


# image add
@login_required
def image_add(request):
    if request.method == "POST":
        form = GalleryImageForm(request.POST, request.FILES)

        if form.is_valid():
            form.save()
            return redirect("image_list")
    else:
        form = GalleryImageForm()

    return render(request, "image/image_add.html", {"form": form})


@login_required
def image_update(request, id):
    image = get_object_or_404(GalleryImage, id=id)
    if request.method == "POST":
        form = GalleryImageForm(request.POST, request.FILES, instance=image)

        if form.is_valid():
            form.save()
            return redirect("image_list")
    else:
        form = GalleryImageForm(instance=image)

    return render(request, "image/image_add.html", {"form": form})

@login_required
def image_delete(request, id):
    image = get_object_or_404(GalleryImage, id=id)

    if request.method == "POST":
        image.delete()
        return redirect("image_list")

    return render(request,"image/image_delete.html",{"image": image})


def image_list(request):
    images = GalleryImage.objects.order_by("-created_at")
    return render(request,"image/image_list.html",{"images": images})


# library 
@login_required
def library_create(request):
    form = LibraryCreate(request.POST or None, request.FILES or None)

    if request.method == "POST":
        if form.is_valid():
            form.save()
            return redirect("library_list")

    return render(request, "library/book_add.html", {"form": form})

def library_list(request):
    books = Library.objects.all()
    return render(request, "library/book_list.html", {"books": books})

@login_required
def library_update(request, id):
    book = get_object_or_404(Library, id=id)

    form = LibraryCreate(
        request.POST or None,
        request.FILES or None,
        instance=book
    )

    if request.method == "POST":
        if form.is_valid():
            form.save()
            return redirect("library_list")

    return render(request, "library/book_add.html", {"form": form})

@login_required
def library_delete(request, pk):
    book = get_object_or_404(Library, pk=pk)
    book.delete()
    return redirect("library_list")

@login_required
def document_create(request):
    form = MadrasahDocumentForm(request.POST or None, request.FILES or None)

    if request.method == "POST":
        if form.is_valid():
            form.save()
            return redirect("document_list")

    return render(request, "dashboard/document/document_form.html", {"form": form})

def document_list(request):
    documents = MadrasahDocuments.objects.all()
    return render(request, "dashboard/document/document_list.html", {"documents": documents})


@login_required
def document_update(request, pk):
    document = get_object_or_404(MadrasahDocuments, pk=pk)

    form = MadrasahDocumentForm(
        request.POST or None,
        request.FILES or None,
        instance=document
    )

    if request.method == "POST":
        if form.is_valid():
            form.save()
            return redirect("document_list")

    return render(request, "dashboard/document/document_form.html", {"form": form})


@login_required
def document_delete(request, pk):
    document = get_object_or_404(MadrasahDocuments, pk=pk)
    document.delete()
    return redirect("document_list")


def principal_message(request):
    message = PrincipalMessage.objects.first()

    form = PrincipalMassegeForm(
        request.POST or None,
        request.FILES or None,
        instance=message
    )

    if request.method == "POST":
        if form.is_valid():
            form.save()
            return redirect("principal_message")

    return render(request, "dashboard/principal/principal_form.html", {"form": form})


def madrasah_information(request):
    info = MadrasahInformation.objects.first()

    form = MadrasahInformationForm(
        request.POST or None,
        request.FILES or None,
        instance=info
    )

    if request.method == "POST":
        if form.is_valid():
            form.save()
            return redirect("about_list")

    return render(request, "about/about_add.html", {"form": form})


def madrasah_information_list(request):
   
    info = MadrasahInformation.objects.first()

    return render( request,"about/about_list.html",{"madrasah_info": info})



def routine_list(request):
    routines = Routine.objects.select_related(
        "teacher",
        "student_class"
    ).order_by("student_class", "period")

    return render(request,"routine/rotine_list.html",{"routines": routines})

@login_required
def routine_create(request):

    if request.method == "POST":

        class_id = request.POST.get("student_class")

        subjects = request.POST.getlist("subject[]")
        teachers = request.POST.getlist("teacher[]")
        periods = request.POST.getlist("period[]")

        for subject_name, teacher_id, period in zip(subjects, teachers, periods):

            if not subject_name.strip():
                continue

            # Subject তৈরি করবে (আগে থাকলে সেটাই নেবে)
            subject, created = Subject.objects.get_or_create(
                student_class_id=class_id,
                name=subject_name.strip()
            )

            Routine.objects.create(
                student_class_id=class_id,
                subject=subject,
                teacher_id=teacher_id,
                period=period,
            )

        messages.success(request, "Routine added successfully.")
        return redirect("routine_list")

    return render(request, "routine/assign.html", {
        "classes": StudentClass.objects.all(),
        "teachers": Teacher.objects.all(),
    })



# @login_required
# def routine_edit(request, id):

#     routine = get_object_or_404(Routine, id=id)

#     if request.method == "POST":

#         class_id = request.POST.get("student_class")
#         subject_name = request.POST.get("subject")
#         teacher_id = request.POST.get("teacher")
#         period = request.POST.get("period")

#         subject, created = Subject.objects.get_or_create(
#             student_class_id=class_id,
#             name=subject_name.strip()
#         )

#         routine.student_class_id = class_id
#         routine.subject = subject
#         routine.teacher_id = teacher_id
#         routine.period = period

#         routine.save()

#         messages.success(request, "Routine updated successfully.")
#         return redirect("routine_list")

#     context = {
#         "routine": routine,
#         "classes": StudentClass.objects.all(),
#         "teachers": Teacher.objects.all(),
#     }

#     return render(request, "routine/edit.html", context)

# @login_required
def routine_delete(request, pk):

    routine = get_object_or_404(Routine, pk=pk)

    if request.method == "POST":
        routine.delete()
        messages.success(request, "Routine deleted successfully.")
        return redirect("routine_list")

    return render(
        request,
        "routine/routine_delete.html",
        {
            "routine": routine,
        }
    )

# student admit
@login_required
def student_admit(request):
    
    students = Student.objects.select_related("student_class")

    q = request.GET.get("q")
    student_class = request.GET.get("student_class")
    status = request.GET.get("status")

    if q:
        students = students.filter(
            Q(full_name__icontains=q) 
              
        )

    if student_class:
        students = students.filter(student_class_id=student_class)

    

    context = {
        "student_list": students,
        "classes": StudentClass.objects.all(),
    }

    return render(request, "download_panel/stu_list.html", context)

@login_required
def student_admit_card(request, pk):
    student = get_object_or_404(Student, pk=pk)

    return render(
        request,
        "admit/admit.html",
        {
            "student": student
        }
    )


@login_required
def bulk_admit_card(request):

    if request.method == "POST":

        ids = request.POST.getlist("student_ids")

        students = Student.objects.filter(id__in=ids)

        return render(
            request,
            "admit/bulk_admit.html",
            {
                "students": students
            }
        )
    

@login_required
def student_register(request, pk):
    student = get_object_or_404(Student, pk=pk)

    if request.method == "POST":

        student.blood_group = request.POST.get("blood_group")
        student.contact = request.POST.get("contact")
        student.previous_class = request.POST.get("previous_class")

        # Session আগে থেকেই Student-এ আছে
        if not student.session:
            student.session = "2026-27"

        student.admission_no = generate_admission_number(student.session)
        student.registration_no = generate_registration_number()
        student.registration_date = timezone.now().date()
        student.status = "registered"

        student.save()

        return redirect("student_list")

    return render(
        request,
        "admit/registration.html",
        {"student": student}
    )

def add_marks(request, student_id):

    student = Student.objects.get(id=student_id)

    term = request.GET.get("term", "HY")

    subjects = Subject.objects.filter(
        student_class=student.student_class
    )

    marks = StudentMark.objects.filter(
        student=student,
        term=term
    )

    mark_dict = {
        mark.subject_id: mark.obtain_mark
        for mark in marks
    }

    # প্রতিটি Subject-এর সাথে obtain_mark যোগ করছি
    for subject in subjects:
        subject.obtain = mark_dict.get(subject.id, "")

    if request.method == "POST":

        term = request.POST.get("term")

        for subject in subjects:

            obtain = request.POST.get(f"mark_{subject.id}")

            StudentMark.objects.update_or_create(
                student=student,
                subject=subject,
                term=term,
                defaults={
                    "full_mark": 50,
                    "pass_mark": 17,
                    "obtain_mark": obtain,
                }
            )

        messages.success(request, "Marks saved successfully.")
        return redirect("student_admit")

    return render(request, "marksheet/marksheet.html", {
        "student": student,
        "subjects": subjects,
        "term": term,
    })


def assign_teacher(request):

    classes = StudentClass.objects.all()
    teachers = Teacher.objects.all()

    if request.method == "POST":

        class_ids = request.POST.getlist("student_class[]")
        subjects = request.POST.getlist("subject[]")
        teacher_ids = request.POST.getlist("teacher[]")
        periods = request.POST.getlist("period[]")

        for class_id, subject_name, teacher_id, period in zip(
            class_ids,
            subjects,
            teacher_ids,
            periods,
        ):

            student_class = StudentClass.objects.get(id=class_id)

            subject, created = Subject.objects.get_or_create(
                student_class=student_class,
                name=subject_name
            )

            Routine.objects.update_or_create(
                student_class=student_class,
                period=period,
                defaults={
                    "teacher_id": teacher_id,
                    "subject": subject,
                }
            )
            
    return render(request, "assign.html", {
        "classes": classes,
        "teachers": teachers,
    })



def student_id_card(request, student_id):

    student = get_object_or_404(
        Student.objects.select_related("student_class"),
        pk=student_id
    )

    context = {
        "student": student,
    }

    return render(
        request,
        "id_card/card_design_2.html",
        context
    )



def bulk_student_id_cards(request):

    classes = StudentClass.objects.all().order_by("id")

    class_id = request.GET.get("class_id", "").strip()

    selected_class = None
    students = []
    pages = []

    if class_id:

        if not class_id.isdecimal():
            raise Http404("Invalid Class ID")

        selected_class = get_object_or_404(
            StudentClass,
            pk=int(class_id)
        )

        students = list(
            Student.objects.filter(
                student_class=selected_class
            )
            .select_related("student_class")
            .order_by("class_roll", "full_name")
        )

        # 8 Cards Per A4 Page
        cards_per_page = 8

        pages = [
            students[i:i + cards_per_page]
            for i in range(0, len(students), cards_per_page)
        ]

    context = {
        "classes": classes,
        "selected_class": selected_class,
        "pages": pages,
        "total_students": len(students),
    }

    return render(
        request,
        "id_card/bulk_print.html",
        context
    )



# tc section 


@staff_member_required(login_url="login_view")
def tc_issue(request, student_id):

    student = get_object_or_404(Student, pk=student_id)

    existing_tc = TransferCertificate.objects.filter(
        student=student
    ).first()

    if existing_tc:
        return redirect("tc_print", tc_id=existing_tc.id)

    if student.status != "registered":
        messages.error(
            request,
            "Only registered students can receive TC."
        )
        return redirect("student_list")

    if request.method == "POST":

        with transaction.atomic():

            student = Student.objects.select_for_update().get(
                pk=student_id
            )

            existing_tc = TransferCertificate.objects.filter(
                student=student
            ).first()

            if existing_tc:
                return redirect(
                    "tc_print",
                    tc_id=existing_tc.id
                )

            if student.status != "registered":
                messages.error(request, "Student is not registered.")
                return redirect("student_list")

            today = timezone.localdate()

            tc = TransferCertificate.objects.create(
                student=student,
                tc_no=f"TC/{today.year}/{student.pk:04d}",
                last_class=student.student_class.name,
                issue_date=today
            )

            student.status = "tc"
            student.save(update_fields=["status"])

        messages.success(
            request,
            "Transfer Certificate issued successfully."
        )

        return redirect("tc_print", tc_id=tc.id)

    return render(request, "tc/issue.html", {
        "student": student
    })




@staff_member_required(login_url="login_view")
def tc_list(request):

    search = request.GET.get("search", "").strip()
    selected_class = request.GET.get("student_class", "")

    certificates = TransferCertificate.objects.select_related(
        "student",
        "student__student_class"
    ).order_by("-created_at")

    if search:
        certificates = certificates.filter(
            Q(tc_no__icontains=search) |
            Q(student__full_name__icontains=search) |
            Q(student__admission_no__icontains=search) |
            Q(student__registration_no__icontains=search)
        )

    if selected_class:
        certificates = certificates.filter(
            last_class=selected_class
        )

    context = {
        "certificates": certificates,
        "search": search,
        "selected_class": selected_class,
        "classes": StudentClass.objects.all(),
        "total_tc": TransferCertificate.objects.count(),
    }

    return render(request, "tc/list.html", context)



@staff_member_required(login_url="login_view")
def tc_print(request, tc_id):

    tc = get_object_or_404(
        TransferCertificate.objects.select_related(
            "student",
            "student__student_class"
        ),
        pk=tc_id
    )

    madrasah = MadrasahInformation.objects.first()

    context = {
        "tc": tc,
        "student": tc.student,
        "madrasah": madrasah,
    }

    return render(
        request,
        "tc/certificate.html",
        context
    )




# fees section

# ======================================================
# FEES HELPER FUNCTIONS
# ======================================================

def get_fee_filters(request):

    data = (
        request.POST
        if request.method == "POST"
        else request.GET
    )

    classes = StudentClass.objects.all().order_by("id")

    class_id = data.get("student_class")

    selected_class = None

    if class_id and class_id.isdigit():

        selected_class = classes.filter(
            pk=class_id
        ).first()

    month = timezone.localdate().replace(day=1)

    month_form = FeeMonthForm({
        "month": data.get("month") or month.strftime("%Y-%m")
    })

    if not month_form.is_valid():

        raise ValidationError("Invalid month selected.")

    month = month_form.cleaned_data["month"]

    if month > timezone.localdate().replace(day=1):

        raise ValidationError(
            "Future month selection is not allowed."
        )

    return classes, selected_class, month


def fee_page_redirect(
    url_name,
    student_class,
    month
):

    query = urlencode({
        "student_class": student_class.pk,
        "month": month.strftime("%Y-%m")
    })

    return redirect(
        f"{reverse(url_name)}?{query}"
    )



# ======================================================
# FEES DASHBOARD
# ======================================================

@staff_member_required(login_url="login_view")
@require_safe
def fees_dashboard(request):

    current_month = timezone.localdate().replace(day=1)

    monthly_fees = MonthlyFee.objects.filter(
        month=current_month
    )

    total_fees = monthly_fees.aggregate(
        total=Sum("amount")
    )["total"] or Decimal("0.00")

    total_paid = FeePaymentItem.objects.filter(
        monthly_fee__month=current_month
    ).aggregate(
        total=Sum("amount")
    )["total"] or Decimal("0.00")

    total_due = total_fees - total_paid

    total_students = Student.objects.filter(
        status="registered"
    ).count()

    today_collection = FeePaymentItem.objects.filter(
        payment__payment_date=timezone.localdate()
    ).aggregate(
        total=Sum("amount")
    )["total"] or Decimal("0.00")

    recent_payments = FeePayment.objects.select_related(
        "student"
    ).order_by("-created_at")[:10]

    class_reports = []

    classes = StudentClass.objects.all()

    for student_class in classes:

        summary = get_class_fee_summary(
            student_class,
            current_month
        )

        class_reports.append({
            "student_class": student_class,
            "total_students": summary["total_students"],
            "total_fees": summary["total_fees"],
            "total_paid": summary["total_paid"],
            "total_due": summary["total_due"],
        })

    context = {
        "current_month": current_month,
        "total_students": total_students,
        "total_fees": total_fees,
        "total_paid": total_paid,
        "total_due": total_due,
        "today_collection": today_collection,
        "recent_payments": recent_payments,
        "class_reports": class_reports,
    }

    return render(
        request,
        "fees/dashboard.html",
        context
    )


# ======================================================
# CLASS-WISE STUDENT FEES SETUP
# ======================================================

@staff_member_required(login_url="login_view")
def student_fees_setup(request):

    try:

        classes, selected_class, month = get_fee_filters(
            request
        )

    except ValidationError as error:

        messages.error(request, " ".join(error.messages))

        return redirect("student_fees_setup")

    students = Student.objects.none()

    if selected_class:

        students = Student.objects.filter(
            student_class=selected_class,
            status="registered"
        ).order_by("class_roll")

    if request.method == "POST":

        if not selected_class:

            messages.error(
                request,
                "Please select a class."
            )

            return redirect("student_fees_setup")

        saved_count = 0

        try:

            with transaction.atomic():

                for student in students.order_by("pk"):

                    amount = request.POST.get(
                        f"fee_{student.pk}"
                    )

                    # Blank means skip this student
                    if amount is None or not amount.strip():

                        continue

                    form = StudentFeeStructureForm({
                        "monthly_amount": amount,
                        "effective_from": month.strftime("%Y-%m")
                    })

                    if not form.is_valid():

                        raise ValidationError(
                            f"Invalid fee for {student.full_name}: "
                            f"{form.errors.as_text()}"
                        )

                    set_student_monthly_fee(
                        student=student,
                        amount=form.cleaned_data["monthly_amount"],
                        effective_from=form.cleaned_data["effective_from"]
                    )

                    saved_count += 1

            messages.success(
                request,
                f"Fees saved for {saved_count} students."
            )

        except ValidationError as error:

            messages.error(
                request,
                " ".join(error.messages)
            )

        return fee_page_redirect(
            "student_fees_setup",
            selected_class,
            month
        )

    rows = []

    for student in students:

        structure = get_applicable_fee_structure(
            student,
            month
        )

        rows.append({
            "student": student,
            "monthly_amount": (
                structure.monthly_amount
                if structure
                else None
            ),
            "is_configured": structure is not None,
            "effective_from": (
                structure.effective_from
                if structure
                else None
            ),
        })

    context = {
        "classes": classes,
        "selected_class": selected_class,
        "month": month,
        "rows": rows,
    }

    return render(
        request,
        "fees/setup.html",
        context
    )


# ======================================================
# CLASS-WISE FEES COLLECTION
# ======================================================

@staff_member_required(login_url="login_view")
def class_fees_collection(request):

    try:

        classes, selected_class, month = get_fee_filters(
            request
        )

    except ValidationError as error:

        messages.error(request, " ".join(error.messages))

        return redirect("class_fees_collection")

    if request.method == "POST":

        if not selected_class:

            messages.error(
                request,
                "Please select a class."
            )

            return redirect("class_fees_collection")

        if request.POST.get("action") == "generate":

            try:

                count = generate_class_monthly_fees(
                    selected_class,
                    month
                )

                messages.success(
                    request,
                    f"{count} monthly fee records generated."
                )

            except ValidationError as error:

                messages.error(
                    request,
                    " ".join(error.messages)
                )

        return fee_page_redirect(
            "class_fees_collection",
            selected_class,
            month
        )

    rows = []
    not_configured = []
    not_generated = []

    total_fees = Decimal("0.00")
    total_paid = Decimal("0.00")
    total_due = Decimal("0.00")
    total_previous_due = Decimal("0.00")

    if selected_class:

        students = Student.objects.filter(
            student_class=selected_class,
            status="registered"
        ).order_by("class_roll")

        for student in students:

            structure = get_applicable_fee_structure(
                student,
                month
            )

            if not structure:

                not_configured.append(student)

            elif not MonthlyFee.objects.filter(
                student=student,
                month=month
            ).exists():

                not_generated.append(student)

        summary = get_class_fee_summary(
            selected_class,
            month
        )

        total_fees = summary["total_fees"]
        total_paid = summary["total_paid"]
        total_due = summary["total_due"]

        for row in summary["rows"]:

            fee = row["fee"]
            student = row["student"]

            previous_due = get_previous_due(
                student,
                month
            )

            oldest_due = get_oldest_unpaid_fee(
                student
            )

            is_locked = previous_due > 0

            total_previous_due += previous_due

            rows.append({
                "student": student,
                "fee": fee,
                "paid_amount": row["paid_amount"],
                "due_amount": row["due_amount"],
                "previous_due": previous_due,
                "oldest_due": oldest_due,
                "is_locked": is_locked,
                "status": row["status"],
                "can_collect": (
                    not is_locked
                    and row["due_amount"] > 0
                    and student.status in ["registered", "tc"]
                ),
            })

    context = {
        "classes": classes,
        "selected_class": selected_class,
        "month": month,
        "rows": rows,

        "not_configured": not_configured,
        "not_generated": not_generated,

        "total_fees": total_fees,
        "total_paid": total_paid,
        "total_due": total_due,
        "total_previous_due": total_previous_due,

        "payment_form": FeeCollectionForm(),
    }

    return render(
        request,
        "fees/collection.html",
        context
    )


# ======================================================
# COLLECT STUDENT FEE
# ======================================================

@staff_member_required(login_url="login_view")
@require_POST
def collect_fee(request, fee_id):

    monthly_fee = get_object_or_404(
        MonthlyFee,
        pk=fee_id
    )

    form = FeeCollectionForm(request.POST)

    if form.is_valid():

        try:

            payment = collect_student_fee(
                monthly_fee=monthly_fee,
                amount=form.cleaned_data["amount"],
                payment_method=form.cleaned_data["payment_method"],
                remarks=form.cleaned_data["remarks"]
            )

            messages.success(
                request,
                f"Rs. {payment.total_amount} collected successfully."
            )

            if request.POST.get("print_receipt") == "1":

                return redirect(
                    "fee_receipt",
                    payment_id=payment.pk
                )

        except ValidationError as error:

            messages.error(
                request,
                " ".join(error.messages)
            )

    else:

        messages.error(
            request,
            form.errors.as_text()
        )

    if request.POST.get("source") == "history":

        return redirect(
            "student_fee_history",
            student_id=monthly_fee.student_id
        )

    return fee_page_redirect(
        "class_fees_collection",
        monthly_fee.student_class,
        monthly_fee.month
    )


# ======================================================
# MONTHLY FEES REPORT
# ======================================================

@staff_member_required(login_url="login_view")
@require_safe
def monthly_fees_report(request):

    try:

        classes, selected_class, month = get_fee_filters(
            request
        )

    except ValidationError as error:

        messages.error(request, " ".join(error.messages))

        return redirect("monthly_fees_report")

    context = {
        "classes": classes,
        "selected_class": selected_class,
        "month": month,
        "rows": [],
        "total_students": 0,
        "total_fees": Decimal("0.00"),
        "total_paid": Decimal("0.00"),
        "total_due": Decimal("0.00"),
        "not_configured": [],
        "not_generated": [],
    }

    if selected_class:

        summary = get_class_fee_summary(
            selected_class,
            month
        )

        context.update(summary)

        students = Student.objects.filter(
            student_class=selected_class,
            status="registered"
        )

        for student in students:

            if not get_applicable_fee_structure(
                student,
                month
            ):

                context["not_configured"].append(student)

            elif not MonthlyFee.objects.filter(
                student=student,
                month=month
            ).exists():

                context["not_generated"].append(student)

    return render(
        request,
        "fees/report.html",
        context
    )



# ======================================================
# MONTHLY FEES REPORT PRINT
# ======================================================

@staff_member_required(login_url="login_view")
@require_safe
def monthly_fees_report_print(request):

    try:

        classes, selected_class, month = get_fee_filters(
            request
        )

    except ValidationError as error:

        messages.error(request, " ".join(error.messages))

        return redirect("monthly_fees_report")

    if not selected_class:

        messages.error(
            request,
            "Please select a class."
        )

        return redirect("monthly_fees_report")

    # Prevent incomplete report printing
    students = Student.objects.filter(
        student_class=selected_class,
        status="registered"
    )

    for student in students:

        structure = get_applicable_fee_structure(
            student,
            month
        )

        if not structure or not MonthlyFee.objects.filter(
            student=student,
            month=month
        ).exists():

            messages.error(
                request,
                "Complete fee setup and monthly generation "
                "before printing the report."
            )

            return fee_page_redirect(
                "monthly_fees_report",
                selected_class,
                month
            )

    summary = get_class_fee_summary(
        selected_class,
        month
    )

    madrasah = MadrasahInformation.objects.first()

    context = {
        "madrasah": madrasah,
        "selected_class": selected_class,
        "month": month,
        "print_date": timezone.localdate(),
    }

    context.update(summary)

    return render(
        request,
        "fees/report_print.html",
        context
    )



# ======================================================
# INDIVIDUAL STUDENT FEE HISTORY
# ======================================================

@staff_member_required(login_url="login_view")
def student_fee_history(request, student_id):

    student = get_object_or_404(
        Student,
        pk=student_id
    )

    if request.method == "POST":

        if request.POST.get("action") == "generate":

            try:

                generate_student_monthly_fees(
                    student,
                    timezone.localdate()
                )

                messages.success(
                    request,
                    "Monthly fees generated successfully."
                )

            except ValidationError as error:

                messages.error(
                    request,
                    " ".join(error.messages)
                )

        return redirect(
            "student_fee_history",
            student_id=student.pk
        )

    monthly_fees = MonthlyFee.objects.filter(
        student=student
    ).order_by("month")

    payments = FeePayment.objects.filter(
        student=student
    ).prefetch_related(
        "items__monthly_fee"
    ).order_by("-created_at")

    fee_structures = StudentFeeStructure.objects.filter(
        student=student
    ).order_by("-effective_from")

    oldest_due = get_oldest_unpaid_fee(student)

    rows = []

    total_fees = Decimal("0.00")
    total_paid = Decimal("0.00")
    total_due = Decimal("0.00")

    for fee in monthly_fees:

        paid = fee.paid_amount
        due = fee.amount - paid

        total_fees += fee.amount
        total_paid += paid
        total_due += due

        rows.append({
            "fee": fee,
            "paid_amount": paid,
            "due_amount": due,
            "status": fee.status,
            "is_locked": (
                oldest_due is not None
                and oldest_due.month < fee.month
            ),
            "can_collect": (
                oldest_due is not None
                and oldest_due.pk == fee.pk
                and student.status in ["registered", "tc"]
            ),
        })

    context = {
        "student": student,
        "rows": rows,
        "payments": payments,
        "fee_structures": fee_structures,
        "oldest_due": oldest_due,

        "total_fees": total_fees,
        "total_paid": total_paid,
        "total_due": total_due,

        "payment_form": FeeCollectionForm(),
    }

    return render(
        request,
        "fees/student_history.html",
        context
    )



# ======================================================
# FEE PAYMENT MONEY RECEIPT
# ======================================================

@staff_member_required(login_url="login_view")
@require_safe
def fee_receipt(request, payment_id):

    payment = get_object_or_404(
        FeePayment.objects.select_related("student"),
        pk=payment_id
    )

    items = payment.items.select_related(
        "monthly_fee",
        "monthly_fee__student_class"
    ).order_by("monthly_fee__month")

    madrasah = MadrasahInformation.objects.first()

    context = {
        "madrasah": madrasah,
        "payment": payment,
        "student": payment.student,
        "items": items,
        "total_amount": payment.total_amount,
    }

    return render(
        request,
        "fees/receipt.html",
        context
    )






# ==========================================
# PUBLIC ABOUT PAGE
# ==========================================

def about_view(request):

    # All Active Teaching & Non-Teaching Staff
    staffs = Teacher.objects.filter(
        is_active=True
    ).order_by('name')

    # All Active Managing Authorities
    authorities = Authority.objects.filter(
        is_active=True
    ).order_by('name')

    # Template Context
    context = {
        'staffs': staffs,
        'authorities': authorities,
    }

    return render(request, 'home/about.html', context)




# ==========================================
# CONTACT PAGE
# ==========================================

def contact_view(request):
    return render(request, 'home/contact.html')



# ==========================================
# ACADEMICS PAGE
# ==========================================

def academics_view(request):
    return render(request, 'home/academics.html')




# ======================================================
# ONLINE ADMISSION SYSTEM
# ======================================================

def get_admission_settings():

    return AdmissionSettings.objects.order_by(
        "-session"
    ).first()


def get_admission_availability(settings):

    if not settings:
        return False, False

    today = timezone.localdate()

    if settings.start_date and today < settings.start_date:
        return False, False

    if settings.end_date and today > settings.end_date:
        return False, False

    return (
        settings.madrasah_open,
        settings.coaching_open,
    )


# ======================================================
# PUBLIC ADMISSION FORM
# ======================================================

@never_cache
@csrf_protect
@require_http_methods(["GET", "POST"])
def online_admission_view(request):

    settings = get_admission_settings()

    madrasah_open, coaching_open = (
        get_admission_availability(settings)
    )

    admission_open = (
        madrasah_open or coaching_open
    )

    form = AdmissionApplicationForm(
        request.POST if request.method == "POST" else None
    )

    # Available programme choices

    programme_choices = [
        ("", "শিক্ষা বিভাগ নির্বাচন করুন"),
    ]

    if madrasah_open:

        programme_choices.append(
            ("madrasah", "মাদ্রাসা শিক্ষা বিভাগ")
        )

    if coaching_open:

        programme_choices.append(
            ("coaching", "স্কুল কোচিং বিভাগ")
        )

    form.fields["programme"].choices = (
        programme_choices
    )

    # ==================================================
    # APPLICATION SUBMISSION
    # ==================================================

    if request.method == "POST":

        if not admission_open:

            form.add_error(
                None,
                "বর্তমানে অনলাইন ভর্তি বন্ধ রয়েছে।"
            )

        elif form.is_valid():

            programme = form.cleaned_data["programme"]

            with transaction.atomic():

                # Recheck admission settings before saving

                current_settings = (
                    AdmissionSettings.objects
                    .select_for_update()
                    .filter(pk=settings.pk)
                    .first()
                )

                current_madrasah, current_coaching = (
                    get_admission_availability(
                        current_settings
                    )
                )

                programme_open = (
                    (
                        programme == "madrasah"
                        and current_madrasah
                    )
                    or
                    (
                        programme == "coaching"
                        and current_coaching
                    )
                )

                if not programme_open:

                    form.add_error(
                        None,
                        "নির্বাচিত বিভাগে বর্তমানে "
                        "ভর্তি বন্ধ রয়েছে।"
                    )

                else:

                    # Check duplicate application

                    duplicate = (
                        AdmissionApplication.objects.filter(
                            session=current_settings.session,
                            programme=programme,
                            full_name__iexact=(
                                form.cleaned_data["full_name"]
                            ),
                            date_of_birth=(
                                form.cleaned_data["date_of_birth"]
                            ),
                            contact=(
                                form.cleaned_data["contact"]
                            ),
                        ).exclude(
                            status="rejected"
                        ).exists()
                    )

                    if duplicate:

                        form.add_error(
                            None,
                            "এই শিক্ষার্থীর আবেদন ইতিমধ্যে "
                            "জমা হয়েছে। প্রয়োজনে মাদ্রাসার "
                            "কার্যালয়ে যোগাযোগ করুন।"
                        )

                    else:

                        application = form.save(
                            commit=False
                        )

                        application.session = (
                            current_settings.session
                        )

                        application.status = "pending"

                        application.save()

                        # Allow applicant to view and print
                        # their own submitted application

                        application_ids = request.session.get(
                            "submitted_admission_ids", []
                        )

                        application_ids.append(
                            str(application.application_no)
                        )

                        request.session[
                            "submitted_admission_ids"
                        ] = application_ids

                        return redirect(
                            "admission_success",
                            application_no=(
                                application.application_no
                            )
                        )

    # ==================================================
    # TEMPLATE CONTEXT
    # ==================================================

    context = {

        "form": form,

        "settings": settings,

        "admission_open": admission_open,

        "madrasah_open": madrasah_open,

        "coaching_open": coaching_open,

    }

    return render(
        request,
        "home/admission.html",
        context
    )


# ======================================================
# APPLICATION SUCCESS & PRINT VIEW
# ======================================================

@never_cache
@require_http_methods(["GET"])
def admission_success_view(request, application_no):

    application_ids = request.session.get(
        "submitted_admission_ids", []
    )

    # Protect applicant's personal information

    if str(application_no) not in application_ids:

        raise Http404(
            "Application not found."
        )

    application = get_object_or_404(
        AdmissionApplication,
        application_no=application_no,
    )

    context = {

        "application": application,

    }

    return render(
        request,
        "home/admission-success.html",
        context
    )





# ======================================================
# ADMIN ONLINE ADMISSION DASHBOARD
# ======================================================

@staff_member_required(login_url="login_view")
@never_cache
@require_GET
def admission_dashboard(request):

    applications = AdmissionApplication.objects.all()

    # Dashboard counters

    stats = applications.aggregate(

        total=Count("id"),

        pending=Count(
            "id",
            filter=Q(status="pending")
        ),

        approved=Count(
            "id",
            filter=Q(status="approved")
        ),

        rejected=Count(
            "id",
            filter=Q(status="rejected")
        ),

        madrasah=Count(
            "id",
            filter=Q(programme="madrasah")
        ),

        coaching=Count(
            "id",
            filter=Q(programme="coaching")
        ),

    )

    # ==================================================
    # SEARCH & FILTER
    # ==================================================

    search = request.GET.get("search", "").strip()

    programme = request.GET.get("programme", "")

    status = request.GET.get("status", "")

    session = request.GET.get("session", "")

    if search:

        applications = applications.filter(

            Q(full_name__icontains=search)
            |
            Q(father_name__icontains=search)
            |
            Q(contact__icontains=search)
            |
            Q(application_no__icontains=search)

        )

    if programme in ["madrasah", "coaching"]:

        applications = applications.filter(
            programme=programme
        )

    if status in ["pending", "approved", "rejected"]:

        applications = applications.filter(
            status=status
        )

    if session:

        applications = applications.filter(
            session=session
        )

    # Available academic sessions

    sessions = (
        AdmissionApplication.objects
        .values_list("session", flat=True)
        .distinct()
        .order_by("-session")
    )

    # ==================================================
    # PAGINATION
    # ==================================================

    applications = applications.order_by(
        "-created_at", "-pk"
    )

    paginator = Paginator(applications, 20)

    page_obj = paginator.get_page(
        request.GET.get("page")
    )

    query_params = request.GET.copy()

    query_params.pop("page", None)

    context = {

        "applications": page_obj,

        "page_obj": page_obj,

        "stats": stats,

        "sessions": sessions,

        "search": search,

        "selected_programme": programme,

        "selected_status": status,

        "selected_session": session,

        "filter_query": query_params.urlencode(),

    }

    return render(
        request,
        "admission/admission-list.html",
        context
    )



# ======================================================
# ADMIN APPLICATION DETAILS
# ======================================================

@staff_member_required(login_url="login_view")
@never_cache
@require_GET
def admission_details(request, application_no):

    application = get_object_or_404(

        AdmissionApplication,

        application_no=application_no,

    )

    context = {

        "application": application,

    }

    return render(

        request,

        "admission/admission-details.html",

        context

    )






# ======================================================
# ADMIN APPLICATION STATUS UPDATE
# ======================================================

# ======================================================
# ADMIN APPLICATION STATUS UPDATE
# ======================================================

@staff_member_required(login_url="login_view")
@never_cache
@csrf_protect
@require_POST
def admission_status_update(request, application_no):

    action = request.POST.get("action", "")

    remarks = request.POST.get("remarks", "").strip()

    # ==================================================
    # REMARKS LENGTH VALIDATION
    # ==================================================

    if len(remarks) > 2000:

        messages.error(
            request,
            "Admin remarks cannot exceed 2000 characters."
        )

        return redirect(
            "admission_details",
            application_no=application_no
        )

    # ==================================================
    # ACTION VALIDATION
    # ==================================================

    if action not in ["approve", "reject"]:

        messages.error(
            request,
            "Invalid admission action."
        )

        return redirect(
            "admission_details",
            application_no=application_no
        )

    # ==================================================
    # REJECTION REASON VALIDATION
    # ==================================================

    if action == "reject" and not remarks:

        messages.error(
            request,
            "Please enter a rejection reason."
        )

        return redirect(
            "admission_details",
            application_no=application_no
        )

    # ==================================================
    # DATABASE TRANSACTION
    # ==================================================

    with transaction.atomic():

        application = get_object_or_404(
            AdmissionApplication.objects.select_for_update(),
            application_no=application_no,
        )

        # Prevent repeated status changes

        if application.status != "pending":

            messages.warning(
                request,
                "This application has already been reviewed."
            )

            return redirect(
                "admission_details",
                application_no=application_no
            )

        # Prevent changes to linked student application

        if application.student_id:

            messages.error(
                request,
                "This application is already linked to a student."
            )

            return redirect(
                "admission_details",
                application_no=application_no
            )

        # ==============================================
        # APPROVE APPLICATION
        # ==============================================

        if action == "approve":

            application.status = "approved"

            success_message = (
                "Application approved successfully."
            )

        # ==============================================
        # REJECT APPLICATION
        # ==============================================

        else:

            application.status = "rejected"

            success_message = (
                "Application rejected successfully."
            )

        # ==============================================
        # SAVE APPLICATION
        # ==============================================

        application.admin_remarks = remarks

        application.reviewed_at = timezone.now()

        application.save(
            update_fields=[
                "status",
                "admin_remarks",
                "reviewed_at",
                "updated_at",
            ]
        )

    # ==================================================
    # SUCCESS MESSAGE & REDIRECT
    # ==================================================

    messages.success(
        request,
        success_message
    )

    return redirect(
        "admission_details",
        application_no=application_no
    )



# ======================================================
# ADMIN APPLICATION PRINT
# ======================================================

@staff_member_required(login_url="login_view")
@never_cache
@require_GET
def admission_admin_print(request, application_no):

    application = get_object_or_404(

        AdmissionApplication,

        application_no=application_no,

    )

    context = {

        "application": application,

        "admin_print": True,

    }

    return render(

        request,

        "home/admission-success.html",

        context

    )




# ======================================================
# ADMIN ADMISSION SETTINGS
# ======================================================

@staff_member_required(login_url="login_view")
@never_cache
@csrf_protect
@require_http_methods(["GET", "POST"])
def admission_settings_view(request):

    admission_setting = get_admission_settings()

    if request.method == "POST":

        with transaction.atomic():

            admission_setting = (
                AdmissionSettings.objects
                .select_for_update()
                .order_by("-session")
                .first()
            )

            form = AdmissionSettingsForm(
                request.POST,
                instance=admission_setting
            )

            if form.is_valid():

                form.save()

                messages.success(
                    request,
                    "Admission settings updated successfully."
                )

                return redirect("admission_settings")

        # Reload saved settings if validation fails.
        admission_setting = get_admission_settings()

    else:

        current_year = timezone.localdate().year

        default_session = (
            f"{current_year}-"
            f"{str(current_year + 1)[-2:]}"
        )

        if admission_setting:

            form = AdmissionSettingsForm(
                instance=admission_setting
            )

        else:

            form = AdmissionSettingsForm(
                initial={
                    "session": default_session,
                    "coaching_admission_fee": 500,
                    "coaching_monthly_fee": 200,
                }
            )

    # ==================================================
    # CURRENT PUBLIC ADMISSION STATUS
    # ==================================================

    madrasah_open, coaching_open = (
        get_admission_availability(
            admission_setting
        )
    )

    context = {

        "form": form,

        "admission_setting": admission_setting,

        "madrasah_open": madrasah_open,

        "coaching_open": coaching_open,

        "admission_open": (
            madrasah_open or coaching_open
        ),

        "today": timezone.localdate(),

    }

    return render(
        request,
        "admission/admission-settings.html",
        context
    )



# ======================================================
# APPROVED APPLICATION TO DRAFT STUDENT
# ======================================================

@staff_member_required(login_url="login_view")
@never_cache
@csrf_protect
@require_http_methods(["GET", "POST"])
def admission_convert_student(request, application_no):

    application = get_object_or_404(
        AdmissionApplication,
        application_no=application_no
    )

    # ==================================================
    # CHECK APPLICATION STATUS
    # ==================================================

    if application.status != "approved":

        messages.error(
            request,
            "Only approved applications can be converted."
        )

        return redirect(
            "admission_details",
            application_no=application_no
        )

    # ==================================================
    # PREVENT REPEATED CONVERSION
    # ==================================================

    if application.student_id:

        messages.warning(
            request,
            "This application has already been converted."
        )

        return redirect(
            "student_details",
            student_id=application.student_id
        )

    # ==================================================
    # POST REQUEST
    # ==================================================

    if request.method == "POST":

        with transaction.atomic():

            application = get_object_or_404(

                AdmissionApplication.objects
                .select_for_update(),

                application_no=application_no

            )

            # Check again inside transaction

            if application.status != "approved":

                messages.error(
                    request,
                    "Application is not approved."
                )

                return redirect(
                    "admission_details",
                    application_no=application_no
                )

            if application.student_id:

                messages.warning(
                    request,
                    "Student record already exists."
                )

                return redirect(
                    "student_details",
                    student_id=application.student_id
                )

            form = AdmissionConversionForm(

                request.POST,

                request.FILES,

                application=application

            )

            if form.is_valid():

                # Create draft student object

                student = form.save(commit=False)

                # Protect application information

                student.programme = application.programme

                student.session = application.session

                student.student_class = form.mapped_class

                # Student registration is not completed

                student.status = "draft"

                student.admission_no = None

                student.registration_no = None

                # Check existing Aadhaar

                existing_student = Student.objects.filter(
                    adhaar_number=student.adhaar_number
                ).exists()

                if existing_student:

                    form.add_error(

                        "adhaar_number",

                        "A student with this Aadhaar number already exists."

                    )

                else:

                    # Save Student

                    student.save()

                    # Link application to student

                    application.student = student

                    application.save(
                        update_fields=[
                            "student",
                            "updated_at",
                        ]
                    )

                    messages.success(

                        request,

                        "Application successfully converted to Draft Student."

                    )

                    return redirect(

                        "admission_details",

                        application_no=application_no

                    )

    # ==================================================
    # GET REQUEST
    # ==================================================

    else:

        form = AdmissionConversionForm(
            application=application
        )

    # ==================================================
    # TEMPLATE CONTEXT
    # ==================================================

    context = {

        "form": form,

        "application": application,

        "is_conversion": True,

        "page_title": "Convert Application to Student",

        "mapped_class": form.mapped_class,

    }

    return render(

        request,

        "admission/convert-student.html",

        context

    )

