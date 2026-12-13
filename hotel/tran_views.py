import json
import traceback
from datetime import datetime
from django.db import connection, transaction
from django.db.models.sql import AND
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render, redirect
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from . import tran_views
from io import BytesIO
from xml.sax.saxutils import escape
from django.http import HttpResponse
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from django.db import connection


# =========================================================
# HOTEL CONFIG
# =========================================================

HOTEL_TRAN_TYPE = 8
HOTEL_PREFIX = "HTL"

def dictfetchall(cursor):
    columns = [col[0] for col in cursor.description]

    return [dict(zip(columns, row))for row in cursor.fetchall()]


def get_login_location(request):
    location_id = (request.session.get("loc_id")or request.session.get("location_id"))
    location_name = (request.session.get("location_name") or "")

    if location_id:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT
                    id,
                    division
                FROM location__infos
                WHERE id = %s
                LIMIT 1
            """, [location_id])

            row = cursor.fetchone()

        if row:
            return row[0], row[1]
        
    return "", ""


def get_transaction_user(request):
    tran_by = None

    if request.user.is_authenticated:
        tran_by = (request.user.username or str(request.user.id))

    if not tran_by:
        tran_by = (
            request.session.get("username")
            or request.session.get("user_name")
            or request.session.get("name")
            or request.session.get("user_id")
            or ""
        )

    return tran_by

def get_guest_transaction_with():
    with connection.cursor() as cursor:

        cursor.execute("""
            SELECT
                id,
                tran_method,
                user_role
            FROM transaction__withs
            WHERE LOWER(tran_with_name) = 'guest'
            AND status = 1
            ORDER BY id DESC
            LIMIT 1
        """)
        row = cursor.fetchone()

    if row:
        return {
            "id": row[0],
            "tran_method": row[1] or "Both",
            "user_role": row[2]
        }

    return None
# =========================================================
# PAYMENT LIST PAGE
# =========================================================

def hotel_payment_list(request):

    return render(
        request,
        "hotel/transaction_list.html"
    )


# =========================================================
# ADD PAYMENT PAGE
# =========================================================
def add_hotel_payment_page(request):

    fixed_location_id, fixed_location_name = (get_login_location(request))
    return render(
        request,
        "hotel/transaction.html",
        {
            "fixed_location_id":fixed_location_id or "",
            "fixed_location_name":fixed_location_name or "",
            "edit_mode": False,
        }
    )
# ==========================================
# PRODUCT SEARCH
# ==========================================
def product_search(request):
    q = request.GET.get('q', '').strip()
    offset = int(request.GET.get('offset', 0))
    tran_main_head_id = request.GET.get('tran_main_head_id','').strip()
    tran_group_id = request.GET.get('tran_group_id')
    limit = 10

    if not tran_main_head_id or not tran_group_id:
        return JsonResponse({
            'results': []
        })

    with connection.cursor() as cursor:
        if q:
            sql = """
                SELECT
                    t.id,
                    t.tran_head_name AS name,
                    t.cp,
                    m.manufacturer_name AS manufacturer,
                    f.form_name AS form,
                    c.name AS category_name,
                    t.quantity,
                    t.mrp
                FROM transaction__heads t
                JOIN transaction__groupes tg
                    ON t.groupe_id = tg.id
                JOIN transaction__main__heads tmh
                    ON tmh.id = tg.tran_groupe_type
                LEFT JOIN item__manufacturers m
                    ON t.manufacturer_id = m.id
                LEFT JOIN item__forms f
                    ON t.form_id = f.id
                LEFT JOIN transaction__category c
                    ON t.category_id = c.id
                WHERE t.tran_head_name LIKE %s
                AND tmh.id = %s
                AND tg.id = %s
                ORDER BY t.id ASC
                LIMIT %s OFFSET %s
            """
            params = [
                f"{q}%",
                tran_main_head_id,
                tran_group_id,
                limit,
                offset
            ]

        else:
            sql = """
                SELECT
                    t.id,
                    t.tran_head_name AS name,
                    t.cp,
                    m.manufacturer_name AS manufacturer,
                    f.form_name AS form,
                    c.name AS category_name,
                    t.quantity,
                    t.mrp
                FROM transaction__heads t

                JOIN transaction__groupes tg
                    ON t.groupe_id = tg.id

                JOIN transaction__main__heads tmh
                    ON tmh.id = tg.tran_groupe_type

                LEFT JOIN item__manufacturers m
                    ON t.manufacturer_id = m.id

                LEFT JOIN item__forms f
                    ON t.form_id = f.id

                LEFT JOIN transaction__category c
                    ON t.category_id = c.id

                WHERE tmh.id = %s
                AND tg.id = %s

                ORDER BY t.id ASC

                LIMIT %s OFFSET %s
            """

            params = [
                tran_main_head_id,
                tran_group_id,
                limit,
                offset
            ]

        cursor.execute(sql, params)

        data = dictfetchall(cursor)

    return JsonResponse({
        'results': data
    })


# ==========================================
# SR AGENT SEARCH
# ==========================================

def autocomplete_sr(request):

    q = request.GET.get(
        'term',
        request.GET.get('q', '')
    ).strip()

    with connection.cursor() as cursor:

        sql = """
            SELECT
                id,
                custom_sr_id,
                name
            FROM item__sr_agents
            WHERE (
                name LIKE %s
                OR custom_sr_id LIKE %s
            )
            AND is_active = 1
            LIMIT 20
        """
        cursor.execute(
            sql,
            [
                f"%{q}%",
                f"%{q}%"
            ]
        )
        columns = [col[0] for col in cursor.description]
        raw_data = [dict(zip(columns, row))for row in cursor.fetchall()]

    results = []
    for row in raw_data:
        results.append({
            'id': row['id'],
            'text': (
                f"{row['custom_sr_id']} - "
                f"{row['name']}"
            ),
            'name_display': row['name']
        })

    return JsonResponse({
        'results': results
    })


# ============================================================
# HOTEL SR COMBO
# ============================================================
def hotel_filter_sr_combo(request):
    if request.method == 'GET':

        try:
            search_text = request.GET.get('q', '')
            with connection.cursor() as cursor:
                sql = """
                    SELECT
                        custom_sr_id,
                        name
                    FROM item__sr_agents
                    WHERE 1 = 1
                """
                params = []
                # =================================================
                # SEARCH
                # =================================================
                if search_text:

                    sql += """
                        AND (
                            name LIKE %s
                            OR custom_sr_id LIKE %s
                        )
                    """
                    search_value = ('%' + search_text + '%')
                    params = [search_value,search_value]
                sql += """
                    ORDER BY
                        name ASC
                    LIMIT 200
                """
                cursor.execute(sql,params)
                rows = cursor.fetchall()
            # =====================================================
            # SR LIST
            # =====================================================
            sr_list = []

            for row in rows:
                sr_list.append({
                    'id':row[0] or '',
                    'sr_id':row[0] or '',
                    'sr_name':row[1] or '',
                    'name': (str(row[0] or '') + ' - ' + str(row[1] or ''))

                })


            return JsonResponse({
                'status':'success',
                'results':sr_list

            })

        except Exception as e:

            return JsonResponse({

                'status':
                    'error',

                'message':
                    str(e)

            }, status=500)

    return JsonResponse({
        'status':
            'error',
        'message':
            'Invalid request'

    })

#---------------------------------
# Guest_combo
#---------------------------------
def hotel_filter_guest_combo(request):
    with connection.cursor() as cursor:

        cursor.execute("""
            SELECT
                guest_id,
                guest_name,
                mobile
            FROM hotel__guests__info
            ORDER BY guest_name ASC
        """)
        rows = cursor.fetchall()

    return JsonResponse({
        "status": "success",
        "results": [
            {
                "id": row[0],
                "guest_id": row[0],
                "guest_name": row[1],
                "mobile": row[2],
                "name": f"{row[0]} - {row[1]}"
            }
            for row in rows
        ]
    })

#---------------------------------
# Transaction With Search List
#---------------------------------


def transaction_with_search_url(request):
    search = request.GET.get('search', '').strip()

    # Return an empty list if no search text is provided
    if not search:
        return JsonResponse({
            "status": "success",
            "results": []
        })

    search_pattern = f"%{search}%"

    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT
                g.guest_id,
                g.guest_name,
                g.mobile,
                g.address
            FROM user__infos u
            INNER JOIN hotel__guests__info g
                ON u.user_id COLLATE utf8mb4_unicode_ci
                = g.guest_id COLLATE utf8mb4_unicode_ci
            WHERE
                (
                    CAST(g.guest_id AS CHAR) LIKE %s
                    OR COALESCE(g.guest_name, '') LIKE %s
                    OR CAST(COALESCE(g.mobile, '') AS CHAR) LIKE %s
                    OR COALESCE(g.address, '') LIKE %s
                )
            ORDER BY g.guest_name ASC
            LIMIT 10
        """, [
            search_pattern,
            search_pattern,
            search_pattern,
            search_pattern
        ])

        rows = cursor.fetchall()

    # Convert database rows into JSON results
    results = [
        {
            "id": row[0],
            "guest_id": row[0],
            "guest_name": row[1] or "",
            "mobile": row[2] or "",
            "address": row[3] or ""
        }
        for row in rows
    ]

    return JsonResponse({
        "status": "success",
        "results": results
    })


