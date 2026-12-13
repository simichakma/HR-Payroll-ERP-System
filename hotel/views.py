
from django.shortcuts import render
from django.http import JsonResponse
from django.db import connection, transaction
from django.utils import timezone
from django.conf import settings  
import os
import uuid


def hotel_view(request):
    return render(request, 'hotel/guest_info.html')


# ============================================================
# IMAGE UPLOAD
# ============================================================

def save_guest_image(image_file):

    if not image_file:
        return None

    allowed_extensions = [
        '.jpg',
        '.jpeg',
        '.png',
        '.webp'
    ]

    extension = os.path.splitext(image_file.name)[1].lower()

    if extension not in allowed_extensions:

        raise ValueError(
            'Only JPG, JPEG, PNG and WEBP images are allowed.')

    if image_file.size > 5 * 1024 * 1024:

        raise ValueError(
            'Image size must be less than 5 MB.')

    upload_dir = os.path.join(
        settings.MEDIA_ROOT,
        'hotel_guests')

    os.makedirs(
        upload_dir,
        exist_ok=True)

    filename = (
        f"{uuid.uuid4().hex}"
        f"{extension}")

    relative_path = os.path.join(
        'hotel_guests',
        filename)

    full_path = os.path.join(
        settings.MEDIA_ROOT,
        relative_path)

    with open(
        full_path,
        'wb+'
    ) as destination:

        for chunk in image_file.chunks():

            destination.write(
                chunk
            )

    return relative_path.replace(
        os.sep,
        '/'
    )


# ============================================================
# DELETE IMAGE
# ============================================================

def delete_guest_image(image_path):

    if not image_path:
        return

    try:

        full_path = os.path.join(
            settings.MEDIA_ROOT,
            image_path
        )

        if os.path.isfile(full_path):

            os.remove(full_path)

    except Exception:

        pass


# ==========================================
# LOAD HOTEL GUEST
# ==========================================

