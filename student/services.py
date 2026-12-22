from datetime import date
from decimal import Decimal, InvalidOperation
from uuid import uuid4

from django.db import transaction
from django.core.exceptions import ValidationError
from django.utils import timezone

from .models import (
    Student,
    StudentFeeStructure,
    MonthlyFee,
    FeePayment,
    FeePaymentItem,
)




# ======================================================
# MONTH HELPER FUNCTIONS
# ======================================================

def first_day_of_month(value):

    return value.replace(day=1)


def next_month(value):

    if value.month == 12:

        return date(value.year + 1, 1, 1)

    return date(value.year, value.month + 1, 1)


# ======================================================
# SET STUDENT MONTHLY FEES
# ======================================================

@transaction.atomic
def set_student_monthly_fee(
    student,
    amount,
    effective_from
):

    student = Student.objects.select_for_update().get(
        pk=student.pk
    )

    if student.status != "registered":

        raise ValidationError(
            "Only registered students can receive a fee structure."
        )

    try:

        amount = Decimal(str(amount))

    except (InvalidOperation, ValueError, TypeError):

        raise ValidationError("Invalid fee amount.")

    if not amount.is_finite() or amount < 0:

        raise ValidationError(
            "Fee amount cannot be negative or invalid."
        )

    effective_from = first_day_of_month(effective_from)

    existing = StudentFeeStructure.objects.filter(
        student=student,
        effective_from=effective_from
    ).first()

    # Same amount already configured
    if existing and existing.monthly_amount == amount:

        return existing

    # Protect existing monthly records
    if MonthlyFee.objects.filter(
        student=student,
        month__gte=effective_from
    ).exists():

        raise ValidationError(
            "Fees have already been generated for this period. "
            "Select a later effective month."
        )

    if existing:

        existing.monthly_amount = amount
        existing.full_clean()
        existing.save(update_fields=["monthly_amount"])

        return existing

    structure = StudentFeeStructure(
        student=student,
        monthly_amount=amount,
        effective_from=effective_from
    )

    structure.full_clean()
    structure.save()

    return structure


# ======================================================
# GET APPLICABLE FEE STRUCTURE
# ======================================================

def get_applicable_fee_structure(student, month):

    month = first_day_of_month(month)

    return StudentFeeStructure.objects.filter(
        student=student,
        effective_from__lte=month
    ).order_by("-effective_from").first()




# ======================================================
# GENERATE STUDENT MONTHLY FEES
# ======================================================

@transaction.atomic
def generate_student_monthly_fees(student, upto_month):

    student = Student.objects.select_for_update().get(
        pk=student.pk
    )

    upto_month = first_day_of_month(upto_month)

    current_month = first_day_of_month(
        timezone.localdate()
    )

    # Prevent future month generation
    if upto_month > current_month:

        raise ValidationError(
            "Future month fees cannot be generated."
        )

    # Stop fees after TC month
    if student.status == "tc":

        tc = getattr(student, "transfer_certificate", None)

        if not tc:

            raise ValidationError(
                "Transfer certificate record is missing."
            )

        tc_month = first_day_of_month(tc.issue_date)

        upto_month = min(upto_month, tc_month)

    elif student.status != "registered":

        return 0

    first_structure = StudentFeeStructure.objects.filter(
        student=student
    ).order_by("effective_from").first()

    if not first_structure:

        return 0

    month = first_day_of_month(
        first_structure.effective_from
    )

    created_count = 0

    while month <= upto_month:

        structure = get_applicable_fee_structure(
            student,
            month
        )

        if structure:

            monthly_fee, created = MonthlyFee.objects.get_or_create(

                student=student,

                month=month,

                defaults={
                    "student_class": student.student_class,
                    "class_roll": str(student.class_roll or ""),
                    "session": student.session,
                    "amount": structure.monthly_amount,
                }
            )

            if created:

                created_count += 1

        month = next_month(month)

    return created_count


# ======================================================
# GENERATE CLASS-WISE MONTHLY FEES
# ======================================================

@transaction.atomic
def generate_class_monthly_fees(
    student_class,
    month
):

    students = Student.objects.filter(
        student_class=student_class,
        status="registered"
    ).order_by("pk")

    total_created = 0

    for student in students:

        total_created += generate_student_monthly_fees(
            student,
            month
        )

    return total_created


# ======================================================
# GET OLDEST UNPAID MONTH
# ======================================================

def get_oldest_unpaid_fee(student):

    monthly_fees = MonthlyFee.objects.filter(
        student=student
    ).order_by("month")

    for fee in monthly_fees:

        if fee.due_amount > 0:

            return fee

    return None


# ======================================================
# GET PREVIOUS DUE AMOUNT
# ======================================================

def get_previous_due(student, month):

    month = first_day_of_month(month)

    previous_fees = MonthlyFee.objects.filter(
        student=student,
        month__lt=month
    )

    return sum(
        (fee.due_amount for fee in previous_fees),
        Decimal("0.00")
    )