# =========================================================
# TRANSACTION BY COMBO
# =========================================================

def hotel_filter_tran_by_combo(request):
    with connection.cursor() as cursor:

        cursor.execute("""
            SELECT DISTINCT
                tran_by
            FROM transaction__mains
            WHERE tran_type = %s
              AND tran_by IS NOT NULL
              AND tran_by != ''
            ORDER BY tran_by ASC
        """, [
            HOTEL_TRAN_TYPE
        ])
        rows = cursor.fetchall()

    return JsonResponse({
        "results": [
            {
                "id": row[0],
                "name": row[0]
            }
            for row in rows
        ]
    })


# =========================================================
# PAGE INIT
# =========================================================
def get_page_init_add_payment(request):

    page_id = request.GET.get("page_id")
    with connection.cursor() as cursor:

        cursor.execute("""
            SELECT
                s.tran_main_head_id,
                s.user_tran_method,
                s.user_tran_with_id,
                s.tran_method,
                s.tran_group_id
            FROM page_init s
            WHERE s.page_id = %s
        """, [page_id])
        rows = cursor.fetchall()
    data = [
        {
            "tran_main_head_id":row[0],
            "user_tran_method":row[1],
            "user_tran_with_id":row[2],
            "tran_method":row[3],
            "tran_group_id":row[4],
        }

        for row in rows
    ]

    return JsonResponse({
        "get_page_init_data": data
    })


# =========================================================
# GET GUEST
# =========================================================
def get_guest_info(guest_value):

    if not guest_value:
        return None
    guest_value = str(guest_value).strip()

    with connection.cursor() as cursor:
        if guest_value.isdigit():
            cursor.execute("""
                SELECT
                    id,
                    user_id,
                    user_name,
                    user_phone,
                    address,
                    tran_user_type,
                    tran_with_id
                FROM user__infos
                WHERE id = %s
                AND status = 1
                LIMIT 1
            """, [guest_value])

        else:
            cursor.execute("""
                SELECT
                    id,
                    user_id,
                    user_name,
                    user_phone,
                    address,
                    tran_user_type,
                    tran_with_id
                FROM user__infos
                WHERE user_id = %s
                AND status = 1
                LIMIT 1
            """, [guest_value])

        row = cursor.fetchone()

    if not row:
        return None

    return {
        "id": row[0],
        "user_id": row[1],
        "user_name": row[2],
        "user_phone": row[3],
        "address": row[4],
        "tran_user_type": row[5],
        "tran_with_id": row[6],
    }


# =========================================================
# GET SR CUSTOM ID
# =========================================================
def get_sr_custom_id(sr_value):

    if not sr_value:
        return None
    sr_value = str(sr_value).strip()

    with connection.cursor() as cursor:
        if sr_value.isdigit():
            cursor.execute("""
                SELECT
                   custom_sr_id
                FROM item__sr_agents
                WHERE id = %s
                LIMIT 1
            """, [sr_value])

        else:
            cursor.execute("""
                SELECT
                    custom_sr_id
                FROM item__sr_agents
                WHERE custom_sr_id = %s
                LIMIT 1
            """, [sr_value])

        row = cursor.fetchone()

    if row:
        return row[0]

    return None


def search_hotel_guest(request):
    if request.method == "GET":
        try:
            cursor = connection.cursor()

            sql = """
                SELECT
                    id,
                    guest_id,
                    title,
                    guest_name,
                    mobile,
                    gender,
                    date_of_birth,
                    nationality,
                    address,
                    booking_source,
                    guest_category,
                    check_in,
                    check_out,
                    Bed_Category,
                    bed_info,
                    emergency_guest_contact,
                    status
                FROM hotel__guests__info
                ORDER BY id DESC
            """
            cursor.execute(sql)
            rows = cursor.fetchall()
            guests = []

            for row in rows:

                guests.append({
                    'id': row[0],
                    'guest_id': row[1],
                    'title': row[2],
                    'guest_name': row[3],
                    'mobile': row[4],
                    'gender': row[5],
                    'date_of_birth': row[6],
                    'nationality': row[7],
                    'address': row[8],
                    'booking_source': row[9],
                    'guest_category': row[10],
                    'check_in': row[11],
                    'check_out': row[12],
                    'bed_category_id': row[13],
                    'bed_info_id': row[14],
                    'emergency_guest_contact': row[15],
                    'status': row[16]
                })

            return JsonResponse({
                'status': 'success',
                'results': guests
            })

        except Exception as e:

            return JsonResponse({
                'status': 'error',
                'message': str(e)
            })

    return JsonResponse({
        'status': 'failed',
        'message': 'Invalid request'
    })


# =========================================================
# GENERATE HOTEL TRANSACTION ID
# =========================================================

def generate_hotel_transaction_id():
    with connection.cursor() as cursor:

        cursor.execute("""
            SELECT
                MAX(
                    CAST(
                        REPLACE(
                            tran_id,
                            %s,
                            ''
                        )
                        AS UNSIGNED
                    )
                )
            FROM (
                SELECT tran_id
                FROM transaction__mains
                WHERE tran_id LIKE %s

                UNION ALL

                SELECT tran_id
                FROM transaction__mains__temps
                WHERE tran_id LIKE %s
            ) t
        """, [
            HOTEL_PREFIX,
            HOTEL_PREFIX + "%",
            HOTEL_PREFIX + "%"
        ])
        row = cursor.fetchone()

    last_number = (
        int(row[0])
        if row and row[0]
        else 0
    )

    new_number = (last_number + 1)

    return (
        HOTEL_PREFIX
        + str(new_number).zfill(9)
    )


# =========================================================
# ALLOCATE AMOUNT
# =========================================================
def allocate_amount(total_amount, weights):

    try:
        total_amount = float(
            total_amount or 0
        )
    except Exception:
        total_amount = 0
    if not weights:
        return []
    clean_weights = []
    for weight in weights:

        try:
            clean_weights.append(
                float(weight or 0)
            )

        except Exception:
            clean_weights.append(0)

    total_weight = sum(clean_weights)

    if total_weight <= 0:
        result = [0 for _ in clean_weights]

        if result:
            result[0] = total_amount

        return result
    result = []
    used = 0
    for index, weight in enumerate(clean_weights):

        if index == (len(clean_weights) - 1):
            amount = (total_amount - used)
        else:
            amount = round(
                total_amount
                * weight
                / total_weight,
                2
            )
            used += amount

        result.append(
            amount
        )

    return result


# =========================================================
# DETAIL INSERT
# =========================================================