def load_hotel(request):

    if request.method == 'GET':

        try:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT
                    id, title, guest_name, image, mobile,
                    gender, date_of_birth, nationality,
                    address, check_in, check_out,
                    booking_source, guest_category,
                    Bed_Category, bed_info,
                    emergency_guest_contact, status,
                    entry_by
                FROM hotel__guests__info
                ORDER BY id ASC
            """)

            rows = cursor.fetchall()
            cursor.close()

            hotels = []

            for row in rows:

                hotels.append({
                    'id': row[0],
                    'title': row[1] or '',
                    'guest_name': row[2] or '',
                    'image': row[3] or '',
                    'mobile': row[4] or '',
                    'gender': row[5] or '',
                    'date_of_birth': (
                        row[6].strftime('%Y-%m-%d')
                        if row[6] else ''),
                    'nationality': row[7] or '',
                    'address': row[8] or '',
                    'check_in': (
                        row[9].strftime('%Y-%m-%dT%H:%M')
                        if row[9] else ''),
                    'check_out': (
                        row[10].strftime('%Y-%m-%dT%H:%M')
                        if row[10] else ''),
                    'booking_source': row[11] or '',
                    'guest_category': row[12] or '',
                    'bed_category': row[13] or '',
                    'bed_info': row[14] or '',
                    'emergency_guest_contact': row[15] or '',
                    'status': row[16],
                    'entry_by': row[17] or ''
                })

            return JsonResponse({
                'status': 'success',
                'hotels': hotels
            })

        except Exception as e:
            return JsonResponse({
                'status': 'error',
                'message': str(e)
            }, status=500)

    return JsonResponse({
        'status': 'error',
        'message': 'Invalid request'
    })


# ==========================================
# SAVE HOTEL GUEST
# ==========================================

# ==========================================
# SAVE HOTEL GUEST
# ==========================================

def save_hotel(request):

    if request.method == 'POST':

        guest_db_id = (request.POST.get('guest_id') or '').strip()

        title = request.POST.get('title')
        guest_name = request.POST.get('guest_name')
        mobile = request.POST.get('mobile')
        gender = request.POST.get('gender')
        date_of_birth = request.POST.get('date_of_birth')
        nationality = request.POST.get('nationality')
        address = request.POST.get('address')
        booking_source = request.POST.get('booking_source')
        guest_category = request.POST.get('guest_category')
        check_in = request.POST.get('check_in')
        check_out = request.POST.get('check_out')
        bed_category_id = request.POST.get('bed_category_id')
        bed_info_id = request.POST.get('bed_info_id')
        emergency_guest_contact = request.POST.get('emergency_guest_contact')
        entry_by = request.POST.get('entry_by')
        status = request.POST.get('status') or 'A'

        transactionmainheads = request.POST.get('transactionmainheads')
        transaction_with_method = request.POST.get('transaction_with_method')
        transaction_with = request.POST.get('transaction_with')

        # ==========================================
        # REQUIRED FIELD VALIDATION
        # ==========================================

        if not guest_db_id and (
            not guest_name
            or not mobile
            or not bed_category_id
            or not bed_info_id
        ):
            return JsonResponse({
                'status': 'error',
                'message': 'Please fill all required fields.'
            })

        try:

            with transaction.atomic():

                with connection.cursor() as cursor:

                    # ==========================================
                    # CHECK EXISTING GUEST
                    # ==========================================

                    if guest_db_id:

                        cursor.execute("""
                            SELECT guest_id
                            FROM hotel__guests__info
                            WHERE guest_id = %s
                            LIMIT 1
                        """, [guest_db_id])

                        existing_guest = cursor.fetchone()

                        if existing_guest:

                            return JsonResponse({
                                'status': 'success',
                                'message': 'Existing guest selected',
                                'guest_id': existing_guest[0],
                                'is_new_guest': False
                            })

                        return JsonResponse({
                            'status': 'error',
                            'message': 'Selected guest was not found.'
                        })

                    # ==========================================
                    # CHECK DUPLICATE GUEST
                    # ==========================================

                    cursor.execute("""
                        SELECT guest_id
                        FROM hotel__guests__info
                        WHERE mobile = %s
                          AND guest_name = %s
                        LIMIT 1
                    """, [
                        mobile,
                        guest_name
                    ])

                    existing_guest = cursor.fetchone()

                    if existing_guest:

                        return JsonResponse({
                            'status': 'error',
                            'message': (
                                'Guest already registered. '
                                'Please select existing guest.'
                            ),
                            'guest_id': existing_guest[0]
                        })

                    # ==========================================
                    # GENERATE NEW GUEST ID
                    # ==========================================

                    cursor.execute("""
                        SELECT COALESCE(MAX(id), 0) + 1
                        FROM hotel__guests__info
                    """)

                    next_guest_id = cursor.fetchone()[0]

                    guest_unique_id = f"GUEST{next_guest_id:09d}"

                    # ==========================================
                    # SAVE HOTEL GUEST INFORMATION
                    # ==========================================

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
                        guest_unique_id,
                        title,
                        guest_name,
                        mobile,
                        gender,
                        date_of_birth or None,
                        nationality,
                        address,
                        booking_source,
                        guest_category,
                        check_in or None,
                        check_out or None,
                        bed_category_id,
                        bed_info_id,
                        emergency_guest_contact,
                        status,
                        entry_by
                    ])

                    # ==========================================
                    # SAVE USER INFORMATION
                    # ==========================================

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
                        guest_unique_id,
                        guest_unique_id,
                        title,
                        guest_name,
                        mobile,
                        gender,
                        date_of_birth or None,
                        nationality,
                        address,
                        transactionmainheads,
                        transaction_with_method,
                        transaction_with,
                        1 if status == 'A' else 0,
                        timezone.now()
                    ])

                    # ==========================================
                    # UPDATE BED OCCUPANCY
                    # ==========================================

                    cursor.execute("""
                        UPDATE bed__info
                        SET occupancy = 'occupied'
                        WHERE id = %s
                    """, [bed_info_id])

            # ==========================================
            # SUCCESS RESPONSE
            # ==========================================

            return JsonResponse({
                'status': 'success',
                'message': 'Guest saved successfully',
                'guest_id': guest_unique_id,
                'is_new_guest': True
            })

        except Exception as e:

            return JsonResponse({
                'status': 'error',
                'message': str(e)
            }, status=500)

    return JsonResponse({
        'status': 'error',
        'message': 'Invalid request'
    }, status=405)


# ==========================================
# UPDATE HOTEL GUEST
# ==========================================

def update_hotel(request):

    if request.method == 'POST':

        guest_db_id = request.POST.get('id')
        title = request.POST.get('title')
        guest_name = request.POST.get('guest_name')
        mobile = request.POST.get('mobile')
        gender = request.POST.get('gender')
        date_of_birth = request.POST.get('date_of_birth')
        nationality = request.POST.get('nationality')
        address = request.POST.get('address')
        booking_source = request.POST.get('booking_source')
        guest_category = request.POST.get('guest_category')
        check_in = request.POST.get('check_in')
        check_out = request.POST.get('check_out')
        bed_category_id = request.POST.get('bed_category_id')
        bed_info_id = request.POST.get('bed_info_id')
        emergency_guest_contact = request.POST.get('emergency_guest_contact')
        entry_by = request.POST.get('entry_by')
        status = request.POST.get('status') or 'A'

        if not guest_db_id:
            return JsonResponse({
                'status': 'error',
                'message': 'Guest ID is required'
            })

        try:
            with transaction.atomic():

                cursor = connection.cursor()

                cursor.execute("""
                    SELECT guest_id, bed_info
                    FROM hotel__guests__info
                    WHERE id = %s
                """, [guest_db_id])

                guest = cursor.fetchone()

                if not guest:
                    cursor.close()
                    return JsonResponse({
                        'status': 'error',
                        'message': 'Guest not found'
                    })

                guest_unique_id = guest[0]
                old_bed_id = guest[1]

                cursor.execute("""
                    UPDATE hotel__guests__info
                    SET
                        title = %s,
                        guest_name = %s,
                        mobile = %s,
                        gender = %s,
                        date_of_birth = %s,
                        nationality = %s,
                        address = %s,
                        booking_source = %s,
                        guest_category = %s,
                        check_in = %s,
                        check_out = %s,
                        Bed_Category = %s,
                        bed_info = %s,
                        emergency_guest_contact = %s,
                        entry_by = %s,
                        status = %s
                    WHERE id = %s
                """, [
                    title,
                    guest_name,
                    mobile,
                    gender,
                    date_of_birth or None,
                    nationality,
                    address,
                    booking_source,
                    guest_category,
                    check_in or None,
                    check_out or None,
                    bed_category_id,
                    bed_info_id,
                    emergency_guest_contact,
                    entry_by,
                    status,
                    guest_db_id
                ])

                cursor.execute("""
                    UPDATE user__infos
                    SET
                        title = %s,
                        user_name = %s,
                        user_phone = %s,
                        gender = %s,
                        dob = %s,
                        nationality = %s,
                        address = %s,
                        status = %s
                    WHERE user_id = %s
                """, [
                    title,
                    guest_name,
                    mobile,
                    gender,
                    date_of_birth or None,
                    nationality,
                    address,
                    1 if status == 'A' else 0,
                    guest_unique_id
                ])

                if bed_info_id:

                    if old_bed_id and str(old_bed_id) != str(bed_info_id):
                        cursor.execute("""
                            UPDATE bed__info
                            SET occupancy = 'vacant'
                            WHERE id = %s
                        """, [old_bed_id])

                    cursor.execute("""
                        UPDATE bed__info
                        SET occupancy = 'occupied'
                        WHERE id = %s
                    """, [bed_info_id])

                cursor.close()

            return JsonResponse({
                'status': 'success',
                'message': 'Guest updated successfully'
            })

        except Exception as e:
            return JsonResponse({
                'status': 'error',
                'message': str(e)
            })

    return JsonResponse({
        'status': 'error',
        'message': 'Invalid request'
    })


# ==========================================
# DELETE HOTEL GUEST
# ==========================================

def delete_hotel(request):

    if request.method == 'POST':

        guest_db_id = request.POST.get('id')

        if not guest_db_id:
            return JsonResponse({
                'status': 'error',
                'message': 'Guest ID is required'
            })

        try:
            with transaction.atomic():

                cursor = connection.cursor()

                cursor.execute("""
                    SELECT guest_id, bed_info
                    FROM hotel__guests__info
                    WHERE id = %s
                """, [guest_db_id])

                guest = cursor.fetchone()

                if not guest:
                    cursor.close()
                    return JsonResponse({
                        'status': 'error',
                        'message': 'Guest not found'
                    })

                guest_unique_id = guest[0]
                bed_info_id = guest[1]

                cursor.execute("""
                    DELETE FROM user__infos
                    WHERE user_id = %s
                """, [guest_unique_id])

                cursor.execute("""
                    DELETE FROM hotel__guests__info
                    WHERE id = %s
                """, [guest_db_id])

                if bed_info_id:
                    cursor.execute("""
                        UPDATE bed__info
                        SET occupancy = 'vacant'
                        WHERE id = %s
                    """, [bed_info_id])

                cursor.close()

            return JsonResponse({
                'status': 'success',
                'message': 'Guest deleted successfully'
            })

        except Exception as e:
            return JsonResponse({
                'status': 'error',
                'message': str(e)
            })

    return JsonResponse({
        'status': 'error',
        'message': 'Invalid request'
    })
