
let currentPage = 1;
let loading = false;
let hasMoreData = true;
let currentUsersRequest = null;

const pageSize = 40;


// ====================================
// Load and search transaction users
// ====================================

function loadWithUsers(page = 1) {

    let tran_main_head_id = $('#transactionmainheads').val() || '';
    let tran_with_id = $('#transaction_with').val() || '';
    let search_with_user = $('#search_with_user').val().trim();

    // Both dropdowns must have values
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
        }

        if (userList.length === 0) {
            hasMoreData = false;
            return;
        }

        let tbody = '';

        userList.forEach(function(a, index) {

            tbody += `
           
                <tr
                    class="table-row ${i === currentIndex ? 'table-active' : ''}"
                    data-user-id="${a.user_id}"
                    data-user-name="${a.user_name}"
                    data-gender="${a.gender}"
                    data-user-phone="${a.user_phone}"
                    data-user-email="${a.user_email}">      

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
                            data-user-id="${a.user_id}">
                            Delete
                        </button>
                    </td>
                </tr>
            `;
        });

        $('#tableSearchWithUser').append(tbody);

        currentPage = page + 1;

        if (userList.length < pageSize) {
            hasMoreData = false;
        }
    });

    request.fail(function(xhr, status) {

        if (status !== 'abort') {
            console.error("Search error:", xhr.responseText);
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

    // Cancel any previous request
    if (currentUsersRequest) {
        currentUsersRequest.abort();
        currentUsersRequest = null;
    }

    loading = false;
    currentPage = 1;
    hasMoreData = true;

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


// Row click event
$(document).on("click", ".table-row", function() {
    // $("#sub_id").val($(this).data("user-id"));
    $("#guest_name").val($(this).data("user-name"));
    $("#mobile").val($(this).data("user-phone"));
    // $("#teachers").val($(this).data("teacher_id"));
});

$(document).on("keydown", function (e) {

    if (userList.length === 0) return;

    if (e.key === "ArrowDown") {
        e.preventDefault();

        if (currentIndex < userList.length - 1) {
            currentIndex++;
            updateHighlight();
        }

        if (currentIndex >= userList.length - 5) {
            offset += limit;
            reloadWithUsers(query, offset, true);
        }
    }

    if (e.key === "ArrowUp") {
        e.preventDefault();

        if (currentIndex > 0) {
            currentIndex--;
            updateHighlight();
        }
    }

});

function updateHighlight() {

    let rows = $("#tableSearchWithUser tr");

    rows.removeClass("table-active");

    if (currentIndex >= 0 && currentIndex < rows.length) {

        let $row = rows.eq(currentIndex);

        $row.addClass("table-active");

        $row[0].scrollIntoView({
            block: "nearest"
        });
    }
}