// ================FIFO System====================
let currentPage = 1;
let loading = false;
let hasMoreData = true;
let currentUsersRequest = null;

const pageSize = 40;

let loadedUsers = [];
let currentIndex = -1;


// ====================================
// Load and search transaction users
// ====================================

function loadWithUsers(page = 1) {

    let tran_main_head_id = $('#transactionmainheads').val() || '';
    let tran_with_id = $('#transaction_with').val() || '';
    let search_with_user = ($('#search_with_user').val() || '').trim();

    // alert(tran_main_head_id);
    // alert(tran_with_id);

    if (!tran_main_head_id || !tran_with_id) {
        console.log("Select Transaction Main Head and Transaction With.");
        return;
    }

    if (loading || !hasMoreData) return;

    loading = true;

    let request = $.ajax({
        url: '/hotel/get-with-users/',
        method: 'GET',
        dataType: 'json',
        data: {
            page: page,
            limit: pageSize,
            tran_main_head_id: tran_main_head_id,
            tran_with_id: tran_with_id,
            search_with_user: search_with_user
        }
    });

    currentUsersRequest = request;

    request.done(function(response) {

        let userList = response.with_user_list || [];

        console.log("Search text:", search_with_user);
        console.log("Returned users:", userList);

        if (page === 1) {
            $('#tableSearchWithUser').empty();
            loadedUsers = [];
            currentIndex = -1;
        }

        if (userList.length === 0) {
            hasMoreData = false;
            return;
        }

        let startingIndex = loadedUsers.length;

        let tbody = '';

        userList.forEach(function(a, index) {

            let rowIndex = startingIndex + index;

            tbody += `
                <tr
                    class="table-row ${rowIndex === currentIndex ? 'table-active' : ''}"
                    data-index="${rowIndex}"
                    data-user-id="${a.user_id || ''}"
                    data-user-name="${a.user_name || ''}"
                    data-gender="${a.gender || ''}"
                    data-user-phone="${a.user_phone || ''}"
                    data-user-email="${a.user_email || ''}">

                    <td>${((page - 1) * pageSize) + index + 1}</td>
                    <td>${a.user_id || ''}</td>
                    <td>${a.user_name || ''}</td>
                    <td>${a.gender || ''}</td>
                    <td>${a.user_phone || ''}</td>
                    <td>${a.address || ''}</td>
                    <td>${a.user_email || ''}</td>

                    <td>
                        <button type="button"
                            class="btn btn-sm btn-warning selectBtn"
                            data-user-id="${a.user_id || ''}">
                            Select
                        </button>

                        <button type="button"
                            class="btn btn-sm btn-danger deleteBtn"
                            data-user-id="${a.user_id || ''}">
                            Delete
                        </button>
                    </td>
                </tr>
            `;
        });

        $('#tableSearchWithUser').append(tbody);

        // Keep all loaded users available for keyboard navigation
        loadedUsers = loadedUsers.concat(userList);

        currentPage = page + 1;

        if (userList.length < pageSize) {
            hasMoreData = false;
        }
    });

    request.fail(function(xhr, status) {

        if (status !== 'abort') {
            console.error("Search error:", xhr.status, xhr.responseText);
            alert('Failed to load with user list.');
        }
    });

    request.always(function() {

        if (currentUsersRequest === request) {
            loading = false;
            currentUsersRequest = null;
        }
    });
}


// ====================================
// Reset and reload the user list
// ====================================

function reloadWithUsers() {

    if (currentUsersRequest) {
        let oldRequest = currentUsersRequest;
        currentUsersRequest = null;
        oldRequest.abort();
    }

    loading = false;
    currentPage = 1;
    hasMoreData = true;
    currentIndex = -1;
    loadedUsers = [];

    $('#tableSearchWithUser').empty();

    loadWithUsers(1);
}


// ====================================
// When Transaction With changes
// ====================================

$(document)
    .off('change.withUsers', '#transaction_with')
    .on('change.withUsers', '#transaction_with', function() {
        reloadWithUsers();
    });


// ====================================
// When the user types in the search box
// ====================================

$(document)
    .off('input.withUsers', '#search_with_user')
    .on('input.withUsers', '#search_with_user', function() {
        reloadWithUsers();
    });


// ====================================
// Click a user row / Select Button
// ====================================
$(document).on('click', '#tableSearchWithUser .table-row', function () {

    let userId = $(this).data('user-id');
    let userName = $(this).data('user-name');
    let userPhone = $(this).data('user-phone');

    // form e boshai
    $('#guest_id').val(userId);
    $('#guest_name').val(userName);
    $('#mobile').val(userPhone);

    // search box e o dekhai
    $('#search_with_user').val(userId + ' - ' + userName);

    window.selectedGuestUserId = userId;

    // history ar payment list load
    loadGuestTransactionHistory(userId);
    window.loadHotelPaymentList();
});

// ====================================
// Keyboard navigation
// ====================================

$(document)
    .off('keydown.withUsers')
    .on('keydown.withUsers', function(e) {

        // Preserve normal keyboard behavior in form inputs
                // Preserve normal keyboard behavior in other form inputs
        if (
            $(e.target).is('input, textarea, select') && !$(e.target).is('#search_with_user')) {
            return;
        }

        if (loadedUsers.length === 0) return;

        if (e.key === 'ArrowDown') {
            e.preventDefault();

            if (currentIndex < loadedUsers.length - 1) {
                currentIndex++;
                updateHighlight();
            }

            // Load another page near the end of the current list
            if (
                currentIndex >= loadedUsers.length - 5 &&
                hasMoreData &&
                !loading
            ) {
                loadWithUsers(currentPage);
            }
        }

        if (e.key === 'ArrowUp') {
            e.preventDefault();

            if (currentIndex > 0) {
                currentIndex--;
                updateHighlight();
            }
        }

        if (e.key === 'Enter' && currentIndex >= 0) {
            $('#tableSearchWithUser tr.table-row')
                .eq(currentIndex)
                .trigger('click');
        }
    });