def insert_hotel_detail_rows(
    products,
    tran_id,
    tran_type,
    payment_method,
    invoice_ref,
    location_id,
    tran_type_with,
    user_id,
    tran_by,
    store_id,
    tran_date,
    status,
    discount,
    receive,
    payment,
    due,
    sr_id=None
):

    if not products:
        return

    # =====================================================
    # NORMALIZE PRODUCT DATA
    # Supports both:
    # 1. List format from current frontend
    # 2. Dictionary format
    # =====================================================

    normalized_products = []

    for product in products:

        # ---------------------------------------------
        # CURRENT FRONTEND LIST FORMAT
        #
        # [
        #   product_id,
        #   qty,
        #   cp,
        #   mrp,
        #   expiry_date,
        #   total
        # ]
        # ---------------------------------------------
        if isinstance(product, (list, tuple)):

            product_id = (
                product[0]
                if len(product) > 0
                else None
            )

            qty = (
                product[1]
                if len(product) > 1
                else 1
            )

            cp = (
                product[2]
                if len(product) > 2
                else 0
            )

            mrp = (
                product[3]
                if len(product) > 3
                else 0
            )

            expiry = (
                product[4]
                if len(product) > 4
                else None
            )

            total = (
                product[5]
                if len(product) > 5
                else 0)
            tran_group_id = None

        # ---------------------------------------------
        # DICTIONARY FORMAT
        # ---------------------------------------------
        elif isinstance(product, dict):
            product_id = (product.get("product_id")or product.get("tran_head_id")or product.get("id"))
            qty = (product.get("quantity")or product.get("qty")or 1)
            cp = (product.get("cp")or 0)
            mrp = (product.get("mrp")or 0)
            expiry = (product.get("expiry_date")or product.get("expiry")or None)
            total = (product.get("total")or product.get("tot_amount")or product.get("amount")or 0)
            tran_group_id = (product.get("tran_group_id")or product.get("tran_groupe_id")or None)

        else:
            continue

        if not expiry:
            expiry = None

        normalized_products.append({
            "product_id": product_id,
            "qty": qty,
            "cp": cp,
            "mrp": mrp,
            "expiry": expiry,
            "total": total,
            "tran_group_id": tran_group_id,
        })

    if not normalized_products:
        return

    # =====================================================
    # WEIGHTS
    # =====================================================
    weights = []
    for product in normalized_products:
        total = float(product["total"] or 0)

        weights.append(total)

    # =====================================================
    # ALLOCATE AMOUNTS
    # =====================================================
    discounts = allocate_amount(discount,weights)
    receives = allocate_amount(receive,weights)
    payments = allocate_amount(payment,weights)
    dues = allocate_amount( due, weights)

    # =====================================================
    # DETAILS DATA
    # =====================================================
    details_data = []

    for index, product in enumerate(normalized_products):

        product_id = product["product_id"]
        qty = product["qty"] or 1
        cp = product["cp"] or 0
        mrp = product["mrp"] or 0
        expiry = product["expiry"]
        total = float(product["total"] or 0)
        tran_group_id = (product["tran_group_id"])

        net_line = max(total - float(discounts[index] or 0),0)
        details_data.append([
            tran_id,
            tran_type,
            payment_method,
            invoice_ref,
            location_id,
            tran_type_with,
            user_id,
            tran_by,
            product_id,
            tran_group_id,
            1,
            qty,
            0,
            0,
            0,
            total,
            net_line,
            cp,
            mrp,
            expiry,
            store_id,
            tran_date,
            status,
            discounts[index],
            receives[index],
            payments[index],
            dues[index],
            sr_id,
        ])

    # =====================================================
    # INSERT DETAILS
    # =====================================================

    query = """
        INSERT INTO transaction__details__temps
        (
            tran_id,
            tran_type,
            tran_method,
            invoice,
            loc_id,
            tran_type_with,
            tran_user,
            tran_by,
            tran_head_id,
            tran_groupe_id,
            quantity_actual,
            quantity,
            quantity_issue,
            quantity_return,
            unit_id,
            amount,
            tot_amount,
            cp,
            mrp,
            expiry_date,
            store_id,
            tran_date,
            status,
            discount,
            receive,
            payment,
            due,
            sr_id
        )
        VALUES
        (
            %s, %s, %s, %s,
            %s, %s, %s, %s,
            %s, %s,
            %s, %s, %s, %s,
            %s,
            %s, %s,
            %s, %s, %s,
            %s, %s, %s,
            %s, %s, %s, %s,
            %s
        )
    """

    with connection.cursor() as cursor:

        cursor.executemany(query,details_data)


