from django.shortcuts import render

from django.http import JsonResponse, HttpResponse
from django.db import connection
from datetime import datetime
import json

from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle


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
# SALARY SHEET PAGE
# ==========================================
def page(request):
    return render(request, 'salary_sheet/salary_sheet.html')


# ==========================================
# BUILD SALARY SHEET
# ==========================================
def build_sheet(month, year):

    cursor = connection.cursor()
    cursor = connection.cursor()
    sql = """
        select epss.*,
        dept.name as dept_name,
        desig.designation as desig_name
        from employee__payroll__salary__sheet epss
        LEFT JOIN employee__organization__details eod ON epss.emp_id = eod.emp_id
        LEFT JOIN employee__departments dept ON eod.department = dept.id
        LEFT JOIN employee__designations desig ON eod.designation = desig.id
        WHERE epss.salary_month = %s
        AND epss.salary_year = %s
        ORDER BY epss.emp_id, epss.head_id
    """

    params = [month, year]

    cursor.execute(sql, params)

    salary_sheet_list = rows(cursor)

    sql = """
        select employee_id, name
        from employee__personal__details
    """
    cursor.execute(sql, [])

    employee_name = {row[0]: row[1] for row in cursor.fetchall()}

    sql = """
        select id, tran_head_name
        from transaction__heads
    """
    cursor.execute(sql, [])

    head_name = {row[0]: row[1] for row in cursor.fetchall()}

    sheet = {}

    for s in salary_sheet_list:

        emp_id = s["emp_id"]

        if emp_id not in sheet:
            sheet[emp_id] = {
                "employee_id": emp_id,
                "name": employee_name.get(emp_id, ''),
                "department": s["dept_name"] or '-',           
                "designation": s["desig_name"] or '-',   
                "components": [],
                "total": 0
            }

        sheet[emp_id]["components"].append({
            "head_id": s["head_id"],
            "head": head_name.get(s["head_id"], ''),
            "amount": s["amount"]
        })

        sheet[emp_id]["total"] += s["amount"]

    return list(sheet.values())


# ==========================================
# SALARY SHEET EDIT
# ==========================================
def edit(request):

    id = request.GET.get('id')

    cursor = connection.cursor()
    sql = """
        select
        epss.id,
        epss.emp_id,
        e.name,
        epss.head_id,
        th.tran_head_name,
        epss.amount,
        epss.salary_month,
        epss.salary_year,
        epss.status
        from employee__payroll__salary__sheet epss
        LEFT JOIN employee__personal__details e ON e.employee_id = epss.emp_id
        LEFT JOIN transaction__heads th ON th.id = epss.head_id
        WHERE epss.id = %s
    """

    params = [id]

    cursor.execute(sql, params)

    data = rows(cursor)

    return JsonResponse({
        "data": data[0] if data else {},
    })


# ==========================================
# SALARY SHEET UPDATE
# ==========================================
def update(request):

    id = request.POST.get('id')
    head_id = request.POST.get('head_id')
    amount = request.POST.get('amount')
    status = request.POST.get('status', '1')

    cursor = connection.cursor()
    sql = """
        UPDATE employee__payroll__salary__sheet
        SET head_id = %s,
        amount = %s,
        status = %s,
        updated_at = NOW()
        WHERE id = %s
    """

    params = [head_id, amount, status, id]

    cursor.execute(sql, params)

    return JsonResponse({"status": "success", "message": "Update Successful!"})


# ==========================================
# SALARY SHEET DELETE
# ==========================================
def delete(request):

    id = request.POST.get('id')

    cursor = connection.cursor()
    sql = """
        DELETE FROM employee__payroll__salary__sheet
        WHERE id = %s
    """

    params = [id]

    cursor.execute(sql, params)

    return JsonResponse({"status": "success", "message": "Delete Successful!"})


# ==========================================
# SALARY SHEET PREVIEW
# ==========================================
def preview(request):

    month = request.GET.get('month')
    year = request.GET.get('year')

    sheet_list = build_sheet(month, year)

    return JsonResponse({
        "rows": sheet_list,
    })

