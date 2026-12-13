from django.db import connection
from django.http import HttpResponse
from django.shortcuts import render
from django.utils import timezone
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from xml.sax.saxutils import escape



# =========================================================
# 1. FILTER following the selected combo values
# =========================================================
def get_filters(request):

    today = timezone.localdate().isoformat()

    main_head = request.GET.get('transactionmainheads', '')
    tran_method = request.GET.get('transaction_method', '')
    tran_group = request.GET.get('tran_group', '')
    category = request.GET.get('transaction_category', '')
    tran_head = request.GET.get('transaction_head', '')
    tran_with = request.GET.get('transaction_with', '')
    with_user = request.GET.get('transaction_with_user', '')
    start_date = request.GET.get('start_date') or today
    end_date = request.GET.get('end_date') or today

    sql = ""
    params = []

    if main_head:
        sql += " AND d.tran_type = %s"
        params.append(main_head)

    if tran_method and tran_method != 'Both':
        sql += " AND d.tran_method = %s"
        params.append(tran_method)

    if tran_group:
        sql += " AND d.tran_groupe_id = %s"
        params.append(tran_group)

    if category:
        sql += " AND th.category_id = %s"
        params.append(category)

    if tran_head:
        sql += " AND d.tran_head_id = %s"
        params.append(tran_head)

    if tran_with:
        sql += " AND d.tran_type_with = %s"
        params.append(tran_with)

    if with_user:
        sql += " AND d.tran_user = %s"
        params.append(with_user)

    selected = {
        'main_head': main_head,
        'tran_method': tran_method,
        'tran_group': tran_group,
        'tran_with': tran_with,
        'with_user': with_user,
    }

    return sql, params, start_date, end_date, selected


# =========================================================
# 2. REPORT ROW 
# =========================================================
def get_report_rows(filter_sql, filter_params, start_date, end_date):
    
    cursor = connection.cursor()

    sql = """
        SELECT
            d.tran_id,
            COALESCE(d.invoice_ref, '') AS invoice_ref,
            d.tran_date,
            COALESCE(mh.type_name, '') AS main_head_name,
            COALESCE(th.tran_head_name, '') AS tran_head_name,
            COALESCE(tw.tran_with_name, '') AS tran_with_name,
            COALESCE(d.tran_user, '') AS tran_user,
            COALESCE(m.user_name, '') AS user_name,
            COALESCE(doc.name, '') AS doctor_name,
            COALESCE(sr.name, '') AS sr_name,
            COALESCE(pu.user_name, '') AS patient_name,
            COALESCE(d.tran_by, '') AS tran_by,
            COALESCE(d.tran_method, '') AS tran_method,
            COALESCE(d.amount, 0) AS bill_amount,
            COALESCE(d.discount, 0) AS discount,
            COALESCE(d.receive, 0) AS receive,
            COALESCE(d.payment, 0) AS payment,
            COALESCE(d.due_col, 0) AS due_col,
            COALESCE(d.due_disc, 0) AS due_disc
        FROM transaction__details d
        LEFT JOIN transaction__mains m ON m.tran_id = d.tran_id
        LEFT JOIN transaction__main__heads mh ON mh.id = d.tran_type
        LEFT JOIN transaction__heads th ON th.id = d.tran_head_id
        LEFT JOIN transaction__withs tw ON tw.id = d.tran_type_with
        LEFT JOIN doctors_info doc ON doc.custom_doc_id = m.doctor_id
        LEFT JOIN item__sr_agents sr ON sr.custom_sr_id = m.sr_id
        LEFT JOIN user__infos pu ON pu.user_id = m.patient_id
        WHERE DATE(d.tran_date) >= %s
        AND DATE(d.tran_date) <= %s
    """ + filter_sql + """
        ORDER BY d.tran_type ASC, d.tran_date ASC, d.id ASC
    """

    params = [start_date, end_date] + filter_params

    cursor.execute(sql, params)

    columns = [col[0] for col in cursor.description]
    rows = [dict(zip(columns, row)) for row in cursor.fetchall()]

    # =====================================================
    # CALCULATION (note onujayi)
    # 1 Bill, 2 Discount
    # 3 Net      = 1 - 2
    # 4 Paid     = Receive + Payment
    # 5 Due Col, 6 Due Disc
    # 7 Due      = 3 - 4 - 6 - 5
    # =====================================================
    for row in rows:

        bill = float(row['bill_amount'] or 0)          # 1
        discount = float(row['discount'] or 0)         # 2
        receive = float(row['receive'] or 0)
        payment = float(row['payment'] or 0)
        due_col = float(row['due_col'] or 0)           # 5
        due_disc = float(row['due_disc'] or 0)         # 6

        net = bill - discount                          # 3
        paid = receive + payment                       # 4
        due = net - paid - due_disc - due_col          # 7

        row['net_amount'] = net
        row['paid'] = paid
        row['due'] = due

    return rows


# =========================================================
# 3. BALANCE 
# =========================================================
def get_balance(filter_sql, filter_params, date_sql, date_value):

    cursor = connection.cursor()

    sql = """
        SELECT
            COALESCE(SUM(d.receive), 0) - COALESCE(SUM(d.payment), 0)
        FROM transaction__details d
        LEFT JOIN transaction__heads th ON th.id = d.tran_head_id
        WHERE """ + date_sql + filter_sql

    params = [date_value] + filter_params

    cursor.execute(sql, params)

    return float(cursor.fetchone()[0] or 0)


# =========================================================
# 4. TOTAL 
# =========================================================
def get_totals(rows):

    totals = {
        'bill_amount': 0,
        'discount': 0,
        'net_amount': 0,
        'receive': 0,
        'payment': 0,
        'due_col': 0,
        'due_disc': 0,
        'due': 0,
    }

    for row in rows:
        for key in totals:
            totals[key] += float(row[key] or 0)

    return totals