# =========================================================
# SAVE HOTEL PAYMENT
# =========================================================
@csrf_exempt
@transaction.atomic
def save_hotel_payment(request):

    if request.method != "POST":

        return JsonResponse({
            "success": False,
            "message":
                "Invalid request method"
        }, status=405)

    try:

        # =================================================
        # JSON DATA
        # =================================================

        data = json.loads(request.body)
        print("HOTEL PAYMENT DATA >>>",data)

        # =================================================
        # EDIT ID
        # =================================================
        edit_id = (data.get("edit_id")or data.get("id"))

        # =================================================
        # TRANSACTION BY
        # =================================================
        tran_by = ( get_transaction_user(request))

        # =================================================
        # LOCATION
        # =================================================
        location_id = (
            data.get("location")
            or data.get("location_id")
            or None
        )

        # =================================================
        # STORE
        # =================================================
        store_id = (data.get("store") or data.get("store_id") or None)
        # =================================================
        # PAYMENT METHOD
        # =================================================

        payment_method = (data.get("payment_method") or data.get("tran_method") or "Both")
      
        # =================================================
        # TRANSACTION WITH
        # =================================================

        tran_type_with = (data.get("tran_type_with") or data.get("transaction_with"))

        # =================================================
        # GUEST TRANSACTION WITH FALLBACK
        # =================================================

        if not tran_type_with:

            guest_meta = get_guest_transaction_with()

            if guest_meta:
                tran_type_with = guest_meta["id"]

        # =================================================
        # VALIDATION
        # =================================================

        if not tran_type_with:

            return JsonResponse({
                "success": False,
                "message": "Guest Transaction With not found"
            }, status=400)

        # =================================================
        # GUEST
        # EXISTING GUEST + NEW GUEST
        # =================================================
        guest_value = (
            data.get("guest_id")
            or data.get("guest")
            or data.get("transaction_with_user")
            or data.get("user_id")
            or data.get("tran_user")
        )

        guest_name_input = str(data.get("guest_name") or "").strip()
        guest_phone_input = str(data.get("guest_phone")or data.get("mobile")or "").strip()
        bed_category_id = data.get("bed_category_id")
        bed_info_id = data.get("bed_info_id")

        is_new_guest = not bool(guest_value)

        # =================================================
        # NEW GUEST VALIDATION
        # =================================================

        if is_new_guest:

            if not guest_name_input:
                return JsonResponse({
                    "success": False,
                    "message": "Please enter Guest Name"
                }, status=400)

            if not guest_phone_input:
                return JsonResponse({
                    "success": False,
                    "message": "Please enter Guest Phone"
                }, status=400)

            if not bed_category_id:
                return JsonResponse({
                    "success": False,
                    "message": "Please select Bed Category"
                }, status=400)

            if not bed_info_id:
                return JsonResponse({
                    "success": False,
                    "message": "Please select Bed Info"
                }, status=400)

            # =============================================
            # CHECK EXISTING GUEST
            # =============================================
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT guest_id
                    FROM hotel__guests__info
                    WHERE guest_name = %s
                    AND mobile = %s
                    LIMIT 1
                """, [
                    guest_name_input,
                    guest_phone_input
                ])

                existing_guest_row = cursor.fetchone()
                if existing_guest_row:
                    guest_value = existing_guest_row[0]

                else:

                    # =====================================
                    # GENERATE NEW GUEST ID
                    # =====================================

                    cursor.execute("""
                        SELECT COALESCE(MAX(id), 0) + 1
                        FROM hotel__guests__info
                    """)

                    next_guest_id = cursor.fetchone()[0]

                    guest_value = (
                        f"GUEST{next_guest_id:09d}"
                    )

                    # =====================================
                    # INSERT HOTEL GUEST
                    # =====================================

                    cursor.execute("""
                        INSERT INTO hotel__guests__info
                        (
                            id,
                            guest_id,
                            title,
                            guest_name,
                            mobile,
                            gender,
                            date_of_birth,
                            nationality,
                            address,
                            booking_source,
                            guest_category,
                            check_in,
                            check_out,
                            Bed_Category,
                            bed_info,
                            emergency_guest_contact,
                            status,
                            entry_by
                        )
                        VALUES
                        (
                            %s, %s, %s, %s, %s, %s,
                            %s, %s, %s, %s, %s, %s,
                            %s, %s, %s, %s, %s, %s
                        )
                    """, [
                        next_guest_id,
                        guest_value,
                        data.get("title"),
                        guest_name_input,
                        guest_phone_input,
                        data.get("gender"),
                        data.get("date_of_birth") or None,
                        data.get("nationality"),
                        data.get("guest_address")
                        or data.get("address"),
                        data.get("booking_source"),
                        data.get("guest_category"),
                        data.get("check_in") or None,
                        data.get("check_out") or None,
                        bed_category_id,
                        bed_info_id,
                        data.get("emergency_guest_contact"),
                        "A",
                        tran_by
                    ])

                    # =====================================
                    # INSERT USER INFO
                    # =====================================

                    cursor.execute("""
                        INSERT INTO user__infos
                        (
                            user_id,
                            login_user_id,
                            title,
                            user_name,
                            user_phone,
                            gender,
                            dob,
                            nationality,
                            address,
                            tran_user_type,
                            tran_method,
                            tran_with_id,
                            status,
                            added_at
                        )
                        VALUES
                        (
                            %s, %s, %s, %s, %s, %s,
                            %s, %s, %s, %s, %s, %s,
                            %s, %s
                        )
                    """, [
                        guest_value,
                        guest_value,
                        data.get("title"),
                        guest_name_input,
                        guest_phone_input,
                        data.get("gender"),
                        data.get("date_of_birth") or None,
                        data.get("nationality"),
                        data.get("guest_address")
                        or data.get("address"),
                        data.get("transactionmainheads"),
                        data.get("transaction_with_method"),
                        tran_type_with,
                        1,
                        timezone.now()
                    ])

                    # =====================================
                    # UPDATE BED OCCUPANCY
                    # =====================================
                    cursor.execute("""
                        UPDATE hotel__bed__info
                        SET occupancy = 'occupied'
                        WHERE id = %s
                    """, [
                        bed_info_id
                    ])

        # =================================================
        # EXISTING GUEST / NEWLY CREATED GUEST
        # =================================================

        guest = get_guest_info(guest_value)
        if not guest:
            transaction.set_rollback(True)
            return JsonResponse({
                "success": False,
                "message": "Guest not found"
            }, status=400)

        # =================================================
        # TRANSACTION USER
        # =================================================
        user_id = guest["user_id"]
        user_name = (guest["user_name"] or "")
        print(
            "HOTEL PAYMENT GUEST >>>",
            {
                "guest_id": guest["id"],
                "user_id": user_id,
                "user_name": user_name,
                "is_new_guest": is_new_guest
            }
        )


        # =================================================
        # SR
        # =================================================

        referred_sr_id = (data.get("referred_sr_id")or data.get("sr_id"))
        sr_id = get_sr_custom_id(referred_sr_id)

        # =================================================
        # AMOUNT
        # =================================================

        bill_amount = round(data.get("bill_amount")or 0)
        discount = round(data.get("discount")or 0)
        net_amount = round(data.get("net_amount") or (bill_amount - discount))
        receive = round(data.get("receive") or data.get("advance") or 0)
        payment = round(data.get("payment") or 0)
        due = float(data.get("due") or (net_amount - receive - payment))

        if due < 0: due = 0
        # =================================================
        # DATE
        # =================================================
        tran_date = (data.get("tran_date") or data.get("date"))
        if tran_date:
            try:
                tran_date = datetime.combine(
                    datetime.strptime(
                        tran_date,
                        "%Y-%m-%d"
                    ).date(),
                    timezone.localtime().time())

            except Exception:
                tran_date = (timezone.localtime())

        else:
            tran_date = (timezone.localtime())

        # =================================================
        # PRODUCTS / HOTEL SERVICES
        # =================================================
        products = (data.get("products")or data.get("services")or [])
        status = int(data.get("status") or 1)
        tran_type = (HOTEL_TRAN_TYPE)
        # =================================================
        # EDIT MODE
        # =================================================
        if edit_id:
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT
                        tran_id,
                        COALESCE(invoice,tran_id)
                    FROM transaction__mains__temps
                    WHERE id = %s
                    AND tran_type = %s
                    LIMIT 1
                """, [
                    edit_id,
                    HOTEL_TRAN_TYPE
                ])
                edit_row = (cursor.fetchone())

                if not edit_row:
                    return JsonResponse({
                        "success": False,
                        "message":
                            "Hotel transaction not found"
                    }, status=404)

                tran_id = edit_row[0]
                invoice_ref = (edit_row[1]or tran_id)

                cursor.execute("""
                    UPDATE transaction__mains__temps
                    SET
                        tran_method = %s,
                        invoice = %s,
                        loc_id = %s,
                        tran_type_with = %s,
                        tran_user = %s,
                        tran_by = %s,
                        user_name = %s,
                        store_id = %s,
                        tran_date = %s,
                        status = %s,
                        bill_amount = %s,
                        discount = %s,
                        net_amount = %s,
                        receive = %s,
                        payment = %s,
                        due = %s,
                        sr_id = %s,
                        updated_at = NOW()
                    WHERE id = %s
                    AND tran_type = %s
                """, [
                    payment_method,
                    invoice_ref,
                    location_id,
                    tran_type_with,
                    user_id,
                    tran_by,
                    user_name,
                    store_id,
                    tran_date,
                    status,
                    bill_amount,
                    discount,
                    net_amount,
                    receive,
                    payment,
                    due,
                    sr_id,
                    edit_id,
                    HOTEL_TRAN_TYPE
                ])

                cursor.execute("""
                    DELETE
                    FROM transaction__details__temps
                    WHERE tran_id = %s
                """, [tran_id])

            insert_hotel_detail_rows(
                products=products,
                tran_id=tran_id,
                tran_type=tran_type,
                payment_method=payment_method,
                invoice_ref=invoice_ref,
                location_id=location_id,
                tran_type_with=tran_type_with,
                user_id=user_id,
                tran_by=tran_by,
                store_id=store_id,
                tran_date=tran_date,
                status=status,
                discount=discount,
                receive=receive,
                payment=payment,
                due=due,
                sr_id=sr_id,
            )

            return JsonResponse({
                "success": True,
                "updated": True,
                "tran_id":tran_id,
                "invoice_ref":invoice_ref,
                "invoice":invoice_ref,
                "guest_id":guest["id"],
                "guest_user_id":guest["user_id"],
                "guest_name":guest["user_name"],
                "tran_by":tran_by
            })

        # =================================================
        # NEW TRANSACTION
        # =================================================

        tran_id = (generate_hotel_transaction_id())

        invoice_ref = tran_id
        # =================================================
        # INSERT MAIN
        # =================================================

        with connection.cursor() as cursor:
            cursor.execute("""
                INSERT INTO transaction__mains__temps
                (
                    tran_id,
                    tran_type,
                    tran_method,
                    invoice,
                    loc_id,
                    tran_type_with,
                    tran_user,
                    tran_by,
                    user_name,
                    store_id,
                    tran_date,
                    status,
                    bill_amount,
                    discount,
                    net_amount,
                    receive,
                    payment,
                    due,
                    sr_id
                )
                VALUES
                (
                    %s, %s, %s, %s,
                    %s, %s, %s, %s, %s,
                    %s, %s, %s,
                    %s, %s, %s,
                    %s, %s, %s,%s
                )
            """, [
                tran_id,
                tran_type,
                payment_method,
                invoice_ref,
                location_id,
                tran_type_with,
                user_id,
                tran_by,
                user_name,
                store_id,
                tran_date,
                status,
                bill_amount,
                discount,
                net_amount,
                receive,
                payment,
                due,
                sr_id
            ])

        # =================================================
        # INSERT DETAILS
        # =================================================

        insert_hotel_detail_rows(

            products=products,
            tran_id=tran_id,
            tran_type=tran_type,
            payment_method=payment_method,
            invoice_ref=invoice_ref,
            location_id=location_id,
            tran_type_with=tran_type_with,
            user_id=user_id,
            tran_by=tran_by,
            store_id=store_id,
            tran_date=tran_date,
            status=status,
            discount=discount,
            receive=receive,
            payment=payment,
            due=due,
            sr_id=sr_id,
        )
        return JsonResponse({
            "success": True,
            "tran_id":tran_id,
            "invoice_ref":invoice_ref,
            "invoice":invoice_ref,
            "guest_id":guest["id"],
            "guest_user_id":guest["user_id"],
            "guest_name":guest["user_name"],
            "tran_by":tran_by
        })

    except Exception as e:
        print("HOTEL PAYMENT SAVE ERROR")

        transaction.set_rollback(True)
        traceback.print_exc()
        return JsonResponse({
            "success": False,
            "error": str(e)
        }, status=500)

