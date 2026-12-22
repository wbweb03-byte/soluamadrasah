from django.urls import path
from . import views

urlpatterns = [



    #dashboard
    path('dashboard/',views.dashboard, name='dashboard'),
    path('pre_dash/',views.pre_dash, name='pre_dash'),
    # login
   
    path('',views.blog_view, name='blogs' ),
    path('about/', views.about_view, name='about'),
    path('contact/', views.contact_view, name='contact'),
    
# ======================================================
# ONLINE ADMISSION URLS
# ======================================================

path(
    'admission/',
    views.online_admission_view,
    name='online_admission'
),

path(
    'admission/success/<uuid:application_no>/',
    views.admission_success_view,
    name='admission_success'
),


    #blog
    path('blog_add/',views.blog_add, name='blog_add' ),
    path('blog_list/',views.blog_list, name='blog_list' ),
    path('blog_details/<int:id>/',views.blog_details, name='blog_details' ),
    path('blog_update/<int:id>/',views.blog_update, name='blog_update' ),
    path('blog_delete/<int:id>/',views.blog_delete, name='blog_delete' ),
    

    # notice 
    path('notice_add/',views.notice_add, name='notice_add' ),
    path('notice_list/',views.notice_list, name='notice_list' ),
    path('notice_details/<int:id>/',views.notice_details, name='notice_details' ),
    path('notice_update/<int:id>/',views.notice_update, name='notice_update' ),
    path('notice_delete/<int:id>/',views.notice_delete, name='notice_delete' ),


    # teacher
    path('teacher_add/',views.teacher_add, name='teacher_add' ),
    path('teacher_list/',views.teacher_list, name='teacher_list' ),
    path('teacher_details/<int:id>/',views.teacher_details, name='teacher_details' ),
    path('teacher_update/<int:id>/',views.teacher_update, name='teacher_update' ),

    # authority

    path('authority_add/',views.authority_add, name='authority_add' ),
    path('authority_list/',views.authority_list, name='authority_list' ),
    path('authority_details/<int:id>/',views.authority_details, name='authority_details' ),
    path('authority_update/<int:id>/',views.authority_update, name='authority_update' ),
    
    #student 
    path('student_list/', views.student_list, name='student_list'),
    path('student/details/<int:student_id>/', views.student_details, name='student_details'),
    path('student/update/<int:id>/', views.student_update, name='student_update'),
    path('student/add/', views.student_add, name='student_add'),

    #class 
    path('studentclass/add/', views.class_add, name='class_add'),

    #image
    path('image/add/', views.image_add, name='image_add'),
    path('image/list/', views.image_list, name='image_list'),
    path('image/update/<int:id>/', views.image_update, name='image_update'),
    path('image/delete/<int:id>/', views.image_delete, name='image_delete'),

    # check

    # Library
    path("library/", views.library_list, name="library_list"),
    path("library/add/", views.library_create, name="library_create"),
    path("library/<int:id>/edit/", views.library_update, name="library_update"),
    path("library/<int:pk>/delete/", views.library_delete, name="library_delete"),

    # Documents
    path("documents/", views.document_list, name="document_list"),
    path("documents/add/", views.document_create, name="document_create"),
    path("documents/<int:pk>/edit/", views.document_update, name="document_update"),
    path("documents/<int:pk>/delete/", views.document_delete, name="document_delete"),

    # Principal
    path("principal-message/", views.principal_message, name="principal_message"),

    # Madrasah Information
    path("about_list/", views.madrasah_information_list, name="about_list"),
    path("about_add/", views.madrasah_information, name="about_add"),
     # routine 
    path("routine/", views.routine_list, name="routine_list"),
    path("routine/add/", views.routine_create, name="routine_create"),
    # path("routine/<int:id>/edit/", views.routine_edit, name="routine_edit"),
    path("routine/<int:pk>/delete/", views.routine_delete, name="routine_delete"),
    path('admit/', views.student_admit, name='student_admit'),
    path(
    "student/<int:pk>/admit-card/",
    views.student_admit_card,
    name="student_admit_card",
    ),
    path(
    "student/admit/bulk/",
    views.bulk_admit_card,
    name="bulk_admit_card",
    ),
    path(
    "student/register/<int:pk>/",
    views.student_register,
    name="student_register",
    ),

    # login

    path("login/", views.user_login, name="login_view"),
    path("logout/", views.user_logout, name="logout"),
    path("student_dash/", views.student_dash, name="student_dash"),
    path("teacher_dash/", views.teacher_dash, name="teacher_dash"),

    path('marksheet/<int:student_id>/', views.add_marks, name='mark_add'),
    path("id-card/<int:student_id>/", views.student_id_card,name="student_id_card"),
    path("id-card/bulk/",views.bulk_student_id_cards,name="bulk_student_id_cards"),



    # Authentication

path(
    "login/",
    views.user_login,
    name="login_view"
),

path(
    "logout/",
    views.user_logout,
    name="logout"
),

path(
    "dashboard/",
    views.dashboard,
    name="dashboard"
),

path(
    "student_dash/",
    views.student_dash,
    name="student_dash"
),

path(
    "teacher_dash/",
    views.teacher_dash,
    name="teacher_dash"
),

path(
    "accounts/create/",
    views.create_account,
    name="create_account"
),

path(
    "accounts/change-password/",
    views.change_password,
    name="change_password"
),


# tc section 

# Transfer Certificate

path(
    "tc/",
    views.tc_list,
    name="tc_list"
),

path(
    "tc/issue/<int:student_id>/",
    views.tc_issue,
    name="tc_issue"
),

path(
    "tc/print/<int:tc_id>/",
    views.tc_print,
    name="tc_print"
),


# ======================================================
# FEES MANAGEMENT URLS
# ======================================================

path(
    "fees/dashboard/",
    views.fees_dashboard,
    name="fees_dashboard"
),

path(
    "fees/setup/",
    views.student_fees_setup,
    name="student_fees_setup"
),

path(
    "fees/collection/",
    views.class_fees_collection,
    name="class_fees_collection"
),

path(
    "fees/collect/<int:fee_id>/",
    views.collect_fee,
    name="collect_fee"
),

path(
    "fees/report/",
    views.monthly_fees_report,
    name="monthly_fees_report"
),

path(
    "fees/report/print/",
    views.monthly_fees_report_print,
    name="monthly_fees_report_print"
),

path(
    "fees/student/<int:student_id>/",
    views.student_fee_history,
    name="student_fee_history"
),

path(
    "fees/receipt/<int:payment_id>/",
    views.fee_receipt,
    name="fee_receipt"
),

path('academics/', views.academics_view, name='academics'),




# ======================================================
# ADMIN ONLINE ADMISSION MANAGEMENT
# ======================================================

path(

    'dashboard/admissions/',

    views.admission_dashboard,

    name='admission_dashboard'

),

path(

    'dashboard/admissions/<uuid:application_no>/',

    views.admission_details,

    name='admission_details'

),

path(

    'dashboard/admissions/<uuid:application_no>/status/',

    views.admission_status_update,

    name='admission_status_update'

),

path(

    'dashboard/admissions/<uuid:application_no>/print/',

    views.admission_admin_print,

    name='admission_admin_print'

),


# Admission Settings

path(
    'dashboard/admissions/settings/',
    views.admission_settings_view,
    name='admission_settings'
),


# Convert Approved Application to Student

path(
    'dashboard/admissions/<uuid:application_no>/convert/',
    views.admission_convert_student,
    name='admission_convert_student'
),

]