// ====================================
// Highlight the current row
// ====================================

function updateHighlight() {

    let rows = $('#tableSearchWithUser tr.table-row');

    rows.removeClass('table-active');

    if (currentIndex >= 0 && currentIndex < rows.length) {

        let $row = rows.eq(currentIndex);

        $row.addClass('table-active');

        $row[0].scrollIntoView({
            block: 'nearest'
        });
    }
}


// ====================================
// Initial load
// ====================================

$(document).ready(function() {

    if (
        $('#transactionmainheads').val() &&
        $('#transaction_with').val()
    ) {
        loadWithUsers(1);
    }

});


// ====================================
// Press Enter to select the highlighted user
// ====================================

$(document)
    .off('keydown.withUsersEnter')
    .on('keydown.withUsersEnter', function(e) {

        if (e.key !== 'Enter') return;

        // Work when using the search box or user table
        if (
            !$(e.target).is('#search_with_user') &&
            !$(e.target).closest('#tableSearchWithUser').length
        ) {
            return;
        }

        let $rows = $('#tableSearchWithUser .table-row');

        if ($rows.length === 0) return;

        e.preventDefault();

        // Select the first row if none is highlighted
        if (currentIndex < 0 || currentIndex >= $rows.length) {
            currentIndex = 0;
            updateHighlight();
        }

        // Trigger your existing click handler
        $rows.eq(currentIndex).trigger('click');
    });

// ==========================================
// LOAD GUEST TRANSACTION HISTORY
// ==========================================
function histEsc(v) {
    if (v === null || v === undefined || v === '') return '-';
    return $('<div>').text(v).html();
}

let guestHistoryRequest = null;

function loadGuestTransactionHistory(guestId) {

    const $tbody = $('#guestTransactionHistoryBody');

    if (guestHistoryRequest) guestHistoryRequest.abort();

    if (!guestId) {$tbody.empty();return;}

    $tbody.html('<tr><td colspan="17" class="text-center">Loading...</td></tr>');

    guestHistoryRequest = $.ajax({

        url: '/hotel/payment/guest-history/',
        type: 'GET',
        dataType: 'json',
        data: {
            guest_id: guestId,
            status: $("#status").val()
        },

        success: function (response) {

            const rows = response.results || [];

            if (!rows.length) {$tbody.html('<tr><td colspan="17" class="text-center">No Transaction History Found</td></tr>');
                return;
            }

            // Total advance received
            // let remainingAdvance = Number(response.advance_amount) || 0;
            // 

            const mains = response.result_frm_transaction__mains || [];
            
            const remAdvance = {};
                mains.forEach(function (m) {
                    remAdvance[m.tran_id] = Number(m.payment) || 0;
                });

            let html = '';

            rows.forEach(function (item, i) {

                let rowAmount = Math.round(Number(item.total_amount) || 0);

                // // FIFO advance allocation
                // let advance_rate = Math.min(rowAmount, remainingAdvance);
                // let discount_rate = Math.min(rowAmount, remainingDiscount);
                // let due_discount_rate = Math.min(rowAmount, remainingDueDiscount);
                // let due_collection_rate = Math.min(rowAmount, remainingDueCollection);

                let due = Number(item.total_amount) || 0;

                let advance_rate = Math.min(due, remAdvance[item.tran_id] || 0);
                remAdvance[item.tran_id] -= advance_rate;
                due -= advance_rate;


                let discount_rate = 0;
                let due_discount_rate = 0;
                let due_collection_rate = 0;



                // Deduct allocated advance
                // remainingAdvance -= advance_rate;
                // remainingDiscount -= discount_rate;
                // remainingDueDiscount -= due_discount_rate;
                // remainingDueCollection -= due_collection_rate;

                html += `
                    <tr>
                        <td>${i + 1}</td>
                        <td>${histEsc(item.tran_id)}</td>
                        <td>${histEsc(item.tran_date)}</td>
                        <td>${histEsc(item.tran_with_id)}</td>
                        <td>${histEsc(item.tran_with_name)}</td>
                        <td>${histEsc(item.tran_user_id)}</td>
                        <td>${histEsc(item.tran_user_name)}</td>
                        <td>${histEsc(item.tran_head_id)}</td>
                        <td>${histEsc(item.tran_head_name)}</td>
                        <td class="text-end">${histEsc(item.qty_received)}</td>
                        <td class="text-end">${histEsc(item.qty_issued)}</td>
                        <td class="text-end">${histEsc(item.qty_return)}</td>
                        <td class="text-end">${histEsc(item.cp)}</td>
                        <td class="text-end">${histEsc(item.mrp)}</td>
                        <td class="text-end">${histEsc(item.total_amount)}</td>
                        <td class="text-end">${histEsc(discount_rate)}</td>
                        <td class="text-end">${histEsc(advance_rate)}</td>
                        <td class="text-end">${histEsc(due_discount_rate)}</td>
                        <td class="text-end">${histEsc(due_collection_rate)}</td>
                        <td class="text-end">${histEsc(due)}</td>
                        <td><button class="btn btn-sm btn-warning historyPayBtn" data-tran-id="${histEsc(item.tran_id)}">Payment</button></td>
                        <td></td>
                    </tr>`;
            });

            $tbody.html(html);
        },

        error: function (xhr, status) {
            if (status === 'abort') return;
            console.error('Guest History Error:', xhr.responseText);
            $tbody.html('<tr><td colspan="17" class="text-center text-danger">Failed to load transaction history</td></tr>');
        }
    });
}