# =========================================================
# HOTEL PAYMENT LIST LOAD
# =========================================================
def hotel_payment_list_load(request):

    q = request.GET.get('q', '').strip()
    start_date = request.GET.get('start_date', '')
    end_date = request.GET.get('end_date', '')
    status = request.GET.get('status', '')     
    guest_id = request.GET.get('guest_id', '')
    sr_id = request.GET.get('sr_id', '')
    tran_by = request.GET.get('tran_by', '')
    tran_user = request.GET.get('tran_user', '')
    limit = int(request.GET.get('limit') or 50)

    # ---------- FILTER ----------
    filter_sql = ""
    filter_params = []

    if q:
        filter_sql += " AND (m.tran_id LIKE %s OR m.tran_user LIKE %s OR u.user_name LIKE %s OR u.user_phone LIKE %s)"
        filter_params += [f"%{q}%", f"%{q}%", f"%{q}%", f"%{q}%"]

    if guest_id:
        guest = get_guest_info(guest_id)
        if guest:
            filter_sql += " AND m.tran_user = %s"
            filter_params.append(guest["user_id"])

    if sr_id:
        filter_sql += " AND m.sr_id = %s"
        filter_params.append(get_sr_custom_id(sr_id))

    if tran_by:
        filter_sql += " AND m.tran_by = %s"
        filter_params.append(tran_by)

    if tran_user:
        filter_sql += " AND m.tran_user = %s"
        filter_params.append(tran_user)

    if start_date:
        filter_sql += " AND DATE(m.tran_date) >= %s"
        filter_params.append(start_date)

    if end_date:
        filter_sql += " AND DATE(m.tran_date) <= %s"
        filter_params.append(end_date)

    # Guest ar SR  name join 
    join_sql = """
        left join user__infos u
            on CONVERT(u.user_id USING utf8mb4) COLLATE utf8mb4_unicode_ci
             = CONVERT(m.tran_user USING utf8mb4) COLLATE utf8mb4_unicode_ci
        left join item__sr_agents sr
            on CONVERT(sr.custom_sr_id USING utf8mb4) COLLATE utf8mb4_unicode_ci
             = CONVERT(m.sr_id USING utf8mb4) COLLATE utf8mb4_unicode_ci
    """

    cursor = connection.cursor()
    rows = []

    # ---------- VERIFIED -> transaction__mains ----------
    if status != "0":
        sql = """
            select
            m.id,
            m.tran_id,
            COALESCE(m.invoice_ref, m.tran_id),
            DATE_FORMAT(m.tran_date, '%%Y-%%m-%%d'),
            COALESCE(u.user_name, m.user_name, ''),
            COALESCE(sr.name, ''),
            COALESCE(m.tran_by, ''),
            COALESCE(m.bill_amount, 0),
            COALESCE(m.discount, 0),
            COALESCE(m.net_amount, 0),
            COALESCE(m.receive, 0),
            COALESCE(m.payment, 0),
            COALESCE(m.due_col, 0),
            COALESCE(m.due_disc, 0),
            COALESCE(m.due, 0),
            'verified'
            from transaction__mains m
        """ + join_sql + """
            where m.tran_type = %s
        """ + filter_sql + """
            ORDER BY m.tran_id ASC
        """

        params = [HOTEL_TRAN_TYPE] + filter_params

        cursor.execute(sql, params)
        rows += cursor.fetchall()

    # ---------- NON VERIFIED -> transaction__mains__temps ----------
    if status != "1":
        sql = """
            select
            m.id,
            m.tran_id,
            COALESCE(m.invoice, m.tran_id),
            DATE_FORMAT(m.tran_date, '%%Y-%%m-%%d'),
            COALESCE(u.user_name, m.user_name, ''),
            COALESCE(sr.name, ''),
            COALESCE(m.tran_by, ''),
            COALESCE(m.bill_amount, 0),
            COALESCE(m.discount, 0),
            COALESCE(m.net_amount, 0),
            COALESCE(m.receive, 0),
            COALESCE(m.payment, 0),
            0,
            0,
            COALESCE(m.due, 0),
            'non_verified'
            from transaction__mains__temps m
        """ + join_sql + """
            where m.tran_type = %s
            and m.tran_id NOT IN (select tran_id from transaction__mains where tran_type = %s)
        """ + filter_sql + """
            ORDER BY m.tran_id ASC
        """

        params = [HOTEL_TRAN_TYPE, HOTEL_TRAN_TYPE] + filter_params

        cursor.execute(sql, params)
        rows += cursor.fetchall()

    rows = rows[:limit]

    payment_list = [
        {
            "id": row[0],
            "tran_id": row[1],
            "invoice_ref": row[2],
            "tran_date": row[3],
            "guest_name": row[4],
            "sr_name": row[5],
            "tran_by": row[6],
            "bill_amount": float(row[7]),
            "discount": float(row[8]),
            "net_amount": float(row[9]),
            "receive": float(row[10]),
            "payment": float(row[11]),
            "due_col": float(row[12]),
            "due_disc": float(row[13]),
            "due": float(row[14]),
            "source": row[15],
        }
        for row in rows
    ]

    return JsonResponse({
        "results": payment_list,
    })
# =========================================================
# EDIT HOTEL PAYMENT
# =========================================================

def edit_hotel_payment_page(request,id):

    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT
                m.id,
                m.tran_id,
                m.invoice_ref,
                m.loc_id,
                m.store_id,
                m.tran_type,
                m.tran_method,
                m.tran_type_with,
                tw.tran_method
                    AS tran_with_method,
                COALESCE(
                    CAST(u.id AS CHAR),
                    m.tran_user
                ) AS tran_user,
                COALESCE(
                    u.user_name,
                    m.user_name,
                    ''
                ) AS guest_name,
                COALESCE(
                    u.user_phone,
                    ''
                ) AS guest_phone,
                COALESCE(
                    u.address,
                    ''
                ) AS guest_address,
                COALESCE(
                    loc.division,
                    ''
                ) AS location_name,
                m.bill_amount,
                m.discount,
                m.net_amount,
                m.receive,
                m.payment,
                m.due_col,
                m.due_disc,
                m.due,
                m.tran_date,
                m.sr_id,
                COALESCE(
                    sr.name,
                    ''
                ) AS sr_name
            FROM transaction__mains m
            LEFT JOIN transaction__withs tw
                ON tw.id =
                    m.tran_type_with
            LEFT JOIN user__infos u
                ON (
                    u.user_id =
                        m.tran_user
                    OR
                    CAST(
                        u.id AS CHAR
                    ) =
                        m.tran_user
                )
            LEFT JOIN location__infos loc
                ON loc.id =
                    m.loc_id
            LEFT JOIN item__sr_agents sr
                ON
                    sr.custom_sr_id
                        COLLATE utf8mb4_unicode_ci
                    =
                    m.sr_id
                        COLLATE utf8mb4_unicode_ci
            WHERE
                m.id = %s
                AND m.tran_type = %s
            LIMIT 1
        """, [
            id,
            HOTEL_TRAN_TYPE
        ])

        rows = dictfetchall(cursor)

        transaction_data = (
            rows[0]
            if rows
            else None)

        if not transaction_data:

            return redirect("hotel_payment_list")
        cursor.execute("""
            SELECT
                d.id,
                d.tran_head_id
                    AS product_id,
                COALESCE(
                    h.tran_head_name,
                    ''
                ) AS product_name,
                d.quantity,
                d.cp,
                d.mrp,
                d.tot_amount
                    AS total,
                d.expiry_date,
                COALESCE(
                    d.tran_groupe_id,
                    h.groupe_id
                ) AS tran_groupe_id,
                g.tran_method
                    AS tran_group_method
            FROM transaction__details d
            LEFT JOIN transaction__heads h
                ON h.id =
                    d.tran_head_id
            LEFT JOIN transaction__groupes g
                ON g.id =
                    COALESCE(
                        d.tran_groupe_id,
                        h.groupe_id
                    )
            WHERE
                d.tran_id = %s
            ORDER BY d.id ASC
        """, [
            transaction_data["tran_id"]
        ])

        details = dictfetchall(cursor)

    transaction_data[
        "tran_group_id"
    ] = (
        details[0].get(
            "tran_groupe_id"
        )
        if details
        else ""
    )
    transaction_data[
        "tran_group_method"
    ] = (
        details[0].get(
            "tran_group_method"
        )
        if details
        else ""
        )

    if transaction_data.get("tran_date"):

        transaction_data["tran_date"] = transaction_data["tran_date"].strftime("%Y-%m-%d")

    for item in details:

        if item.get("expiry_date"):

            item[ "expiry_date"] = item["expiry_date"].strftime("%Y-%m-%d")

    return render(
        request,
        "hotel/transaction.html",
        {
            "edit_transaction":
                transaction_data,
            "edit_details":
                details,
            "edit_transaction_json":
                json.dumps(transaction_data,default=str),
            "edit_details_json":
                json.dumps(details,default=str),
            "edit_mode":
                True,
            "fixed_location_id":
                transaction_data.get("loc_id")
                or "",
            "fixed_location_name":
                transaction_data.get("location_name")
                or "",
        }
    )


# =========================================================
# HOTEL PAYMENT FORM
# =========================================================

def hotel_payment_form(request,id):
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT
                m.id,
                m.tran_id,
                m.invoice_ref,
                m.tran_date,
                m.tran_type_with,
                m.tran_user,
                COALESCE(
                    u.user_name,
                    m.user_name,'') AS 
                guest_name,
                COALESCE(
                    u.user_phone,'') AS 
                guest_phone,
                COALESCE( u.address,'') AS 
                guest_address,
                m.bill_amount,
                m.discount,
                m.net_amount,
                m.payment,
                m.receive,
                m.due_col,
                m.due_disc,
                m.due
            FROM transaction__mains m
            LEFT JOIN user__infos u
                ON (u.user_id = m.tran_user
                    OR
                    CAST(u.id AS CHAR) = m.tran_user)
            WHERE
                m.id = %s
                AND m.tran_type = %s
            LIMIT 1
        """, [id,HOTEL_TRAN_TYPE])
        rows = dictfetchall(cursor)
    transaction_data = (rows[0] if rows else None)

    return render(
        request,
        "hotel/party_payment/payment_form.html",
        {
            "transaction":
                transaction_data
        }
    )