# =========================================================
# REPORT PAGE
# =========================================================
def all_transaction_report(request):

    filter_sql, filter_params, start_date, end_date, selected = get_filters(request)

    rows = get_report_rows(filter_sql, filter_params, start_date, end_date)
    totals = get_totals(rows)

    opening_balance = get_balance(filter_sql, filter_params, "DATE(d.tran_date) < %s", start_date)

    closing_balance = get_balance(filter_sql, filter_params, "DATE(d.tran_date) <= %s", end_date)

    return render(request, 'all_transaction_report/report.html', {
        'rows': rows,
        'totals': totals,
        'opening_balance': opening_balance,
        'closing_balance': closing_balance,
        'start_date': start_date,
        'end_date': end_date,
        'selected': selected,
    })
# =========================================================
# REPORT PDF
# =========================================================
def all_transaction_report_pdf(request):

    filter_sql, filter_params, start_date, end_date, selected = get_filters(request)

    rows = get_report_rows(filter_sql, filter_params, start_date, end_date)
    totals = get_totals(rows)

    opening_balance = get_balance(filter_sql, filter_params, "DATE(d.tran_date) < %s", start_date)
    closing_balance = get_balance(filter_sql, filter_params, "DATE(d.tran_date) <= %s", end_date)

    # ---------- STYLE ----------
    styles = getSampleStyleSheet()

    cell_style = ParagraphStyle('cell', parent=styles['Normal'], fontSize=6.5, leading=8)
    head_style = ParagraphStyle('head', parent=styles['Normal'], fontName='Helvetica-Bold',
                                fontSize=7, leading=8, alignment=1)

    def cell(value, header=False):
        style = head_style if header else cell_style
        return Paragraph(escape(str(value if value is not None else '')), style)

    # ---------- TABLE ----------
    headers = [
        'SL', 'Tran ID', 'Invoice Ref', 'Date', 'Main Head', 'Product',
        'Transaction With', 'Tran User', 'User Name', 'Doctor', 'SR', 'Patient',
        'Transaction By', 'Method', 'Bill', 'Discount', 'Net', 'Receive',
        'Payment', 'Due Col', 'Due Disc', 'Due',
    ]

    table_data = [[cell(h, True) for h in headers]]

    for index, r in enumerate(rows, 1):
        table_data.append([
            cell(index),
            cell(r['tran_id']),
            cell(r['invoice_ref']),
            cell(r['tran_date']),
            cell(r['main_head_name']),
            cell(r['tran_head_name']),
            cell(r['tran_with_name']),
            cell(r['tran_user']),
            cell(r['user_name']),
            cell(r['doctor_name']),
            cell(r['sr_name']),
            cell(r['patient_name']),
            cell(r['tran_by']),
            cell(r['tran_method']),
            cell(f"{float(r['bill_amount']):.2f}"),
            cell(f"{float(r['discount']):.2f}"),
            cell(f"{float(r['net_amount']):.2f}"),
            cell(f"{float(r['receive']):.2f}"),
            cell(f"{float(r['payment']):.2f}"),
            cell(f"{float(r['due_col']):.2f}"),
            cell(f"{float(r['due_disc']):.2f}"),
            cell(f"{float(r['due']):.2f}"),

        ])

    if rows:
        total_row = [''] * 13 + ['Total']
        for key in ['bill_amount', 'discount', 'net_amount', 'receive', 'payment', 'due_col', 'due_disc', 'due']:
            total_row.append(f"{totals[key]:.2f}")
        table_data.append([cell(v, True) for v in total_row])
    else:
        table_data.append([cell('No transactions found')] + [''] * 21)

    widths = [18, 44, 40, 50, 40, 40, 46, 32, 42, 38, 28, 38, 38, 32] + [31] * 8
    table = Table(table_data, colWidths=widths, repeatRows=1)
    table.setStyle(TableStyle([
        ('GRID', (0, 0), (-1, -1), 0.35, colors.HexColor('#777777')),
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e9ecef')),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 2),
        ('RIGHTPADDING', (0, 0), (-1, -1), 2),
    ]))

    # ---------- BALANCE ----------
    balance_style = ParagraphStyle('balance', parent=styles['Normal'],
                                   fontName='Helvetica-Bold', fontSize=10)

    balance_table = Table([[
        Paragraph(f"Opening Balance: {opening_balance:.2f}", balance_style),
        Paragraph(f"Closing Balance: {closing_balance:.2f}", balance_style),
    ]], colWidths=[387, 387])
    balance_table.setStyle(TableStyle([
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#b8c0c8')),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#b8c0c8')),
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f5f6f7')),
    ]))

    # ---------- PDF ----------
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'inline; filename="all_transaction_report.pdf"'

    document = SimpleDocTemplate(
        response,
        pagesize=landscape(A4),
        rightMargin=10 * mm, leftMargin=10 * mm,
        topMargin=14 * mm, bottomMargin=14 * mm,
    )

    title_style = ParagraphStyle('title', parent=styles['Title'], fontSize=14, alignment=1)
    meta_style = ParagraphStyle('meta', parent=styles['Normal'], fontSize=8, alignment=1)

    elements = [
        Paragraph('All Transaction Report', title_style),
        Paragraph(f"Start Date: <b>{escape(start_date)}</b> &nbsp;&nbsp; "
                  f"End Date: <b>{escape(end_date)}</b>", meta_style),
        Spacer(1, 6),
        balance_table,
        Spacer(1, 8),
        table,
    ]

    document.build(elements)
    return response





