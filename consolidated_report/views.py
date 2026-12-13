from django.shortcuts import render
from django.http import HttpResponse
from django.db import connection
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from xml.sax.saxutils import escape



def load_consolidated_report(request):

    today = datetime.now().strftime('%Y-%m-%d')

    main_head = request.GET.get('transactionmainheads') or request.GET.get('main_head', '')
    tran_method = request.GET.get('transaction_method', '')
    tran_group = request.GET.get('tran_group', '')
    category = request.GET.get('transaction_category', '')
    tran_head = request.GET.get('transaction_head', '')
    tran_with = request.GET.get('transaction_with', '')
    with_user = request.GET.get('transaction_with_user', '')
    start_date = request.GET.get('start_date') or today
    end_date = request.GET.get('end_date') or today

    # ---------- FILTER ----------
    filter_sql = ""
    filter_params = []

    if main_head:
        filter_sql += " AND d.tran_type = %s"
        filter_params.append(main_head)

    if tran_method and tran_method != 'Both':
        filter_sql += " AND d.tran_method = %s"
        filter_params.append(tran_method)

    if tran_group:
        filter_sql += " AND d.tran_groupe_id = %s"
        filter_params.append(tran_group)

    if category:
        filter_sql += " AND th.category_id = %s"
        filter_params.append(category)

    if tran_head:
        filter_sql += " AND d.tran_head_id = %s"
        filter_params.append(tran_head)

    if tran_with:
        filter_sql += " AND d.tran_type_with = %s"
        filter_params.append(tran_with)

    if with_user:
        filter_sql += " AND d.tran_user = %s"
        filter_params.append(with_user)

    cursor = connection.cursor()

    # ---------- LIST (one row per invoice) ----------
    sql = """
        select
        d.tran_id as tran_id,
        MAX(COALESCE(d.invoice_ref, '')) as invoice_ref,
        MIN(d.tran_date) as tran_date,
        MAX(COALESCE(mh.type_name, '')) as main_head_name,
        MAX(COALESCE(tw.tran_with_name, '')) as tran_with_name,
        MAX(COALESCE(d.tran_user, '')) as tran_user,
        MAX(COALESCE(m.user_name, '')) as user_name,
        MAX(COALESCE(doc.name, '')) as doctor_name,
        MAX(COALESCE(sr.name, '')) as sr_name,
        MAX(COALESCE(pu.user_name, '')) as patient_name,
        MAX(COALESCE(d.tran_by, '')) as tran_by,
        MAX(COALESCE(d.tran_method, '')) as tran_method,
        COALESCE(SUM(d.amount), 0) as bill_amount,
        COALESCE(SUM(d.discount), 0) as discount,
        COALESCE(SUM(d.receive), 0) as receive,
        COALESCE(SUM(d.payment), 0) as payment,
        COALESCE(SUM(d.due_col), 0) as due_col,
        COALESCE(SUM(d.due_disc), 0) as due_disc
        from transaction__details d
        left join transaction__mains m on m.tran_id = d.tran_id
        left join transaction__main__heads mh on mh.id = d.tran_type
        left join transaction__heads th on th.id = d.tran_head_id
        left join transaction__withs tw on tw.id = d.tran_type_with
        left join doctors_info doc on doc.custom_doc_id = m.doctor_id
        left join item__sr_agents sr on sr.custom_sr_id = m.sr_id
        left join user__infos pu on pu.user_id = m.patient_id
        where DATE(d.tran_date) >= %s
        and DATE(d.tran_date) <= %s
    """ + filter_sql + """
        GROUP BY d.tran_id
        ORDER BY MIN(d.tran_type) ASC, MIN(d.tran_date) ASC
    """

    params = [start_date, end_date] + filter_params

    cursor.execute(sql, params)

    report_list = []

    for row in cursor.fetchall():

        bill = float(row[12])          # 1 Bill
        discount = float(row[13])      # 2 Discount
        receive = float(row[14])
        payment = float(row[15])
        due_col = float(row[16])       # 5 Due Col
        due_disc = float(row[17])      # 6 Due Disc

        paid = receive + payment                    # 4 Paid = Receive + Payment

        # Net and Due are calculated only when there is a bill
        # Bill = 0 means it is only a payment / receive entry -> Net 0, Due 0
        if bill > 0:
            net = bill - discount                   # 3 Net  = 1 - 2
            remaining = net - paid - due_disc - due_col  # 7 Due  = 3 - 4 - 6 - 5

            if remaining > 0:
                due = remaining      # not fully paid -> show the remaining amount
            else:
                due = 0         # fully paid -> Due 0
        else:
            net = 0
            due = 0             # no bill, only a payment entry -> Due 0

        report_list.append({
            "tran_id": row[0],
            "invoice_ref": row[1],
            "tran_date": row[2],
            "main_head_name": row[3],
            "tran_with_name": row[4],
            "tran_user": row[5],
            "user_name": row[6],
            "doctor_name": row[7],
            "sr_name": row[8],
            "patient_name": row[9],
            "tran_by": row[10],
            "tran_method": row[11],
            "bill_amount": bill,
            "discount": discount,
            "net_amount": net,
            "receive": receive,
            "payment": payment,
            "due": due,
            "due_col": due_col,
            "due_disc": due_disc,
        })

    # ---------- TOTAL ----------
    totals = {
        "bill_amount": sum(r["bill_amount"] for r in report_list),
        "discount": sum(r["discount"] for r in report_list),
        "net_amount": sum(r["net_amount"] for r in report_list),
        "receive": sum(r["receive"] for r in report_list),
        "payment": sum(r["payment"] for r in report_list),
        "due": sum(r["due"] for r in report_list),
        "due_col": sum(r["due_col"] for r in report_list),
        "due_disc": sum(r["due_disc"] for r in report_list),
    }

    # ---------- OPENING BALANCE (up to before the start date) ----------
    sql = """
        select
        COALESCE(SUM(d.receive), 0) - COALESCE(SUM(d.payment), 0)
        from transaction__details d
        left join transaction__heads th on th.id = d.tran_head_id
        where DATE(d.tran_date) < %s
    """ + filter_sql

    cursor.execute(sql, [start_date] + filter_params)
    opening_balance = float(cursor.fetchone()[0] or 0)

    # ---------- CLOSING BALANCE (up to the end date) ----------
    sql = """
        select
        COALESCE(SUM(d.receive), 0) - COALESCE(SUM(d.payment), 0)
        from transaction__details d
        left join transaction__heads th on th.id = d.tran_head_id
        where DATE(d.tran_date) <= %s
    """ + filter_sql

    cursor.execute(sql, [end_date] + filter_params)
    closing_balance = float(cursor.fetchone()[0] or 0)

    return {
        "rows": report_list,
        "totals": totals,
        "opening_balance": opening_balance,
        "closing_balance": closing_balance,
        "start_date": start_date,
        "end_date": end_date,
        "selected": {
            "main_head": main_head,
            "tran_method": tran_method,
            "tran_group": tran_group,
            "tran_with": tran_with,
            "with_user": with_user,
        },
    }


