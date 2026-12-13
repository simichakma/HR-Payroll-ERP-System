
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

    alert(tran_main_head_id);
    alert(tran_with_id);
    
    if (!tran_main_head_id || !tran_with_id) {
        console.log("Select Transaction Main Head and Transaction With.");
        return;
    }

    if (loading || !hasMoreData) return;

    loading = true;

    let request = $.ajax({
        url: '/general/get-with-users/',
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

        // Save the index where this page begins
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
// Click a user row
// ====================================

$(document)
    .off('click.withUsers', '#tableSearchWithUser .table-row')
    .on('click.withUsers', '#tableSearchWithUser .table-row', function() {

        // currentIndex = Number($(this).attr('data-index'));

        // updateHighlight();

        $('#guest_id').val($(this).attr('data-user-id') || '');
        $('#guest_name').val($(this).attr('data-user-name') || '');
        $('#mobile').val($(this).attr('data-user-phone') || '');

        // alert("Loading");
        loadTransactionWithUserTransactionList();
    });


// ====================================
// Keyboard navigation
// ====================================

$(document)
    .off('keydown.withUsers')
    .on('keydown.withUsers', function(e) {

        // Preserve normal keyboard behavior in form inputs
        if ($(e.target).is('input, textarea, select')) {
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

// Press Enter to select the highlighted user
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