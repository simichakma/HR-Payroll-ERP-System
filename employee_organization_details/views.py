from django.shortcuts import render

from django.http import JsonResponse
from django.db import connection
from datetime import datetime



def add_employee_organization(request):
    return render(request, 'employee_organization_details/add_employee_organization.html')

def save_employee_organization(request):
    if request.method == "POST":
        emp_id = request.POST.get('emp_id')
        joining_date = request.POST.get('joining_date')
        joining_location = request.POST.get('joining_location')
        department = request.POST.get('department')
        designation = request.POST.get('designation')
        orgStatus = request.POST.get('status')

        cursor = connection.cursor()
        sql = """
            INSERT INTO employee__organization__details
            (emp_id, joining_date, joining_location, department, designation, status)
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        params = [emp_id, joining_date, joining_location, department, designation, orgStatus]

        cursor.execute(sql, params)

        return JsonResponse({"status": "success", "message": "Save Successful!"})
    
    return JsonResponse({"status": "failed", "message": "Invalid entry!"})

def update_employee_organization(request):
    if request.method == "POST":
        emp_id = request.POST.get('emp_id')
        joining_date = request.POST.get('joining_date')
        joining_location = request.POST.get('joining_location')
        department = request.POST.get('department')
        designation = request.POST.get('designation')
        orgStatus = request.POST.get('status')
        org_id = request.POST.get('org_id')

        cursor = connection.cursor()
        sql = """
            UPDATE employee__organization__details
            SET emp_id = %s, joining_date = %s, joining_location = %s,
                department = %s, designation = %s, status = %s, updated_at = NOW()
            WHERE id = %s
        """
        params = [emp_id, joining_date, joining_location, department, designation, orgStatus, org_id]

        cursor.execute(sql, params)

        return JsonResponse({"status":"success","message":"Updated Successfull!"})
    
    return JsonResponse({"status":"failed","message":"Invalid entry!"})

def load_organization(request):

    cursor = connection.cursor()
    sql = """
        select 
        o.id as id,
        o.emp_id as emp_id,
        e.name as emp_name,
        o.joining_date as joining_date,
        o.joining_location as joining_location,
        CONCAT_WS(' - ', l.district, l.upazila) as location_name,
        o.department as department,
        d.name as dept_name,
        o.designation as designation,
        g.designation as designation_name,
        o.status as status
        from employee__organization__details o
        LEFT JOIN employee__personal__details e ON e.employee_id = o.emp_id
        LEFT JOIN location__infos l ON l.id = o.joining_location
        LEFT JOIN employee__departments d ON d.id = o.department
        LEFT JOIN employee__designations g ON g.id = o.designation
        ORDER BY o.id ASC
    """

    params = []

    cursor.execute(sql, params)

    organization_list = [
        {
            "id": row[0],
            "emp_id": row[1],
            "emp_name": row[2],
            "joining_date": row[3].strftime('%Y-%m-%d') if row[3] else "",
            "joining_location": row[4],
            "location_name": row[5],
            "department": row[6],
            "dept_name": row[7],
            "designation": row[8],
            "designation_name": row[9],
            "status": row[10]
        }
        for row in cursor.fetchall()
    ]
    return JsonResponse({
        "organization_list": organization_list,
    })


def remove_organization(request):
    if request.method == "POST":

        org_id = request.POST.get('org_id')

        cursor = connection.cursor()

        sql = """
            DELETE FROM employee__organization__details 
            WHERE id = %s
        """

        cursor.execute(sql, [org_id])

        return JsonResponse({
            "status": "success",
            "message": "Deleted Successfully!"
        })

    return JsonResponse({
        "status": "failed",
        "message": "Invalid Request!"
    })

# ==========================================
# COMBO: DIVISION
# ==========================================
def load_division_combo(request):

    cursor = connection.cursor()
    sql = """
        select
        MIN(l.id) as id,
        l.division as name
        from location__infos l
        where l.status = 1
        GROUP BY l.division
        ORDER BY l.division ASC
    """

    params = []

    cursor.execute(sql, params)

    division_combo = [
        {
            "id": row[0],
            "name": row[1]
        }
        for row in cursor.fetchall()
    ]
    return JsonResponse({
        "division_combo": division_combo,
    })