# ==========================================
# SAVE SALARY SHEET 
# ==========================================
def save(request):
    if request.method == "POST":
        month = request.POST.get('month')
        year = request.POST.get('year')
        employees = json.loads(request.POST.get('employees', '[]'))

        reference = f'SALARY-{year}-{month}'

        sheet_list = build_sheet(month, year)

        cursor = connection.cursor()

        for row in sheet_list:

            emp_id = row["employee_id"]

            if emp_id not in employees:
                continue

            name = row["name"]
            total = row["total"]
            tran_id = f'{reference}-{emp_id}'

            # 1. transaction main
            sql = """
                INSERT INTO transaction__mains
                (tran_id, tran_type, tran_method, invoice_ref, tran_user, user_name,
                 bill_amount, net_amount, receive, payment, due, tran_date, status)
                VALUES (%s, 3, 'Salary Sheet', %s, %s, %s, %s, %s, 0, 0, %s, NOW(), 1)
            """
            params = [tran_id, reference, emp_id, name, total, total, total]

            cursor.execute(sql, params)

            # 2. transaction details 
            for c in row["components"]:

                head_id = c["head_id"]
                amount = c["amount"]

                sql = """
                    INSERT INTO transaction__details
                    (tran_id, tran_type, tran_method, invoice_ref, tran_user, user_name,
                     tran_groupe_id, tran_head_id, quantity_actual, quantity,
                     amount, tot_amount, receive, payment, due, tran_date, status)
                    VALUES (%s, 3, 'Salary Sheet', %s, %s, %s, 1, %s, 1, 1,
                            %s, %s, 0, 0, %s, NOW(), 1)
                """
                params = [tran_id, reference, emp_id, name, head_id, amount, amount, amount]

                cursor.execute(sql, params)

        return JsonResponse({"status": "success", "message": "Save Successful!"})

    return JsonResponse({"status": "failed", "message": "Invalid entry!"})


# ==========================================
# SALARY MONTH COMBO
# ==========================================
def salary_month_combo(request):

    month_names = ['January', 'February', 'March', 'April', 'May', 'June',
                   'July', 'August', 'September', 'October', 'November', 'December']

    salary_month_combo = []

    for i in range(12):
        salary_month_combo.append({
            "id": i + 1,
            "month_name": month_names[i]
        })

    return JsonResponse({
        "salary_month_combo": salary_month_combo,
    })


# ==========================================
# SALARY YEAR COMBO
# ==========================================
def salary_year_combo(request):

    current_year = datetime.now().year

    salary_year_combo = []

    for year in range(current_year - 5, current_year + 2):
        salary_year_combo.append({
            "id": year,
            "year_name": year
        })

    return JsonResponse({
        "salary_year_combo": salary_year_combo,
    })



# =========================================================
# EMPLOYEE SALARY SLIP PREVIEW
# =========================================================
def salary_slip_preview(request):
    try:

        emp_id = request.GET.get('emp_id')
        month = request.GET.get('month')
        year = request.GET.get('year')

        cursor = connection.cursor()

        # ==============================
        # EMPLOYEE + DEPARTMENT + DESIGNATION
        # ==============================
        cursor.execute("""
            SELECT
                e.employee_id,
                e.name,
                e.phn_no,
                dept.name,
                desig.designation
            FROM employee__personal__details e
            LEFT JOIN employee__organization__details eod
                ON eod.emp_id = e.employee_id
            LEFT JOIN employee__departments dept
                ON dept.id = eod.department
            LEFT JOIN employee__designations desig
                ON desig.id = eod.designation
            WHERE e.employee_id = %s
            LIMIT 1
        """, [
            emp_id
        ])

        row = cursor.fetchone()

        if not row:
            return JsonResponse({
                "success": False,
                "error": "Employee not found"
            }, status=404)


        # ==============================
        # EMPLOYEE DATA
        # ==============================
        employee = {
            "employee_id": row[0],
            "name": row[1] or "",
            "phone": row[2] or "",
            "department": row[3] or "-",
            "designation": row[4] or "-",
            "reference": f"SALARY-{year}-{month}"
        }


        # ==============================
        # SALARY HEAD DETAILS
        # ==============================
        cursor.execute("""
            SELECT
                th.tran_head_name,
                SUM(epss.amount)
            FROM employee__payroll__salary__sheet epss
            LEFT JOIN transaction__heads th
                ON th.id = epss.head_id
            WHERE epss.emp_id = %s
            AND epss.salary_month = %s
            AND epss.salary_year = %s
            GROUP BY epss.head_id, th.tran_head_name
            ORDER BY epss.head_id ASC
        """, [
            emp_id, month, year
        ])

        rows = cursor.fetchall()

        details = []
        total = 0

        for item in rows:

            amount = float(item[1] or 0)
            total += amount

            details.append({
                "head_name": item[0] or "",
                "amount": amount
            })


        # ==============================
        # RESPONSE
        # ==============================
        return JsonResponse({
            "success": True,
            "employee": employee,
            "details": details,
            "total": total
        })


    except Exception as e:

        print("SALARY SLIP ERROR >>>", str(e))
        return JsonResponse({
            "success": False,
            "error": str(e)
        }, status=500)