# =========================================================
# PARTY PAYMENT LIST
# =========================================================

def hotel_party_payment_list(request):

    return render(request,"hotel/party_payment/payment_list.html")

def hotel_party_payment_list_load(request):

    return hotel_payment_list_load(request)


def hotel_party_payment_form(request,id):

    return hotel_payment_form(request,id)


# =========================================================
# PROCESS DUE PAYMENT
# =========================================================

@csrf_exempt
@transaction.atomic
def process_hotel_payment(request,id):

    if request.method != "POST":
        return JsonResponse({
            "success": False,
            "error":
                "Invalid request method"
        }, status=405)

    try:
        pay_amount = float(request.POST.get("pay_amount",0)or 0)
        due_discount = float( request.POST.get("due_discount",0)or 0)

    except Exception:
        return JsonResponse({
            "success": False,
            "error":
                "Invalid amount"
        }, status=400)

    if (pay_amount <= 0 and due_discount <= 0):
        return JsonResponse({
            "success": False,
            "error":
                "Payment or discount must be greater than 0"
        }, status=400)
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT
                id,
                tran_id,
                invoice_ref,
                tran_type,
                tran_method,
                tran_user,
                user_name,
                tran_type_with,
                store_id,
                loc_id,
                tran_date,
                status,
                bill_amount,
                discount,
                net_amount,
                payment,
                receive,
                due,
                due_col,
                due_disc
            FROM transaction__mains
            WHERE
                id = %s
                AND tran_type = %s
            LIMIT 1
        """, [
            id,
            HOTEL_TRAN_TYPE
        ])
        row = cursor.fetchone()
        if not row:
            return JsonResponse({
                "success": False,
                "error":
                    "Hotel transaction not found"
            }, status=404)
        
        current_due = float(row[17]or 0)
        old_due_col = float(row[18]or 0)
        old_due_disc = float(row[19]or 0)

        total_adjustment = (pay_amount + due_discount)
        if (total_adjustment > current_due):
            return JsonResponse({
                "success": False,
                "error":
                    "Payment + Discount cannot be greater than current due"
            }, status=400)

        new_due_col = (old_due_col + pay_amount)
        new_due_disc = (old_due_disc + due_discount)
        new_due = (current_due - total_adjustment)
        cursor.execute("""
            UPDATE transaction__mains
            SET
                due_col = %s,
                due_disc = %s,
                due = %s,
                updated_at = NOW()
            WHERE id = %s
            AND tran_type = %s
        """, [
            new_due_col,
            new_due_disc,
            new_due,
            id,
            HOTEL_TRAN_TYPE
        ])
    return JsonResponse({
        "success": True,
        "pay_amount":pay_amount,
        "due_discount":due_discount,
        "due_col":new_due_col,
        "due_disc":new_due_disc,
        "due":new_due
    })
# ==========================================
# HOTEL - GET WITH USERS
# ==========================================

def get_with_users(request):

    tran_main_head_id = (request.GET.get('tran_main_head_id') or '').strip()
    tran_with_id = (request.GET.get('tran_with_id') or '').strip()
    search_with_user = (request.GET.get('search_with_user') or '').strip()
    try:
        page = max(int(request.GET.get('page', 1)), 1)
        limit = min(max(int(request.GET.get('limit', 40)), 1), 100)
    except (ValueError, TypeError):
        page = 1
        limit = 40

    offset = (page - 1) * limit

    print("DEBUG MAIN HEAD ID:", tran_main_head_id)
    print("DEBUG TRAN WITH ID:", tran_with_id)
    print("DEBUG PAGE:", page)

    if not tran_main_head_id or not tran_with_id:
        return JsonResponse({
            "with_user_list": []
        })
    sql = """
        SELECT
            id,
            user_id,
            user_name,
            user_email,
            user_phone,
            gender,
            address
        FROM user__infos
        WHERE tran_user_type = %s
          AND tran_with_id = %s
    """
    params = [tran_main_head_id, tran_with_id]

    # Search name, phone, or email only when search text is provided
    if search_with_user:
        sql += """
          AND (
              user_name LIKE %s
              OR user_phone LIKE %s
              OR user_email LIKE %s
          )
        """
        search_value = f"%{search_with_user}%"
        params.extend([
            search_value,
            search_value,
            search_value
        ])
    sql += """
        ORDER BY user_name ASC
        LIMIT %s OFFSET %s
    """
    params.extend([limit, offset])

    with connection.cursor() as cursor:
        cursor.execute(sql, params)
        data = [
            {
                "id": row[0],
                "user_id": row[1],
                "user_name": row[2],
                "user_email": row[3],
                "user_phone": row[4],
                "gender": row[5],
                "address": row[6]
            }
            for row in cursor.fetchall()
        ]

    return JsonResponse({"with_user_list": data})



# =========================================================
# GUEST TRANSACTION HISTORY
# =========================================================
def hotel_guest_transaction_history(request):

    guest_id = str(request.GET.get("guest_id") or "").strip()
    status = str(request.GET.get("status") or "").strip()

    # 1 / 0 ashleo kaj korbe
    if status == "1":
        status = "verified"
    elif status == "0":
        status = "non_verified"

    if not guest_id:
        return JsonResponse({
            "success": True,
            "results": [],
            "result_frm_transaction__mains": []
        })

    # =====================================================
    # DETAILS - MAIN
    # =====================================================
    detail_main_sql = """
        SELECT
            CONVERT(d.tran_id USING utf8mb4) COLLATE utf8mb4_unicode_ci AS tran_id,
            d.tran_date,
            d.tran_head_id,
            d.tran_type_with,
            CONVERT(d.tran_user USING utf8mb4) COLLATE utf8mb4_unicode_ci AS tran_user,
            d.quantity_actual,
            d.quantity_issue,
            d.quantity_return,
            d.cp,
            d.mrp,
            d.tot_amount,
            d.id AS row_id
        FROM transaction__details d
        WHERE d.tran_user = %s
    """

    # =====================================================
    # DETAILS - TEMP
    # =====================================================
    detail_temp_sql = """
        SELECT
            CONVERT(d.tran_id USING utf8mb4) COLLATE utf8mb4_unicode_ci AS tran_id,
            d.tran_date,
            d.tran_head_id,
            d.tran_type_with,
            CONVERT(d.tran_user USING utf8mb4) COLLATE utf8mb4_unicode_ci AS tran_user,
            d.quantity_actual,
            d.quantity_issue,
            d.quantity_return,
            d.cp,
            d.mrp,
            d.tot_amount,
            d.id AS row_id
        FROM transaction__details__temps d
        WHERE d.tran_user = %s
          AND d.tran_id NOT IN (SELECT tran_id FROM transaction__mains)
    """

    if status == "verified":
        detail_sql = detail_main_sql
        detail_params = [guest_id]
    elif status == "non_verified":
        detail_sql = detail_temp_sql
        detail_params = [guest_id]
    else:
        detail_sql = detail_main_sql + " UNION ALL " + detail_temp_sql
        detail_params = [guest_id, guest_id]

    with connection.cursor() as cursor:

        cursor.execute("""
            SELECT
                d.tran_id,
                d.tran_date,
                d.tran_head_id,
                COALESCE(h.tran_head_name, ''),
                d.tran_type_with,
                COALESCE(tw.tran_with_name, ''),
                d.tran_user,
                COALESCE(u.user_name, ''),
                d.quantity_actual,
                d.quantity_issue,
                d.quantity_return,
                d.cp,
                d.mrp,
                d.tot_amount
            FROM (""" + detail_sql + """) d
            LEFT JOIN transaction__heads h
                ON h.id = d.tran_head_id
            LEFT JOIN transaction__withs tw
                ON tw.id = d.tran_type_with
            LEFT JOIN user__infos u
                ON CONVERT(u.user_id USING utf8mb4) COLLATE utf8mb4_unicode_ci = d.tran_user
            ORDER BY d.tran_id ASC, d.row_id ASC
        """, detail_params)

        rows = cursor.fetchall()

    results = []

    for row in rows:
        results.append({
            "tran_id": row[0],
            "tran_date": str(row[1]) if row[1] else "",
            "tran_head_id": row[2],
            "tran_head_name": row[3],
            "tran_with_id": row[4],
            "tran_with_name": row[5],
            "tran_user_id": row[6],
            "tran_user_name": row[7],
            "qty_received": row[8],
            "qty_issued": row[9],
            "qty_return": row[10],
            "cp": row[11],
            "mrp": row[12],
            "total_amount": row[13]
        })

    # =====================================================
    # MAINS - MAIN
    # =====================================================
    main_sql = """
        SELECT
            CONVERT(m.tran_id USING utf8mb4) COLLATE utf8mb4_unicode_ci AS tran_id,
            m.discount,
            m.payment,
            m.bill_amount
        FROM transaction__mains m
        WHERE m.tran_user = %s
    """

    # =====================================================
    # MAINS - TEMP
    # =====================================================
    temp_sql = """
        SELECT
            CONVERT(t.tran_id USING utf8mb4) COLLATE utf8mb4_unicode_ci AS tran_id,
            t.discount,
            t.payment,
            t.bill_amount
        FROM transaction__mains__temps t
        WHERE t.tran_user = %s
          AND t.tran_id NOT IN (SELECT tran_id FROM transaction__mains)
    """

    if status == "verified":
        m_sql = main_sql
        m_params = [guest_id]
    elif status == "non_verified":
        m_sql = temp_sql
        m_params = [guest_id]
    else:
        m_sql = main_sql + " UNION ALL " + temp_sql
        m_params = [guest_id, guest_id]

    with connection.cursor() as cursor:
        cursor.execute(m_sql, m_params)
        rows = cursor.fetchall()

    result_frm_transaction__mains = []

    for row in rows:
        result_frm_transaction__mains.append({
            "tran_id": row[0],
            "discount": row[1],
            "payment": row[2],
            "bill_amount": row[3]
        })

    return JsonResponse({
        "success": True,
        "results": results,
        "result_frm_transaction__mains": result_frm_transaction__mains
    })
#-------------privew------------
# =========================================================
# HOTEL TRANSACTION PREVIEW
# =========================================================
def hotel_party_payment_preview(request, transaction_id):
    try:
        with connection.cursor() as cursor:

            # =========================
            # MAIN + GUEST + SR
            # =========================
            cursor.execute("""
                SELECT
                    tm.id,
                    tm.tran_id,
                    tm.invoice_ref,
                    tm.tran_date,
                    tm.tran_user,

                    hg.guest_id,
                    hg.guest_name,
                    hg.mobile,
                    hg.address,
                    hg.gender,

                    sr.name AS sr_name,

                    tm.bill_amount,
                    tm.discount,
                    tm.net_amount,
                    tm.payment,
                    tm.due_col,
                    tm.due_disc,
                    tm.due

                FROM transaction__mains tm

                LEFT JOIN hotel__guests__info hg
                    ON hg.guest_id COLLATE utf8mb4_general_ci
                    = tm.tran_user COLLATE utf8mb4_general_ci

                LEFT JOIN item__sr_agents sr
                    ON sr.custom_sr_id COLLATE utf8mb4_general_ci
                    = tm.sr_id COLLATE utf8mb4_general_ci

                WHERE tm.id = %s
                LIMIT 1
            """, [transaction_id])

            row = cursor.fetchone()

            if not row:
                return JsonResponse({
                    "success": False,
                    "error": "Transaction not found"
                }, status=404)

            transaction = {
                "id": row[0],
                "tran_id": row[1],
                "invoice_ref": row[2] or row[1],
                "tran_date": str(row[3]) if row[3] else "",

                "guest_id": row[5] or row[4] or "",
                "guest_name": row[6] or "",
                "guest_phone": row[7] or "",
                "guest_address": row[8] or "",
                "guest_gender": row[9] or "",

                "sr_name": row[10] or "",

                "bill_amount": float(row[11] or 0),
                "discount": float(row[12] or 0),
                "net_amount": float(row[13] or 0),
                "payment": float(row[14] or 0),
                "due_col": float(row[15] or 0),
                "due_disc": float(row[16] or 0),
                "due": float(row[17] or 0),
            }

            # =========================
            # TRANSACTION DETAILS + PRODUCT NAME
            # =========================
            cursor.execute("""
                SELECT
                    td.tran_head_id,
                    th.tran_head_name,
                    td.quantity,
                    td.mrp,
                    td.tot_amount

                FROM transaction__details td

                LEFT JOIN transaction__heads th
                    ON th.id = td.tran_head_id

                WHERE td.tran_id = %s

                ORDER BY td.id ASC
            """, [transaction["tran_id"]])

            detail_rows = cursor.fetchall()

            details = []

            for item in detail_rows:
                details.append({
                    "product_id": item[0],
                    "product_name": item[1] or "",
                    "quantity": float(item[2] or 0),
                    "mrp": float(item[3] or 0),
                    "total": float(item[4] or 0),
                })

        return JsonResponse({
            "success": True,
            "transaction": transaction,
            "details": details,
        })

    except Exception as e:
        print("HOTEL PREVIEW ERROR >>>", str(e))
        return JsonResponse({
            "success": False,
            "error": str(e)
        }, status=500)


    
# =========================================================
# FIFO PAYMENT //process hotel payment in FIFO order
# =========================================================
@csrf_exempt
def process_hotel_fifo_payment(request):

    if request.method != "POST":
        return JsonResponse({
            "success": False,
            "error": "Invalid request method"
        }, status=405)

    try:
        payment = float(request.POST.get("payment", 0) or 0)
        ids = json.loads(request.POST.get("ids", "[]"))
    except Exception:
        return JsonResponse({
            "success": False,
            "error": "Invalid data"
        }, status=400)

    if payment <= 0 or not ids:
        return JsonResponse({
            "success": False,
            "error": "Payment and ids required"
        }, status=400)

    placeholders = ",".join(["%s"] * len(ids))
    left = payment
    paid = 0

    with connection.cursor() as cursor:

        cursor.execute(f"""
            SELECT id, due
            FROM transaction__mains
            WHERE id IN ({placeholders})
              AND tran_type = %s
              AND due > 0
            ORDER BY tran_id ASC
            FOR UPDATE
        """, ids + [HOTEL_TRAN_TYPE])

        rows = cursor.fetchall()

        total_due = sum(float(r[1] or 0) for r in rows)

        if payment > total_due:
            return JsonResponse({
                "success": False,
                "error": "Payment cannot be greater than Total Due"
            }, status=400)

        for row_id, due in rows:

            if left <= 0:
                break

            amt = round(min(float(due or 0), left), 2)

            cursor.execute("""
                UPDATE transaction__mains
                SET due_col = COALESCE(due_col, 0) + %s,
                    due = due - %s,
                    updated_at = NOW()
                WHERE id = %s
            """, [amt, amt, row_id])

            left = round(left - amt, 2)
            paid = round(paid + amt, 2)

    return JsonResponse({
        "success": True,
        "paid": paid
    })

#==========================================
#Report pdf
#==========================================
def hotel_payment_report_pdf(request):

    q = (request.GET.get("q") or "").strip()
    start_date = (request.GET.get("start_date") or "").strip()
    end_date = (request.GET.get("end_date") or "").strip()
    tran_user = (request.GET.get("tran_user") or "").strip()
    status = (request.GET.get("status") or "").strip()

    sql = """
        SELECT
            m.tran_id,
            m.invoice_ref,
            m.tran_date,
            COALESCE(u.user_name, m.user_name, '') AS guest_name,
            COALESCE(sr.name, '') AS sr_name,
            COALESCE(m.tran_by, '') AS tran_by,
            m.bill_amount,
            m.discount,
            m.net_amount,
            m.payment,
            m.due_col,
            m.due_disc,
            m.due
        FROM transaction__mains m
        LEFT JOIN user__infos u
            ON (u.user_id = m.tran_user OR CAST(u.id AS CHAR) = m.tran_user)
        LEFT JOIN item__sr_agents sr
            ON sr.custom_sr_id COLLATE utf8mb4_unicode_ci = m.sr_id COLLATE utf8mb4_unicode_ci
        WHERE m.tran_type = %s
    """
    params = [HOTEL_TRAN_TYPE]

    if q:
        sql += """
            AND (m.tran_id LIKE %s OR m.invoice_ref LIKE %s
                 OR m.tran_user LIKE %s OR u.user_name LIKE %s)
        """
        like = f"%{q}%"
        params.extend([like, like, like, like])

    if tran_user:
        sql += " AND m.tran_user = %s"
        params.append(tran_user)

    if status != "":
        sql += " AND m.status = %s"
        params.append(status)

    if start_date:
        sql += " AND DATE(m.tran_date) >= %s"
        params.append(start_date)

    if end_date:
        sql += " AND DATE(m.tran_date) <= %s"
        params.append(end_date)

    sql += " ORDER BY m.tran_id ASC"

    with connection.cursor() as cursor:
        cursor.execute(sql, params)
        data = dictfetchall(cursor)

    total_due = sum(float(r["due"] or 0) for r in data)

    # ---------- PDF ----------
    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        leftMargin=20, rightMargin=20, topMargin=25, bottomMargin=25
    )

    styles = getSampleStyleSheet()

    cell_style = styles["Normal"].clone("HotelReportCell")
    cell_style.fontName = "Helvetica"
    cell_style.fontSize = 6
    cell_style.leading = 8
    cell_style.alignment = 1

    header_style = cell_style.clone("HotelReportHeader")
    header_style.fontName = "Helvetica-Bold"
    header_style.textColor = colors.white

    def cell(value, header=False):
        text = escape(str(value if value is not None else ""))
        return Paragraph(text or "&nbsp;", header_style if header else cell_style)

    elements = []

    elements.append(Paragraph("Hotel Payment Report", styles["Title"]))
    elements.append(Spacer(1, 6))
    elements.append(Paragraph(
        f"Date: {start_date or '-'} to {end_date or '-'}", styles["Normal"]
    ))
    elements.append(Spacer(1, 10))

    table_data = [[
        cell("SL", True), cell("Tran ID", True), cell("Invoice", True),
        cell("Date", True), cell("Guest", True), cell("SR", True),
        cell("Tran By", True), cell("Bill", True), cell("Discount", True),
        cell("Net", True), cell("Advance", True), cell("Due Col", True),
        cell("Due Disc", True), cell("Due", True)
    ]]

    for index, row in enumerate(data, 1):

        try:
            date_text = row["tran_date"].strftime("%Y-%m-%d")
        except Exception:
            date_text = str(row["tran_date"] or "")

        table_data.append([
            cell(index),
            cell(row["tran_id"]),
            cell(row["invoice_ref"] or ""),
            cell(date_text),
            cell(row["guest_name"]),
            cell(row["sr_name"]),
            cell(row["tran_by"]),
            cell(f'{float(row["bill_amount"] or 0):.2f}'),
            cell(f'{float(row["discount"] or 0):.2f}'),
            cell(f'{float(row["net_amount"] or 0):.2f}'),
            cell(f'{float(row["payment"] or 0):.2f}'),
            cell(f'{float(row["due_col"] or 0):.2f}'),
            cell(f'{float(row["due_disc"] or 0):.2f}'),
            cell(f'{float(row["due"] or 0):.2f}')
        ])

    if not data:
        table_data.append([cell("")] + [cell("No data found")] + [cell("")] * 12)

    table = Table(
        table_data,
        repeatRows=1,
        colWidths=[18, 48, 48, 40, 42, 36, 36, 34, 34, 34, 36, 34, 34, 34]
    )

    table.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
        ("BACKGROUND", (0, 0), (-1, 0), colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 2),
        ("RIGHTPADDING", (0, 0), (-1, -1), 2),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("ALIGN", (7, 1), (-1, -1), "RIGHT"),
    ]))

    elements.append(table)
    elements.append(Spacer(1, 12))
    elements.append(Paragraph(f"<b>Total Due:</b> {total_due:.2f}", styles["Normal"]))

    doc.build(elements)
    buffer.seek(0)

    response = HttpResponse(buffer, content_type="application/pdf")
    response["Content-Disposition"] = 'inline; filename="hotel_payment_report.pdf"'
    return response


#========================================================
# HOTEL INVOICE PRINT   
#========================================================

def hotel_invoice_print(request, tran_id):

    with connection.cursor() as cursor:

        # MAIN INFO
        cursor.execute("""
            SELECT
                m.tran_id,
                m.invoice_ref,
                DATE_FORMAT(m.tran_date,'%%d-%%m-%%Y'),
                COALESCE(u.user_name, m.user_name, ''),
                COALESCE(u.user_phone, ''),
                COALESCE(u.address, ''),
                m.bill_amount,
                m.discount,
                m.net_amount,
                m.payment,
                m.due_col,
                m.due_disc,
                m.due
            FROM transaction__mains m
            LEFT JOIN user__infos u
                ON (u.user_id = m.tran_user OR CAST(u.id AS CHAR) = m.tran_user)
            WHERE m.tran_id = %s
              AND m.tran_type = %s
            LIMIT 1
        """, [tran_id, HOTEL_TRAN_TYPE])

        row = cursor.fetchone()

        if not row:
            return render(request, "404.html")

        invoice = {
            "tran_id": row[0],
            "invoice_ref": row[1],
            "tran_date": row[2],
            "guest_name": row[3],
            "guest_phone": row[4],
            "guest_address": row[5],
            "bill_amount": row[6],
            "discount": row[7],
            "net_amount": row[8],
            "payment": row[9],
            "due_col": row[10],
            "due_disc": row[11],
            "due": row[12],
        }

        # DETAILS
        cursor.execute("""
            SELECT
                COALESCE(h.tran_head_name, ''),
                d.quantity,
                d.mrp,
                d.tot_amount
            FROM transaction__details d
            LEFT JOIN transaction__heads h
                ON h.id = d.tran_head_id
            WHERE d.tran_id = %s
            ORDER BY d.id
        """, [tran_id])

        columns = ["tran_head", "quantity", "amount", "tot_amount"]

        details = [dict(zip(columns, r)) for r in cursor.fetchall()]

    return render(
        request,
        "hotel/payment/print_invoice.html",
        {
            "invoice": invoice,
            "details": details
        }
    )