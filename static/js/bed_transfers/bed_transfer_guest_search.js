$(document).ready(function () {

    let filteredGuests = [];

    let activeIndex = -1;
    let searchTimer = null;
    let searchRequest = null;

    // ==========================================
    // SEARCH GUESTS 
    // ==========================================
    $("#bedGuestSearch").on("input", function () {

        let search = $(this).val().trim();

        clearTimeout(searchTimer);

        if (searchRequest) {
            searchRequest.abort();
            searchRequest = null;
        }

        filteredGuests = [];
        activeIndex = -1;

        if (search.length < 1) {
            $("#bedGuestSearchBody").empty();
            $("#bedGuestSearchResult").hide();
            return;
        }

        searchTimer = setTimeout(function () {

            let request;

            request = $.ajax({
                url: '/bed-transfer/guest-search/',
                type: "GET",

                data: {
                    search: search
                },

                dataType: "json",

                success: function (response) {

                    if ($("#bedGuestSearch").val().trim() !== search) {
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

        let html = "";

        if (filteredGuests.length === 0) {

            html = `
                <tr>
                    <td colspan="6" class="text-center">
                        No Guest Found
                    </td>
                </tr>
            `;

        } else {

            filteredGuests.forEach(function (guest, index) {

                html += `
                    <tr class="bed-guest-row"
                        data-index="${index}"
                        style="cursor:pointer;">

                        <td>${escapeHtml(guest.guest_id)}</td>
                        <td>${escapeHtml(guest.guest_name)}</td>
                        <td>${escapeHtml(guest.mobile)}</td>
                        <td>${escapeHtml(guest.address)}</td>
                        <td>${escapeHtml(guest.category_name)} - Bed ${escapeHtml(guest.bed_no)}</td>

                    </tr>
                `;
            });
        }

        $("#bedGuestSearchBody").html(html);
        $("#bedGuestSearchResult").show();
    }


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
    $(document).on("click", ".bed-guest-row", function () {

        let index = $(this).data("index");

        selectGuest(filteredGuests[index]);
    });


    // ==========================================
    // KEYBOARD NAVIGATION
    // ==========================================
    $("#bedGuestSearch").on("keydown", function (e) {

        if (e.key === "Escape") {
            $("#bedGuestSearchResult").hide();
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

        let $rows = $("#bedGuestSearchBody .bed-guest-row");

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

        $("#booking_id").val(guest.id || "");
        $("#user_id").val(guest.guest_id || "");
        $("#from_category_id").val(guest.category_id || "");
        $("#from_bed").val(guest.bed_id || "");

        $("#guest_id_show").val(guest.guest_id || "");
        $("#guest_name_show").val(guest.guest_name || "");
        $("#guest_mobile_show").val(guest.mobile || "");
        $("#guest_address_show").val(guest.address || "");   
        $("#from_category_name").val(guest.category_name || "");
        $("#from_bed_no").val(guest.bed_no || "");

        $("#bedGuestSearch").val(
            (guest.guest_id || "") + " - " + (guest.guest_name || "")
        );

        $("#bedGuestSearchResult").hide();


        loadBedTransfer(guest.guest_id);

        filteredGuests = [];
        activeIndex = -1;

        $("#bedStatusBody").closest(".card")[0].scrollIntoView({ block: "nearest", behavior: "smooth" });
    }


    // ==========================================
    // CLICK OUTSIDE
    // ==========================================
    $(document).on("click", function (e) {

        if (
            !$(e.target).closest(
                "#bedGuestSearch, #bedGuestSearchResult"
            ).length
        ) {
            $("#bedGuestSearchResult").hide();
        }
    });

});