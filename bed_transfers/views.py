from django.shortcuts import render

from django.http import JsonResponse
from django.db import connection
from datetime import datetime



def add_bed_transfer(request):
    return render(request, 'bed_transfers/bed_transfers.html')


def save_bed_transfer(request):
    if request.method == "POST":
        booking_id = request.POST.get('booking_id')
        user_id = request.POST.get('user_id')
        from_category_id = request.POST.get('from_category_id')
        from_bed = request.POST.get('from_bed')
        to_category_id = request.POST.get('to_category_id')
        to_bed = request.POST.get('to_bed')
        transfer_date = request.POST.get('transfer_date')
        transfer_by = request.session.get('user_id', '')
        bedStatus = request.POST.get('status')

        if transfer_date:
            transfer_date = transfer_date.replace('T', ' ')
        else:
            transfer_date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        if not from_bed:
            return JsonResponse({"status": "failed", "message": "This guest has no bed, transfer is not possible!"})

        if str(from_bed) == str(to_bed):
            return JsonResponse({"status": "failed", "message": "Cannot transfer to the same bed!"})

        cursor = connection.cursor()

        # CHECK NEW BED IS VACANT
        sql = """
            SELECT occupancy FROM hotel__bed__info
            WHERE id = %s
        """
        cursor.execute(sql, [to_bed])
        row = cursor.fetchone()

        if not row or row[0] != 'vacant':
            return JsonResponse({"status": "failed", "message": "This bed is not vacant!"})

        # TRANSFER SAVE
        sql = """
            INSERT INTO hotel__bed__transfers
            (booking_id, user_id, from_category_id, from_bed,
             to_category_id, to_bed, transfer_date, transfer_by, status)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        params = [booking_id, user_id, from_category_id, from_bed,
                  to_category_id, to_bed, transfer_date, transfer_by, bedStatus]

        cursor.execute(sql, params)

        # OLD BED VACANT
        sql = """
            UPDATE hotel__bed__info SET occupancy = 'vacant'
            WHERE id = %s
        """
        cursor.execute(sql, [from_bed])

        # NEW BED OCCUPIED
        sql = """
            UPDATE hotel__bed__info SET occupancy = 'occupied'
            WHERE id = %s
        """
        cursor.execute(sql, [to_bed])

        # UPDATE GUEST BED
        sql = """
            UPDATE hotel__guests__info SET Bed_Category = %s, bed_info = %s
            WHERE id = %s
        """
        cursor.execute(sql, [to_category_id, to_bed, booking_id])

        return JsonResponse({"status": "success", "message": "Transfer Successful!"})

    return JsonResponse({"status": "failed", "message": "Invalid entry!"})


def update_bed_transfer(request):
    if request.method == "POST":
        transfer_date = request.POST.get('transfer_date')
        bedStatus = request.POST.get('status')
        transfer_id = request.POST.get('transfer_id')

        if transfer_date:
            transfer_date = transfer_date.replace('T', ' ')

        cursor = connection.cursor()
        sql = """
            UPDATE hotel__bed__transfers
            SET transfer_date = %s, status = %s, updated_at = NOW()
            WHERE id = %s
        """
        params = [transfer_date, bedStatus, transfer_id]

        cursor.execute(sql, params)

        return JsonResponse({"status": "success", "message": "Updated Successfully!"})

    return JsonResponse({"status": "failed", "message": "Invalid entry!"})


def load_bed_transfer(request):

    user_id = request.GET.get('user_id', '')

    cursor = connection.cursor()
    sql = """
        select
        bt.id as id,
        bt.booking_id as booking_id,
        bt.user_id as user_id,
        hg.guest_name as guest_name,
        bt.from_category_id as from_category_id,
        fc.name as from_category,
        bt.from_bed as from_bed,
        fb.bed_no as from_bed_no,
        bt.to_category_id as to_category_id,
        tc.name as to_category,
        bt.to_bed as to_bed,
        tb.bed_no as to_bed_no,
        DATE_FORMAT(bt.transfer_date, '%%Y-%%m-%%dT%%H:%%i') as transfer_date,
        bt.transfer_by as transfer_by,
        bt.status as status
        from hotel__bed__transfers bt
        left join hotel__guests__info hg
            on hg.guest_id COLLATE utf8mb4_unicode_ci = bt.user_id COLLATE utf8mb4_unicode_ci
        left join hotel__bed__categories fc on fc.id = bt.from_category_id
        left join hotel__bed__info fb on fb.id = bt.from_bed
        left join hotel__bed__categories tc on tc.id = bt.to_category_id
        left join hotel__bed__info tb on tb.id = bt.to_bed
    """

    params = []

    # guest select kora thakle shudhu tar list
    if user_id:
        sql += " where bt.user_id = %s"
        params.append(user_id)

    sql += " ORDER BY bt.id DESC"

    cursor.execute(sql, params)

    bed_transfer_list = [
        {
            "id": row[0],
            "booking_id": row[1],
            "user_id": row[2],
            "guest_name": row[3] or "",
            "from_category_id": row[4],
            "from_category": row[5] or "",
            "from_bed": row[6],
            "from_bed_no": row[7] or "",
            "to_category_id": row[8],
            "to_category": row[9] or "",
            "to_bed": row[10],
            "to_bed_no": row[11] or "",
            "transfer_date": row[12] or "",
            "transfer_by": row[13] or "",
            "status": row[14]
        }
        for row in cursor.fetchall()
    ]
    return JsonResponse({
        "bed_transfer_list": bed_transfer_list,
    })

def remove_bed_transfer(request):
    if request.method == "POST":

        transfer_id = request.POST.get('transfer_id')

        cursor = connection.cursor()

        sql = """
            DELETE FROM hotel__bed__transfers
            WHERE id = %s
        """

        cursor.execute(sql, [transfer_id])

        return JsonResponse({
            "status": "success",
            "message": "Deleted Successfully!"
        })

    return JsonResponse({
        "status": "failed",
        "message": "Invalid Request!"
    })


def search_bed_guest(request):

    search = request.GET.get('search', '').strip()

    if not search:
        return JsonResponse({"status": "success", "results": []})

    like = '%' + search + '%'

    cursor = connection.cursor()
    sql = """
        select
        hg.id as booking_id,
        hg.guest_id as guest_id,
        hg.guest_name as guest_name,
        hg.mobile as mobile,
        hg.address as address,
        hg.Bed_Category as category_id,
        bc.name as category_name,
        bi.id as bed_id,
        bi.bed_no as bed_no
        from hotel__guests__info hg
        left join hotel__bed__categories bc on bc.id = hg.Bed_Category
        left join hotel__bed__info bi
            on (
                bi.id = hg.bed_info
                or (
                    bi.category_id = hg.Bed_Category
                    and bi.bed_no COLLATE utf8mb4_unicode_ci = hg.bed_info COLLATE utf8mb4_unicode_ci
                )
            )
        where (
            hg.guest_id LIKE %s
            or hg.guest_name LIKE %s
            or hg.mobile LIKE %s
        )
        ORDER BY hg.guest_name ASC
        LIMIT 50
    """

    params = [like, like, like]

    cursor.execute(sql, params)

    results = [
        {
            "id": row[0],
            "guest_id": row[1],
            "guest_name": row[2] or "",
            "mobile": row[3] or "",
            "address": row[4] or "",
            "category_id": row[5],
            "category_name": row[6] or "",
            "bed_id": row[7],
            "bed_no": row[8] or ""
        }
        for row in cursor.fetchall()
    ]

    return JsonResponse({
        "status": "success",
        "results": results,
    })


def load_bed_category_combo(request):

    cursor = connection.cursor()
    sql = """
        select
        s.id as id,
        s.name as name
        from hotel__bed__categories s
        where s.status = 1
        ORDER BY s.name ASC
    """

    params = []

    cursor.execute(sql, params)

    category_combo = [
        {
            "id": row[0],
            "name": row[1]
        }
        for row in cursor.fetchall()
    ]
    return JsonResponse({
        "category_combo": category_combo,
    })


def load_vacant_bed_combo(request):

    category_id = request.GET.get('category_id')

    cursor = connection.cursor()
    sql = """
        select
        s.id as id,
        s.bed_no as bed_no
        from hotel__bed__info s
        where s.category_id = %s
        and s.status = 1
        and s.occupancy = 'vacant'
        ORDER BY s.bed_no ASC
    """

    params = [category_id]

    cursor.execute(sql, params)

    bed_combo = [
        {
            "id": row[0],
            "bed_no": row[1]
        }
        for row in cursor.fetchall()
    ]
    return JsonResponse({
        "bed_combo": bed_combo,
    })

def load_bed_status(request):

    bed_filter = request.GET.get('filter', 'vacant')

    cursor = connection.cursor()

    # SUMMARY (total / vacant / occupied)
    sql = """
        select
        count(*) as total,
        sum(case when bi.occupancy = 'vacant' then 1 else 0 end) as vacant,
        sum(case when bi.occupancy = 'occupied' then 1 else 0 end) as occupied
        from hotel__bed__info bi
        where bi.status = 1
    """
    cursor.execute(sql, [])
    row = cursor.fetchone()

    summary = {
        "total": int(row[0] or 0),
        "vacant": int(row[1] or 0),
        "occupied": int(row[2] or 0)
    }

    # BED LIST
    sql = """
        select
        bi.id as id,
        bi.category_id as category_id,
        bc.name as category_name,
        bi.bed_no as bed_no,
        bi.occupancy as occupancy,
        hg.guest_id as guest_id,
        hg.guest_name as guest_name
        from hotel__bed__info bi
        left join hotel__bed__categories bc on bc.id = bi.category_id
        left join hotel__guests__info hg
            on hg.status = 1
            and (
                hg.bed_info = bi.id
                or (
                    hg.Bed_Category = bi.category_id
                    and hg.bed_info COLLATE utf8mb4_unicode_ci = bi.bed_no COLLATE utf8mb4_unicode_ci
                )
            )
        where bi.status = 1
    """

    params = []

    if bed_filter == 'vacant':
        sql += " and bi.occupancy = %s"
        params.append('vacant')
    elif bed_filter == 'occupied':
        sql += " and bi.occupancy = %s"
        params.append('occupied')

    sql += " ORDER BY bc.name ASC, bi.bed_no ASC"

    cursor.execute(sql, params)

    bed_status = [
        {
            "id": row[0],
            "category_id": row[1],
            "category_name": row[2] or "",
            "bed_no": row[3] or "",
            "occupancy": row[4] or "",
            "guest_id": row[5] or "",
            "guest_name": row[6] or ""
        }
        for row in cursor.fetchall()
    ]

    return JsonResponse({
        "summary": summary,
        "bed_status": bed_status,
    })