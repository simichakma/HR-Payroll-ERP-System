from django.shortcuts import render
from django.utils import timezone
from django.http import JsonResponse
from django.db import connection


def transaction_with_user_form(request):
    return render(request, 'transaction_with_user/transaction_with_user_form.html')

def load_transaction_with_user(request):
    
    page = int(request.GET.get('page', 1))
    limit = min(max(int(request.GET.get('limit', 10)), 1), 100)
    transactionmainheads_id = request.GET.get('transactionmainheads_id')
    search = (request.GET.get('search') or '').strip()

    offset = (page - 1) * limit

    # search_sql = " WHERE 1 = 1 "
    search_sql = " "
    params = []

    if transactionmainheads_id:
        search_sql += " AND u.tran_user_type = %s "
        params.append(transactionmainheads_id)

    if search:
        search_sql += " AND (u.user_name LIKE %s OR u.user_phone LIKE %s OR u.user_id LIKE %s) "
        like = f"%{search}%"
        params.extend([like, like, like])

    cursor = connection.cursor()
    sql = f"""
        SELECT
            u.tran_user_type AS transaction_main_head_id,
            tmh.type_name    AS transaction_main_head_name,
            u.tran_method    AS transaction_method,
            u.tran_user_type AS transaction_with,
            tw.tran_with_name AS transaction_with_name,
            u.user_id, u.user_name, u.user_phone, u.user_email,
            u.gender, u.address, u.status
        FROM user__infos u
        LEFT JOIN transaction__main__heads tmh ON u.tran_user_type = tmh.id
        LEFT JOIN transaction__withs tw ON u.tran_user_type = tw.id
        WHERE u.tran_user_type IS NOT NULL
        {search_sql}
        ORDER BY u.tran_user_type, u.user_id
        LIMIT %s OFFSET %s
    """

    params.extend([limit, offset])

    with connection.cursor() as cursor:
        cursor.execute(sql, params)
        columns = [c[0] for c in cursor.description]
        rows = [dict(zip(columns, r)) for r in cursor.fetchall()]

    return JsonResponse({"transaction_with_list": rows})

    # transaction_with_list = [
    #     {
    #         "transaction_main_head_id": row[0],
    #         "transaction_main_head_name": row[1],
    #         "transaction_method": row[2],
    #         "transaction_with": row[3],
    #         "transaction_with_name": row[4],
    #         "user_id": row[5],
    #         "user_name": row[6],
    #         "user_phone": row[7],
    #         "gender": row[8],
    #         "address": row[9],
    #         "status": row[10],
    #     }
    #     for row in cursor.fetchall()
    # ]

    # print(transaction_with_list);

    # return JsonResponse({
    #     "transaction_with_list": transaction_with_list,
    # })


def transaction_with_user_fetch_data(request):
    tran_with_id = request.GET.get('tran_with_id')

    cursor = connection.cursor()
    sql = """
        SELECT
        a.id as id,
        a.tran_with_name as name,
        a.tran_method as method
        FROM transaction__withs a
        WHERE a.id = %s
    """

    params = [tran_with_id]

    cursor.execute(sql, params)

    data = [
        {
            "id": row[0],
            "name": row[1],
            "method": row[2]
        }
        for row in cursor.fetchall()
    ]
    return JsonResponse({
        "data": data,
    })

def save_transaction_with_user(request):
    if request.method == "POST":
        transactionmainheads_id = request.POST.get('transactionmainheads_id')
        tran_method = request.POST.get('tran_method')
        tran_with = request.POST.get('tran_with')

        cursor = connection.cursor()
        sql = """
            INSERT INTO transaction__withs (tran_type, tran_method, tran_with_name)
            VALUES (%s, %s, %s)
        """
        params = [transactionmainheads_id, tran_method, tran_with]

        cursor.execute(sql, params)

        return JsonResponse({"status":"success","message":"Save Successfull!"})
    
    return JsonResponse({"status":"faield","message":"Invalid entry!"})

def update_transaction_with_user(request):
    if request.method == "POST":      
        transactionmainheads_id = request.POST.get('transactionmainheads_id')
        tran_method = request.POST.get('tran_method')
        tran_with_id = request.POST.get('tran_with_id') # WHERE
        tran_with = request.POST.get('tran_with')

        cursor = connection.cursor()
        sql = """
            UPDATE transaction__withs 
            SET tran_type = %s, tran_method = %s, tran_with_name = %s
            WHERE id = %s
        """
        params = [transactionmainheads_id, tran_method, tran_with, tran_with_id]

        cursor.execute(sql, params)

        return JsonResponse({"status":"success","message":"Updated Successfull!"})
    
    return JsonResponse({"status":"faield","message":"Invalid entry!"})

def delete_transaction_with_user(request):
    tran_with_id = request.POST.get('tran_with_id')

    print(tran_with_id);
    cursor = connection.cursor()
    sql = """
        DELETE 
        FROM transaction__withs
        WHERE id = %s
    """

    params = [tran_with_id]

    cursor.execute(sql, params)

    return JsonResponse({"status":"remove","message":"Remove Successfull!"})
