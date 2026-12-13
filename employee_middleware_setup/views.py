import logging
from decimal import Decimal, InvalidOperation

from django.db import connection, transaction, IntegrityError
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_GET, require_POST
from datetime import date

logger = logging.getLogger(__name__)

# ==========================================
# COMMON FUNCTION 
# ==========================================
def rows(cursor):
    columns = [col[0] for col in cursor.description]
    result = []
    for row in cursor.fetchall():
        result.append(dict(zip(columns, row)))
    return result
# ==========================================
# SALARY SETUP PAGE
# ==========================================
def page(request):
    return render(request, 'salary_middleware_setup/middleware.html')
# ==========================================
# 2. LOAD LIST
# ==========================================
@require_GET
def get_middleware(request):

    emp_id = request.GET.get('emp_id', '')
    month = request.GET.get('salary_month', '')
    year = request.GET.get('salary_year', '')

    cursor = connection.cursor()
    sql = """
        select
        m.id,
        m.emp_id,
        e.name,
        m.head_id,
        h.tran_head_name,
        m.amount,
        m.salary_month,
        m.salary_year,
        m.status
        from employee__payroll__middlewires m
        LEFT JOIN employee__personal__details e ON e.employee_id = m.emp_id
        LEFT JOIN transaction__heads h ON h.id = m.head_id
        WHERE (%s = '' OR m.emp_id = %s)
        AND (%s = '' OR m.salary_month = %s)
        AND (%s = '' OR m.salary_year = %s)
        ORDER BY m.id ASC
    """

    params = [emp_id, emp_id, month, month, year, year]

    cursor.execute(sql, params)

    middleware_list = [
        {
            "id": row[0],
            "emp_id": row[1],
            "employee_name": row[2],
            "head_id": row[3],
            "head_name": row[4],
            "amount": row[5],
            "salary_month": row[6],
            "salary_year": row[7],
            "status": row[8]
        }
        for row in cursor.fetchall()
    ]

    return JsonResponse({
        "middleware_list": middleware_list,
    })


# ==========================================
# 3. SAVE
# ==========================================
@require_POST
def save_middleware(request):
    try:
        emp = request.POST.get('emp_id')
        head = request.POST.get('head_id')
        amount = request.POST.get('amount')
        month = request.POST.get('salary_month')
        year = request.POST.get('salary_year')
        status = request.POST.get('status', '1')

        with connection.cursor() as cursor:
            cursor.execute("""
                INSERT INTO employee__payroll__middlewires
                (emp_id, head_id, amount, salary_month, salary_year, `date`, status)
                VALUES (%s, %s, %s, %s, %s, NOW(), %s)
            """, [emp, head, amount, month, year, status])

        return JsonResponse({
            'status': 'success',
            'message': 'Saved successfully!'
        })

    except Exception as e:
        return JsonResponse({'status': 'failed', 'message': 'Save failed: ' + str(e)}, status=500)


# ==========================================
# 4. UPDATE
# ==========================================
@require_POST
def update_middleware(request):
    try:
        pk = request.POST.get('id')
        emp = request.POST.get('emp_id')
        head = request.POST.get('head_id')
        amount = request.POST.get('amount')
        month = request.POST.get('salary_month')
        year = request.POST.get('salary_year')
        status = request.POST.get('status', '1')

        with connection.cursor() as cursor:
            cursor.execute("""
                UPDATE employee__payroll__middlewires
                SET emp_id = %s,
                    head_id = %s,
                    amount = %s,
                    salary_month = %s,
                    salary_year = %s,
                    status = %s,
                    updated_at = NOW()
                WHERE id = %s
            """, [emp, head, amount, month, year, status, pk])

        return JsonResponse({
            'status': 'success',
            'message': 'Updated successfully!'
        })

    except Exception as e:
        return JsonResponse({'status': 'failed', 'message': 'Update failed: ' + str(e)}, status=500)


# ==========================================
# 5. DELETE
# ==========================================
@require_POST
def delete_middleware(request):
    try:
        pk = request.POST.get('id')

        with connection.cursor() as cursor:
            cursor.execute("""
                DELETE FROM employee__payroll__middlewires
                WHERE id = %s
            """, [pk])

        return JsonResponse({
            'status': 'success',
            'message': 'Deleted successfully!'
        })

    except Exception as e:
        return JsonResponse({'status': 'failed', 'message': 'Delete failed: ' + str(e)}, status=500)


