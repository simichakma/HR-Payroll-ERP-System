
from django.shortcuts import render
from django.http import JsonResponse
from django.db import connection


# ==========================================
# BED CATEGORY LIST PAGE
# ==========================================

def bed_category_list(request):

    return render(request, 'bed_category/bed_category_list.html')


# ==========================================
# BED CATEGORY ADD PAGE
# ==========================================

def bed_category_add(request):

    return render(request, 'bed_category/add.html')


# ==========================================
# BED CATEGORY EDIT PAGE
# ==========================================

def bed_category_edit(request, id):

    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, name, description, status
        FROM hotel__bed__categories
        WHERE id = %s
    """, [id])

    row = cursor.fetchone()
    cursor.close()

    if row:

        category = {
            'id': row[0],
            'name': row[1],
            'description': row[2],
            'status': row[3]
        }

        return render(request, 'bed_category/edit.html', {
            'category': category
        })

    return JsonResponse({
        'status': 'error',
        'message': 'Bed Category not found'
    })


# ==========================================
# LOAD BED CATEGORY
# ==========================================

def get_bed_categories(request):

    if request.method == 'GET':

        try:

            cursor = connection.cursor()

            cursor.execute("""
                SELECT
                    id,
                    name,
                    description,
                    status
                FROM hotel__bed__categories
                ORDER BY id DESC
            """)

            rows = cursor.fetchall()
            cursor.close()

            bed_categories = []

            for row in rows:

                bed_categories.append({
                    'id': row[0],
                    'name': row[1],
                    'description': row[2],
                    'status': row[3]
                })

            return JsonResponse({
                'status': 'success',
                'bed_categories': bed_categories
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


# ==========================================
# SAVE BED CATEGORY
# ==========================================

def save_bed_category(request):

    if request.method == 'POST':

        name = request.POST.get('name')
        description = request.POST.get('description')
        status = request.POST.get('status', '1')

        if not name or not name.strip():

            return JsonResponse({
                'status': 'error',
                'message': 'Bed Category name is required'
            })

        if status not in ['0', '1']:

            return JsonResponse({
                'status': 'error',
                'message': 'Invalid status'
            })

        try:

            cursor = connection.cursor()

            cursor.execute("""
                INSERT INTO hotel__bed__categories
                (
                    name,
                    description,
                    status,
                    added_at
                )
                VALUES (%s, %s, %s, NOW())
            """, [
                name.strip(),
                description or None,
                status
            ])

            cursor.close()

            return JsonResponse({
                'status': 'success',
                'message': 'Bed Category saved successfully!'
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


# ==========================================
# UPDATE BED CATEGORY
# ==========================================

def update_bed_category(request):

    if request.method == 'POST':

        category_id = request.POST.get('id')
        name = request.POST.get('name')
        description = request.POST.get('description')
        status = request.POST.get('status', '1')

        if not category_id:

            return JsonResponse({
                'status': 'error',
                'message': 'Bed Category ID is required'
            })

        if not name or not name.strip():

            return JsonResponse({
                'status': 'error',
                'message': 'Bed Category name is required'
            })

        if status not in ['0', '1']:

            return JsonResponse({
                'status': 'error',
                'message': 'Invalid status'
            })

        try:

            cursor = connection.cursor()

            cursor.execute("""
                SELECT id
                FROM hotel__bed__categories
                WHERE id = %s
            """, [category_id])

            category = cursor.fetchone()

            if not category:

                cursor.close()

                return JsonResponse({
                    'status': 'error',
                    'message': 'Bed Category not found'
                })

            cursor.execute("""
                UPDATE hotel__bed__categories
                SET
                    name = %s,
                    description = %s,
                    status = %s,
                    updated_at = NOW()
                WHERE id = %s
            """, [
                name.strip(),
                description or None,
                status,
                category_id
            ])

            cursor.close()

            return JsonResponse({
                'status': 'success',
                'message': 'Bed Category updated successfully!'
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


# ==========================================
# DELETE BED CATEGORY
# ==========================================

def remove_bed_category(request):

    if request.method == 'POST':

        category_id = request.POST.get('id')

        if not category_id:

            return JsonResponse({
                'status': 'error',
                'message': 'Bed Category ID is required'
            })

        try:

            cursor = connection.cursor()

            cursor.execute("""
                DELETE FROM hotel__bed__categories
                WHERE id = %s
            """, [category_id])

            deleted = cursor.rowcount

            cursor.close()

            if deleted == 0:

                return JsonResponse({
                    'status': 'error',
                    'message': 'Bed Category not found'
                })

            return JsonResponse({
                'status': 'success',
                'message': 'Bed Category removed successfully!'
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

