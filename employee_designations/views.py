from django.shortcuts import render

from django.http import JsonResponse
from django.db import connection
from datetime import datetime



def add_employee_designation(request):
    return render(request, 'employee_designations/add_employee_designation.html')


def save_employee_designation(request):
    if request.method == "POST":
        designation = request.POST.get('designation')
        dept_id = request.POST.get('dept_id')
        desStatus = request.POST.get('status')

        cursor = connection.cursor()
        sql = """
            INSERT INTO employee__designations (designation, dept_id, status)
            VALUES (%s, %s, %s)
        """
        params = [designation, dept_id, desStatus]

        cursor.execute(sql, params)

        return JsonResponse({"status": "success", "message": "Save Successful!"})
    
    return JsonResponse({"status": "failed", "message": "Invalid entry!"})

def update_employee_designation(request):
    if request.method == "POST":
        designation = request.POST.get('designation')
        dept_id = request.POST.get('dept_id')
        desStatus = request.POST.get('status')
        des_id = request.POST.get('des_id')
        cursor = connection.cursor()
        sql = """
            UPDATE employee__designations SET designation = %s, dept_id = %s, status = %s, updated_at = NOW()
            WHERE id = %s
        """
        params = [designation, dept_id, desStatus, des_id]

        cursor.execute(sql, params)

        return JsonResponse({"status":"success","message":"Updated Successfull!"})
    
    return JsonResponse({"status":"failed","message":"Invalid entry!"})

def load_designation(request):

    cursor = connection.cursor()
    sql = """
        select 
        s.id as id,
        s.designation as designation,
        s.dept_id as dept_id,
        d.name as dept_name,
        s.status as status
        from employee__designations s
        LEFT JOIN employee__departments d ON d.id = s.dept_id
        ORDER BY s.id DESC
    """

    params = []

    cursor.execute(sql, params)

    designation_list = [
        {
            "id": row[0],
            "designation": row[1],
            "dept_id": row[2],
            "dept_name": row[3],
            "status": row[4]
        }
        for row in cursor.fetchall()
    ]
    return JsonResponse({
        "designation_list": designation_list,
    })


def remove_designation(request):
    if request.method == "POST":

        des_id = request.POST.get('des_id')

        cursor = connection.cursor()

        sql = """
            DELETE FROM employee__designations 
            WHERE id = %s
        """

        cursor.execute(sql, [des_id])

        return JsonResponse({
            "status": "success",
            "message": "Deleted Successfully!"
        })

    return JsonResponse({
        "status": "failed",
        "message": "Invalid Request!"
    })


# ==========================================
# COMBO: DESIGNATION (department onujayi)
# ==========================================
def load_designation_combo(request):

    dept_id = request.GET.get('dept_id', '')

    cursor = connection.cursor()
    sql = """
        select 
        g.id as id,
        g.designation as name
        from employee__designations g
        where g.status = 1
        AND (%s = '' OR g.dept_id = %s)
        ORDER BY g.designation ASC
    """

    params = [dept_id, dept_id]

    cursor.execute(sql, params)

    designation_combo = [
        {
            "id": row[0],
            "name": row[1]
        }
        for row in cursor.fetchall()
    ]
    return JsonResponse({
        "designation_combo": designation_combo,
    })