#==========================================
# SALARY SHEET REPORT PDF (print / download)
#==========================================
def salary_sheet_report_pdf(request):

    month = (request.GET.get("month") or "").strip()
    year = (request.GET.get("year") or "").strip()

    month_names = ['January', 'February', 'March', 'April', 'May', 'June',
                   'July', 'August', 'September', 'October', 'November', 'December']

    month_name = month_names[int(month) - 1] if month else ''

    # salary sheet er data (page e ja dekhay)
    data = build_sheet(month, year)

    # ---------- head column gulo (Basic, TA-DA...) ----------
    heads = []
    for row in data:
        for c in row["components"]:
            if c["head_id"] not in [h["head_id"] for h in heads]:
                heads.append({"head_id": c["head_id"], "head_name": c["head"]})

    # ---------- PDF ----------
    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer, pagesize=landscape(A4),
        leftMargin=20, rightMargin=20, topMargin=25, bottomMargin=25
    )

    styles = getSampleStyleSheet()

    # title (majhe)
    title_style = styles["Title"].clone("SalaryTitle")
    title_style.alignment = 1

    # subtitle (majhe, soja bold)
    subtitle_style = styles["Heading3"].clone("SalarySubtitle")
    subtitle_style.alignment = 1
    subtitle_style.fontName = "Helvetica-Bold"

    # total (dane)
    total_style = styles["Normal"].clone("SalaryTotal")
    total_style.alignment = 2
    total_style.fontSize = 10

    # table cell
    cell_style = styles["Normal"].clone("SalaryReportCell")
    cell_style.fontName = "Helvetica"
    cell_style.fontSize = 7
    cell_style.leading = 9
    cell_style.alignment = 1

    header_style = cell_style.clone("SalaryReportHeader")
    header_style.fontName = "Helvetica-Bold"
    header_style.textColor = colors.white

    def cell(value, header=False):
        text = escape(str(value if value is not None else ""))
        return Paragraph(text or "&nbsp;", header_style if header else cell_style)

    elements = []

    elements.append(Paragraph("TEAM SOLUTIONS BANGLADESH", title_style))
    elements.append(Paragraph(f"Salary Sheet of {month_name} {year}", subtitle_style))
    elements.append(Spacer(1, 10))

    # ---------- header row ----------
    header = [
        cell("SL", True), cell("Employee ID", True), cell("Name", True),
        cell("Department", True), cell("Designation", True)
    ]
    for h in heads:
        header.append(cell(h["head_name"], True))
    header.append(cell("Total", True))

    table_data = [header]

    # ---------- data rows ----------
    head_total = {h["head_id"]: 0 for h in heads}
    grand_total = 0

    for index, row in enumerate(data, 1):

        # ei employee er head onujayi taka (eki head duibar thakle jog)
        amount = {}
        for c in row["components"]:
            amount[c["head_id"]] = amount.get(c["head_id"], 0) + float(c["amount"] or 0)

        line = [
            cell(index),
            cell(row["employee_id"]),
            cell(row["name"]),
            cell(row["department"]),
            cell(row["designation"])
        ]

        for h in heads:
            value = amount.get(h["head_id"], 0)
            head_total[h["head_id"]] += value
            line.append(cell(f"{value:.2f}"))

        total = float(row["total"] or 0)
        grand_total += total
        line.append(cell(f"{total:.2f}"))

        table_data.append(line)

    # ---------- grand total row ----------
    if data:
        total_row = [cell("Grand Total", True), cell(""), cell(""), cell(""), cell("")]
        for h in heads:
            total_row.append(cell(f'{head_total[h["head_id"]]:.2f}', True))
        total_row.append(cell(f"{grand_total:.2f}", True))
        table_data.append(total_row)
    else:
        table_data.append([cell("No data found")] + [cell("")] * (len(heads) + 5))

    # ---------- column width ----------
    fixed = [20, 60, 70, 65, 65]                       # SL, ID, Name, Dept, Desig
    total_width = landscape(A4)[0] - 40                 # page width - margin
    head_width = (total_width - sum(fixed) - 55) / max(len(heads), 1)

    col_widths = fixed + [head_width] * len(heads) + [55]

    table = Table(table_data, repeatRows=1, colWidths=col_widths)

    table_style = [
        ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
        ("BACKGROUND", (0, 0), (-1, 0), colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 2),
        ("RIGHTPADDING", (0, 0), (-1, -1), 2),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]

    if data:
        table_style += [
            ("BACKGROUND", (0, -1), (-1, -1), colors.grey),
            ("SPAN", (0, -1), (4, -1)),                 # "Grand Total" 5 ghor jure
        ]
    else:
        table_style += [
            ("SPAN", (0, -1), (-1, -1)),                # "No data found" puro row jure
        ]

    table.setStyle(TableStyle(table_style))

    elements.append(table)
    elements.append(Spacer(1, 12))
    elements.append(Paragraph(f"<b>Total Salary:</b> {grand_total:.2f}", total_style))

    doc.build(elements)
    buffer.seek(0)

    response = HttpResponse(buffer, content_type="application/pdf")

    file_name = f"salary_sheet_{year}_{month}.pdf"

    # download=1 hole file namabe, na hole browser e khulbe
    if request.GET.get("download") == "1":
        response["Content-Disposition"] = f'attachment; filename="{file_name}"'
    else:
        response["Content-Disposition"] = f'inline; filename="{file_name}"'

    return response