# ==========================================
# EMPLOYEE DETAILS (employee__personal__details theke)
# ==========================================
@require_GET
def employee_details(request):

    emp_id = request.GET.get('emp_id', '').strip()

    cursor = connection.cursor()
    sql = """
        select
        e.employee_id,
        e.name,
        e.fathers_name,
        e.mothers_name,
        e.dob,
        e.gender,
        e.religion,
        e.marital_status,
        e.nationality,
        e.nid_no,
        e.phn_no,
        e.blood_group,
        e.email,
        e.address,
        LENGTH(e.image) > 0 as has_image
        from employee__personal__details e
        where e.employee_id = %s
        limit 1
    """

    params = [emp_id]

    cursor.execute(sql, params)

    row = cursor.fetchone()

    if not row:
        return JsonResponse({
            "status": "failed",
            "message": "Employee not found."
        })

    employee = {
        "employee_id": row[0],
        "name": row[1],
        "fathers_name": row[2],
        "mothers_name": row[3],
        "dob": row[4].strftime('%d-%m-%Y') if row[4] else "",
        "gender": row[5],
        "religion": row[6],
        "marital_status": row[7],
        "nationality": row[8],
        "nid_no": row[9],
        "phn_no": row[10],
        "blood_group": row[11],
        "email": row[12],
        "address": row[13],
        "has_image": bool(row[14])
    }

    return JsonResponse({
        "status": "success",
        "employee": employee
    })



@require_GET
def duplicate_check_salary_sheet(request):
    salary_month = request.GET.get('salary_month')
    salary_year = request.GET.get('salary_year')

    cursor = connection.cursor()
    sql = """
        SELECT * FROM employee__payroll__salary__sheet 
        WHERE salary_month = %s
        AND salary_year = %s
    """

    params = [salary_month, salary_year]

    cursor.execute(sql, params)

    data = [
        {
            "id": row[0],
            "salary_month": row[1],
            "salary_year": row[2]

        }
        for row in cursor.fetchall()
    ]

    return JsonResponse({
        "duplicate_check_from_salary_table": data,
    })


@require_POST
def save_to_salary_sheet(request):
    try:
        salary_month = request.POST.get('salary_month', '').strip()
        salary_year = request.POST.get('salary_year', '').strip()

        with connection.cursor() as cursor:
            sql = """
                DELETE FROM employee__payroll__salary__sheet
                WHERE salary_month = %s
                AND salary_year = %s
            """
            params = [salary_month, salary_year]

            cursor.execute(sql, params)



            sql = """
                UPDATE employee__payroll__middlewires 
                SET salary_month = %s, salary_year = %s
            """
            params = [salary_month, salary_year]

            cursor.execute(sql, params)



            sql = """
                INSERT INTO employee__payroll__salary__sheet 
                SELECT * FROM employee__payroll__middlewires
                WHERE salary_month = %s
                AND salary_year = %s
            """
            params = [salary_month, salary_year]

            cursor.execute(sql, params)



        return JsonResponse({
            'status': 'success',
            'message': 'Saved successfully!'
        })

    except Exception as e:
        return JsonResponse({
            'status': 'failed',
            'message': 'Saved Failed: ' + str(e)
        }, status=500)



# ==========================================
# 3. IMPORT DATA FROM SETUP
# ==========================================
@require_POST
def import_from_setup(request):

    salary_month = request.POST.get('salary_month', '')
    salary_year = request.POST.get('salary_year', '')
    import_date = date.today()

    cursor = connection.cursor()

    # 1. DELETE
    sql = """
        DELETE FROM employee__payroll__middlewires
    """

    cursor.execute(sql)

    # 2. INSERT
    sql = """
        INSERT INTO employee__payroll__middlewires
        (id, emp_id, head_id, amount, status, added_at, updated_at)
        SELECT
        id,
        emp_id,
        head_id,
        amount,
        status,
        added_at,
        updated_at
        FROM employee__payroll__setups
    """
    cursor.execute(sql)

    # 3. UPDATE
    sql = """
        UPDATE employee__payroll__middlewires
        SET salary_month = %s,
        salary_year = %s,
        `date` = %s
    """

    params = [salary_month, salary_year, import_date]

    cursor.execute(sql, params)

    return JsonResponse({
        "status": "success",
        "message": "Import Completed!"
    })