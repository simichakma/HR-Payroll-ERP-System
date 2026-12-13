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
# 1. FILTER from the selected combo values
# =========================================================
def get_filters(request):

    today = timezone.localdate().isoformat()

    main_head = request.GET.get('transactionmainheads') or request.GET.get('main_head', '')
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
# 2. STATEMENT from transaction__details 
# =========================================================
def get_statement_rows(filter_sql, filter_params, start_date, end_date):

    cursor = connection.cursor()

    sql = """
        SELECT
            COALESCE(d.invoice_ref, d.tran_id, '') AS invoice_no,
            d.tran_date,
            COALESCE(mh.type_name, '') AS main_head_name,
            COALESCE(th.tran_head_name, '') AS tran_head_name,
            COALESCE(tw.tran_with_name, '') AS tran_with_name,
            COALESCE(d.payment_mode, '') AS payment_mode,
            COALESCE(d.amount, 0) AS bill_amount,
            COALESCE(d.discount, 0) AS discount,
            COALESCE(d.receive, 0) AS receive,
            COALESCE(d.payment, 0) AS payment
        FROM transaction__details d
        LEFT JOIN transaction__main__heads mh ON mh.id = d.tran_type
        LEFT JOIN transaction__heads th ON th.id = d.tran_head_id
        LEFT JOIN transaction__withs tw ON tw.id = d.tran_type_with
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
    # CALCULATION
    # Net = Bill - Discount
    # payment_mode 'receive' hole Payment = 0
    # payment_mode 'payment' hole Receive = 0
    # =====================================================
    for row in rows:

        bill = float(row['bill_amount'] or 0)
        discount = float(row['discount'] or 0)
        receive = float(row['receive'] or 0)
        payment = float(row['payment'] or 0)
        mode = row['payment_mode'].lower()

        if mode == 'receive':
            payment = 0
        elif mode == 'payment':
            receive = 0

        row['net_amount'] = bill - discount
        row['discount'] = discount
        row['receive'] = receive
        row['payment'] = payment

    return rows


# =========================================================
# 3. BALANCE 
# =========================================================
def get_balance(filter_sql, filter_params, date_sql, date_value):

    cursor = connection.cursor()

    sql = """
        SELECT
            COALESCE(SUM(
                CASE WHEN LOWER(COALESCE(d.payment_mode, '')) = 'payment'
                     THEN 0 ELSE COALESCE(d.receive, 0) END
            ), 0)
            -
            COALESCE(SUM(
                CASE WHEN LOWER(COALESCE(d.payment_mode, '')) = 'receive'
                     THEN 0 ELSE COALESCE(d.payment, 0) END
            ), 0)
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
        'net_amount': 0,
        'discount': 0,
        'receive': 0,
        'payment': 0,
    }

    for row in rows:
        for key in totals:
            totals[key] += float(row[key] or 0)

    return totals


# =========================================================
# DETAILS STATEMENT PAGE
# =========================================================
def details_statement(request):

    filter_sql, filter_params, start_date, end_date, selected = get_filters(request)

    rows = get_statement_rows(filter_sql, filter_params, start_date, end_date)
    totals = get_totals(rows)

    opening_balance = get_balance(filter_sql, filter_params, "DATE(d.tran_date) < %s", start_date)
    closing_balance = get_balance(filter_sql, filter_params, "DATE(d.tran_date) <= %s", end_date)

    return render(request, 'details_statement/list.html', {
        'rows': rows,
        'totals': totals,
        'opening_balance': opening_balance,
        'closing_balance': closing_balance,
        'start_date': start_date,
        'end_date': end_date,
        'selected': selected,
    })


# =========================================================
# DETAILS STATEMENT PDF
# =========================================================
def details_statement_pdf(request):

    filter_sql, filter_params, start_date, end_date, selected = get_filters(request)

    rows = get_statement_rows(filter_sql, filter_params, start_date, end_date)
    totals = get_totals(rows)

    opening_balance = get_balance(filter_sql, filter_params, "DATE(d.tran_date) < %s", start_date)
    closing_balance = get_balance(filter_sql, filter_params, "DATE(d.tran_date) <= %s", end_date)

    # ---------- STYLE ----------
    styles = getSampleStyleSheet()

    cell_style = ParagraphStyle('cell', parent=styles['Normal'], fontSize=7, leading=8.5)
    head_style = ParagraphStyle('head', parent=styles['Normal'], fontName='Helvetica-Bold',
                                fontSize=7.5, leading=9, alignment=1)

    def cell(value, header=False):
        style = head_style if header else cell_style
        return Paragraph(escape(str(value if value is not None else '')), style)

    # ---------- TABLE ----------
    headers = [
        'SL', 'Invoice No', 'Date', 'Main Head', 'Product', 'Transaction With',
        'Net', 'Discount', 'Receive', 'Payment',
    ]

    table_data = [[cell(h, True) for h in headers]]

    for index, r in enumerate(rows, 1):
        table_data.append([
            cell(index),
            cell(r['invoice_no']),
            cell(r['tran_date']),
            cell(r['main_head_name']),
            cell(r['tran_head_name']),
            cell(r['tran_with_name']),
            cell(f"{r['net_amount']:.2f}"),
            cell(f"{r['discount']:.2f}"),
            cell(f"{r['receive']:.2f}"),
            cell(f"{r['payment']:.2f}"),
        ])

    if rows:
        total_row = [''] * 5 + ['Total']
        for key in ['net_amount', 'discount', 'receive', 'payment']:
            total_row.append(f"{totals[key]:.2f}")
        table_data.append([cell(v, True) for v in total_row])
    else:
        table_data.append([cell('No detail transactions found')] + [''] * 9)

    widths = [25, 95, 95, 85, 130, 110, 60, 60, 60, 60]
    table = Table(table_data, colWidths=widths, repeatRows=1)
    table.setStyle(TableStyle([
        ('GRID', (0, 0), (-1, -1), 0.35, colors.HexColor('#777777')),
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e9ecef')),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 3),
        ('RIGHTPADDING', (0, 0), (-1, -1), 3),
    ]))

    # ---------- BALANCE ----------
    balance_style = ParagraphStyle('balance', parent=styles['Normal'],
                                   fontName='Helvetica-Bold', fontSize=10)

    balance_table = Table([[
        Paragraph(f"Opening Balance: {opening_balance:.2f}", balance_style),
        Paragraph(f"Closing Balance: {closing_balance:.2f}", balance_style),
    ]], colWidths=[390, 390])
    balance_table.setStyle(TableStyle([
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#b8c0c8')),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#b8c0c8')),
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f5f6f7')),
    ]))

    # ---------- PDF ----------
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'inline; filename="details_statement.pdf"'

    document = SimpleDocTemplate(
        response,
        pagesize=landscape(A4),
        rightMargin=10 * mm, leftMargin=10 * mm,
        topMargin=12 * mm, bottomMargin=12 * mm,
    )

    title_style = ParagraphStyle('title', parent=styles['Title'], fontSize=14, alignment=1)
    meta_style = ParagraphStyle('meta', parent=styles['Normal'], fontSize=8, alignment=1)

    elements = [
        Paragraph('Details Statement', title_style),
        Paragraph(f"Start Date: <b>{escape(start_date)}</b> &nbsp;&nbsp; "
                  f"End Date: <b>{escape(end_date)}</b>", meta_style),
        Spacer(1, 6),
        balance_table,
        Spacer(1, 8),
        table,
    ]

    document.build(elements)
    return response