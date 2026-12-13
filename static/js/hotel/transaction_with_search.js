$(document).ready(function () {

    let filteredGuests = [];

    let activeIndex = -1;
    let searchTimer = null;
    let searchRequest = null;

    // ==========================================
    // SEARCH GUESTS THROUGH AJAX
    // ==========================================
    $("#transactionWithSearch").on("input", function () {

        let search = $(this).val().trim();

        // alert(search);

        clearTimeout(searchTimer);

        // Cancel the previous request, if still running
        if (searchRequest) {
            searchRequest.abort();
            searchRequest = null;
        }

        filteredGuests = [];
        activeIndex = -1;

        // Require at least 1 characters
        if (search.length < 1) {
            $("#transactionWithSearchBody").empty();
            $("#transactionWithSearchResult").hide();
            return;
        }

        // Wait until typing pauses before sending AJAX
        searchTimer = setTimeout(function () {

            let request;

            request = $.ajax({
                url: window.APP_URLS.TRANSACTION_WITH_SEARCH_URL,
                type: "GET",

                // Send the user's search text to Django
                data: {
                    search: search
                },

                dataType: "json",

                success: function (response) {

                    console.log("Guest search response:", response);

                    // Ignore results for an older search
                    if (
                        $("#transactionWithSearch").val().trim()
                        !== search
                    ) {
                        return;
                    }

                    if (response.status === "success") {
                        filteredGuests = response.results || [];
                    } else {
                        filteredGuests = [];
                    }

                    activeIndex = -1;
                    showGuests();
                },

                error: function (xhr, status) {

                    if (status !== "abort") {
                        console.log(xhr.responseText);
                    }

                },

                complete: function () {
                    if (searchRequest === request) {
                        searchRequest = null;
                    }
                }
            });

            searchRequest = request;

        }, 250);

    });


    // ==========================================
    // SHOW SEARCH RESULTS
    // ==========================================
    function showGuests() {

        // alert("Lo..........");

        let html = "";

        if (filteredGuests.length === 0) {

            html = `
                <tr>
                    <td colspan="4" class="text-center">
                        No Guest Found
                    </td>
                </tr>
            `;

        } else {

            filteredGuests.forEach(function (guest, index) {

                html += `
                    <tr class="guest-row"
                        data-index="${index}"
                        style="cursor:pointer;">

                        <td>${escapeHtml(guest.guest_id)}</td>
                        <td>${escapeHtml(guest.guest_name)}</td>
                        <td>${escapeHtml(guest.mobile)}</td>
                        <td>${escapeHtml(guest.address)}</td>

                    </tr>
                `;

            });

        }

        $("#transactionWithSearchBody").html(html);
        $("#transactionWithSearchResult").show();
    }


    // Safely display values received from the server
    function escapeHtml(value) {

        if (value === null || value === undefined || value === "") {
            return "-";
        }

        return String(value).replace(/[&<>"']/g, function (char) {
            return {
                "&": "&amp;",
                "<": "&lt;",
                ">": "&gt;",
                '"': "&quot;",
                "'": "&#39;"
            }[char];
        });
    }
    // ==========================================
    // CLICK A GUEST
    // ==========================================
    
    $(document).on("click", ".guest-row", function () {

        let index = $(this).data("index");

        selectGuest(filteredGuests[index]);

    });


    // ==========================================
    // KEYBOARD NAVIGATION
    // ==========================================
    $("#transactionWithSearch").on("keydown", function (e) {

        if (e.key === "Escape") {
            $("#transactionWithSearchResult").hide();
            return;
        }

        if (filteredGuests.length === 0) {
            return;
        }

        // DOWN ARROW
        if (e.key === "ArrowDown") {
            e.preventDefault();

            activeIndex++;

            if (activeIndex >= filteredGuests.length) {
                activeIndex = 0;
            }

            activeRow();
        }

        // UP ARROW
        else if (e.key === "ArrowUp") {
            e.preventDefault();

            activeIndex--;

            if (activeIndex < 0) {
                activeIndex = filteredGuests.length - 1;
            }

            activeRow();
        }

        // ENTER
        else if (e.key === "Enter") {
            e.preventDefault();

            if (activeIndex >= 0) {
                selectGuest(filteredGuests[activeIndex]);
            }

        }

    });


    // ==========================================
    // HIGHLIGHT ACTIVE ROW
    // ==========================================
    function activeRow() {

        let $rows = $("#transactionWithSearchBody .guest-row");

        $rows.removeClass("table-primary");

        let $currentRow = $rows.eq(activeIndex);

        $currentRow.addClass("table-primary");

        if ($currentRow.length) {
            $currentRow[0].scrollIntoView({
                block: "nearest",
                behavior: "auto"
            });
        }
    }

    // ==========================================
    // SELECT GUEST
    // ==========================================
    function selectGuest(guest) {

        if (!guest) {
            return;
        }

        $("#guest_id").val(guest.id || "");
        $("#guest_user_id").val(guest.guest_id || "");
        $("#guest_id_display").val(guest.guest_id || "");
        $("#pat_title").val(guest.title || "Mr.");
        $("#guest_name").val(guest.guest_name || "");
        $("#guest_phone").val(guest.mobile || "");
        $("#guest_address").val(guest.address || "");

        $("#transactionWithSearch").val(
            (guest.guest_id || "") + " - " + (guest.guest_name || "")
        );

        $("#transactionWithSearchResult").hide();
        if (typeof loadGuestTransactionHistory === "function") {
            loadGuestTransactionHistory(guest.guest_id || "");
        }
        filteredGuests = [];
        activeIndex = -1;

        // Move focus to the next field
        $("#sr_lookup").trigger("focus");
    }


    // ==========================================
    // CLICK OUTSIDE
    // ==========================================
    $(document).on("click", function (e) {

        if (
            !$(e.target).closest(
                "#transactionWithSearch, #transactionWithSearchResult"
            ).length
        ) {
            $("#transactionWithSearchResult").hide();
        }

    });
})