def consolidated_report(request):

    data = load_consolidated_report(request)

    return render(request, 'consolidated_report/list.html', data)


def consolidated_report_pdf(request):

    data = load_consolidated_report(request)

    styles = getSampleStyleSheet()
    cell_style = ParagraphStyle('cell', parent=styles['Normal'], fontSize=7, leading=8.5)
    head_style = ParagraphStyle('head', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=7.5, alignment=1)

    # ---------- TABLE ----------
    table_data = [[
        Paragraph(h, head_style) for h in
        ['SL', 'Tran ID', 'Invoice Ref', 'Date', 'Main Head', 'Transaction With', 'Method',
         'Bill', 'Discount', 'Net', 'Receive', 'Payment', 'Due Col', 'Due Disc', 'Due']
    ]]

    for index, r in enumerate(data["rows"], 1):
        table_data.append([
            Paragraph(str(index), cell_style),
            Paragraph(escape(str(r["tran_id"])), cell_style),
            Paragraph(escape(str(r["invoice_ref"])), cell_style),
            Paragraph(escape(str(r["tran_date"])), cell_style),
            Paragraph(escape(str(r["main_head_name"])), cell_style),
            Paragraph(escape(str(r["tran_with_name"])), cell_style),
            Paragraph(escape(str(r["tran_method"])), cell_style),
            Paragraph(f'{r["bill_amount"]:.2f}', cell_style),
            Paragraph(f'{r["discount"]:.2f}', cell_style),
            Paragraph(f'{r["net_amount"]:.2f}', cell_style),
            Paragraph(f'{r["receive"]:.2f}', cell_style),
            Paragraph(f'{r["payment"]:.2f}', cell_style),
            Paragraph(f'{r["due_col"]:.2f}', cell_style),
            Paragraph(f'{r["due_disc"]:.2f}', cell_style),
            Paragraph(f'{r["due"]:.2f}', cell_style),
        ])

    t = data["totals"]
    table_data.append(
        [''] * 6 + [Paragraph('Total', head_style)] + [
            Paragraph(f'{t[key]:.2f}', head_style)
            for key in ['bill_amount', 'discount', 'net_amount', 'receive',
                        'payment', 'due_col', 'due_disc', 'due']
        ]
    )

    widths = [22, 62, 62, 70, 60, 80, 42] + [47] * 8
    table = Table(table_data, colWidths=widths, repeatRows=1)
    table.setStyle(TableStyle([
        ('GRID', (0, 0), (-1, -1), 0.35, colors.grey),
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e9ecef')),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 2),
        ('RIGHTPADDING', (0, 0), (-1, -1), 2),
    ]))

    # ---------- BALANCE ----------
    balance_table = Table([[
        Paragraph(f'<b>Opening Balance:</b> {data["opening_balance"]:.2f}', styles['Normal']),
        Paragraph(f'<b>Closing Balance:</b> {data["closing_balance"]:.2f}', styles['Normal']),
    ]], colWidths=[387, 387])
    balance_table.setStyle(TableStyle([
        ('BOX', (0, 0), (-1, -1), 0.5, colors.grey),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f5f6f7')),
    ]))

    # ---------- PDF ----------
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'inline; filename="consolidated_report.pdf"'

    document = SimpleDocTemplate(
        response, pagesize=landscape(A4),
        rightMargin=10 * mm, leftMargin=10 * mm, topMargin=14 * mm, bottomMargin=14 * mm,
    )

    document.build([
        Paragraph('Consolidated Report', styles['Title']),
        Paragraph(f'Start Date: <b>{data["start_date"]}</b> &nbsp;&nbsp; End Date: <b>{data["end_date"]}</b>', styles['Normal']),
        Spacer(1, 8),
        balance_table,
        Spacer(1, 8),
        table,
    ])

    return response