# ======================================================
# COLLECT STUDENT FEES
# ======================================================

@transaction.atomic
def collect_student_fee(
    monthly_fee,
    amount,
    payment_method="cash",
    remarks=""
):

    # Lock student during payment
    student = Student.objects.select_for_update().get(
        pk=monthly_fee.student_id
    )

    if student.status not in ["registered", "tc"]:

        raise ValidationError(
            "This student is not eligible for fee collection."
        )

    # Generate any missing previous months
    generate_student_monthly_fees(
        student,
        monthly_fee.month
    )

    # Lock monthly fee record
    monthly_fee = MonthlyFee.objects.select_for_update().get(
        pk=monthly_fee.pk
    )

    # Validate payment amount
    try:

        amount = Decimal(str(amount))

    except (InvalidOperation, ValueError, TypeError):

        raise ValidationError("Invalid payment amount.")

    if not amount.is_finite() or amount <= 0:

        raise ValidationError(
            "Payment amount must be greater than zero."
        )

    if amount.as_tuple().exponent < -2:

        raise ValidationError(
            "Only two decimal places are allowed."
        )

    valid_methods = dict(FeePayment.PAYMENT_METHODS)

    if payment_method not in valid_methods:

        raise ValidationError("Invalid payment method.")

    # Prevent future month payments
    current_month = first_day_of_month(
        timezone.localdate()
    )

    if monthly_fee.month > current_month:

        raise ValidationError(
            "Future month payment is not allowed."
        )

    # Prevent payment for months after TC
    if student.status == "tc":

        tc = getattr(student, "transfer_certificate", None)

        if not tc or monthly_fee.month > first_day_of_month(
            tc.issue_date
        ):

            raise ValidationError(
                "Payment is not allowed for months after TC."
            )

    # Check oldest unpaid month
    oldest_due = get_oldest_unpaid_fee(student)

    if oldest_due and oldest_due.month < monthly_fee.month:

        raise ValidationError(
            f"Complete {oldest_due.month:%B %Y} "
            f"fees first. "
            f"Remaining due: Rs. {oldest_due.due_amount}"
        )

    # Check remaining due
    due = monthly_fee.due_amount

    if due <= 0:

        raise ValidationError(
            "This month's fees are already completed."
        )

    if amount > due:

        raise ValidationError(
            f"Payment cannot exceed Rs. {due}."
        )

    # Create payment with temporary unique receipt
    payment = FeePayment.objects.create(
        student=student,
        receipt_no=f"TMP-{uuid4().hex}",
        payment_date=timezone.localdate(),
        payment_method=payment_method,
        remarks=remarks
    )

    # Generate permanent receipt number
    payment.receipt_no = (
        f"FEE/{payment.payment_date.year}/"
        f"{payment.pk:06d}"
    )

    payment.save(
        update_fields=["receipt_no"]
    )

    # Save monthly payment item
    FeePaymentItem.objects.create(
        payment=payment,
        monthly_fee=monthly_fee,
        amount=amount
    )

    return payment



# ======================================================
# CLASS-WISE MONTHLY FEE SUMMARY
# ======================================================

def get_class_fee_summary(student_class, month):

    month = first_day_of_month(month)

    monthly_fees = MonthlyFee.objects.filter(
        student_class=student_class,
        month=month
    ).select_related(
        "student",
        "student_class"
    )

    total_fees = Decimal("0.00")
    total_paid = Decimal("0.00")
    total_due = Decimal("0.00")

    paid_students = 0
    partial_students = 0
    unpaid_students = 0
    free_students = 0

    rows = []

    for fee in monthly_fees:

        paid = fee.paid_amount
        due = fee.amount - paid

        total_fees += fee.amount
        total_paid += paid
        total_due += due

        if fee.amount == 0:

            status = "free"
            free_students += 1

        elif due <= 0:

            status = "paid"
            paid_students += 1

        elif paid > 0:

            status = "partial"
            partial_students += 1

        else:

            status = "unpaid"
            unpaid_students += 1

        rows.append({
            "fee": fee,
            "student": fee.student,
            "paid_amount": paid,
            "due_amount": due,
            "status": status,
        })

    # Numeric roll sorting
    rows.sort(
        key=lambda row: (
            0, int(row["fee"].class_roll)
        ) if row["fee"].class_roll.isdigit()
        else (
            1, row["fee"].class_roll
        )
    )

    return {
        "monthly_fees": monthly_fees,
        "rows": rows,

        "total_students": len(rows),

        "total_fees": total_fees,
        "total_paid": total_paid,
        "total_due": total_due,

        "paid_students": paid_students,
        "partial_students": partial_students,
        "unpaid_students": unpaid_students,
        "free_students": free_students,
    }

