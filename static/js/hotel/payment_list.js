// =========================
// TODAY DATE 
// =========================
function setTodayDate() {

    if ($('#start_date').val() || $('#end_date').val()) {
        return;
    }

    let today = new Date();

    let date =
        today.getFullYear() + '-' +
        String(today.getMonth() + 1).padStart(2, '0') + '-' +
        String(today.getDate()).padStart(2, '0');

    $('#start_date').val(date);
    $('#end_date').val(date);
}


// =========================
// LOAD PAYMENT LIST
// =========================
function loadPaymentList() {

    let guestUser = window.selectedGuestUserId || '';

    $.ajax({
        url: window.APP_URLS.PAYMENT_LIST_URL,
        method: 'GET',
        dataType: 'json',
        data: {
            q: $('#supplierSearch').val().trim(),
            limit: $('#perPage').val() || 50,
            start_date: guestUser ? '' : $('#start_date').val(),
            end_date: guestUser ? '' : $('#end_date').val(),
            status: $('#status').val(),
            guest_id: $('#guest_filter').val(),
            sr_id: $('#sr_filter').val(),
            tran_by: $('#tran_by_filter').val(),
            tran_user: guestUser
        },
        success: function (response) {
            let payment_list = response.results || [];
            let tbody = '';
            let totalDue = 0;

            $.each(payment_list, function (index, s) {

                totalDue += Number(s.due) || 0;

                tbody += `
                    <tr class="list-row" data-id="${s.id}">
                        <td>${index + 1}</td>
                        <td>${s.tran_id || ''}</td>
                        <td>${s.invoice_ref || ''}</td>
                        <td>${s.tran_date || ''}</td>
                        <td>${s.supplier_name || ''}</td>
                        <td>${s.guest_name || ''}</td>
                        <td>${s.sr_name || ''}</td>
                        <td>${s.tran_by || ''}</td>
                        <td class="text-end">${s.bill_amount || 0}</td>
                        <td class="text-end">${s.discount || 0}</td>
                        <td class="text-end">${s.net_amount || 0}</td>
                        <td class="text-end">${s.payment || 0}</td>
                        <td class="text-end">${s.due_col || 0}</td>
                        <td class="text-end">${s.due_disc || 0}</td>
                        <td class="text-end">${s.due || 0}</td>
                        <td class="text-center">
                            <a href="/hotel/payment/edit/${s.id}/" class="btn btn-sm btn-warning">
                                Payment
                            </a>
                            <button class="btn btn-sm btn-info previewBtn" data-id="${s.id}">
                                Preview
                            </button>
                        </td>
                    </tr>
                `;
            });

            if (payment_list.length === 0) {
                tbody = `
                    <tr>
                        <td colspan="16" class="text-center">No Payment Found</td>
                    </tr>
                `;
            }

            $('#paymentListTableBody').html(tbody);
            $('#total_due').val(totalDue.toFixed(2));
        },

        error: function () {
            alert('Failed to load Payment list...');
        }
    });
}

// search_with_user.js guest select to call payment list reload 
window.loadHotelPaymentList = loadPaymentList;


$(document).ready(function () {
    setTodayDate();
    loadPaymentList();
});


// =========================
// FILTER CHANGE 
// =========================
$(document).on('change', '#start_date, #end_date, #status, #perPage, #guest_filter, #sr_filter, #tran_by_filter', function () {
    loadPaymentList();
});


// =========================
// STATUS CHANGE 
// =========================
$(document).on('change', '#status', function () {
    if (window.selectedGuestUserId && typeof loadGuestTransactionHistory === 'function') {
        loadGuestTransactionHistory(window.selectedGuestUserId);
    }
});


// =========================
// SEARCH
// =========================
let typingTimer;

$(document).on('input', '#supplierSearch', function () {
    clearTimeout(typingTimer);
    typingTimer = setTimeout(loadPaymentList, 300);
});


// =========================
// FILTER BUTTON
// =========================
$(document).on('submit', '#hotelFilterForm', function (e) {
    e.preventDefault();
    loadPaymentList();
});


// =========================
// PREVIEW BUTTON
// =========================
$(document).on('click', '.previewBtn', function (e) {
    e.preventDefault();

    let id = $(this).data('id');

    $.ajax({
        url: window.APP_URLS.PAYMENT_PREVIEW_URL + id + '/',
        method: 'GET',
        dataType: 'json',
        success: function (response) {

            if (!response.success) {
                alert(response.error || 'Preview failed');
                return;
            }

            let t = response.transaction || {};
            let details = response.details || [];

            // Invoice information
            $('#previewInvoiceNoText').text(t.invoice_ref || '-');
            $('#previewInvoiceNoBarcode').text(t.invoice_ref || '-');
            $('#previewTranDate').text(t.tran_date || '-');
            $('#previewGuestName').text(t.guest_name || '-');
            $('#previewGuestPhone').text(t.guest_phone || '-');
            $('#previewGuestId').text(t.guest_id || '-');
            $('#previewGuestIdBarcode').text(t.guest_id || '-');
            $('#previewSrName').text(t.sr_name || '-');
            $('#previewGuestAddress').text(t.guest_address || '-');
            $('#previewBottomGuestName').text(t.guest_name || '-');

            // Payment summary
            $('#previewInvoiceAmount').text(Number(t.bill_amount).toFixed(2));
            $('#previewDiscount').text(Number(t.discount).toFixed(2));
            $('#previewNetAmount').text(Number(t.net_amount).toFixed(2));
            $('#previewAdvance').text(Number(t.payment).toFixed(2));
            $('#previewDueCollection').text(Number(t.due_col).toFixed(2));
            $('#previewDueDiscount').text(Number(t.due_disc).toFixed(2));
            $('#previewBalance').text(Number(t.due).toFixed(2));
            $('#previewPaymentStatusBox').text(Number(t.due) <= 0 ? 'Paid' : 'Due');

            // Product details
            let tbody = '';

            $.each(details, function (index, s) {
                tbody += `
                    <tr>
                        <td>${index + 1}</td>
                        <td>${s.product_id || ''}</td>
                        <td>${s.product_name || ''}</td>
                        <td>${s.quantity}</td>
                        <td>${Number(s.mrp).toFixed(2)}</td>
                        <td>${Number(s.total).toFixed(2)}</td>
                    </tr>
                `;
            });

            if (details.length === 0) {
                tbody = `
                    <tr>
                        <td colspan="6" class="text-center">No transaction details found</td>
                    </tr>
                `;
            }

            $('#previewTransactionRows').html(tbody);
            $('#openPrintableInvoiceBtn').data('tran-id', t.tran_id);
            $('#transactionPreviewModal').modal('show');
        },

        error: function () {
            alert('Failed to load Preview...');
        }
    });
});


// =========================
// PRINT INVOICE 
// =========================
$(document).on('click', '#openPrintableInvoiceBtn', function (e) {
    e.preventDefault();

    let tranId = $(this).data('tran-id');

    if (!tranId) {
        alert('Invoice not found');
        return;
    }

    window.open('/hotel/payment/invoice/' + tranId + '/', '_blank');
});


// =========================
// PROCEED (FIFO PAYMENT)
// =========================
$(document).on('click', '#fifo_pay_btn', function (e) {
    e.preventDefault();

    let amount = parseFloat($('#fifo_payment').val()) || 0;

    if (amount <= 0) {
        alert('Enter payment amount');
        return;
    }

    let ids = [];
    $('#paymentListTableBody .list-row').each(function () {
        ids.push($(this).data('id'));
    });

    if (ids.length === 0) {
        alert('No payable rows found');
        return;
    }

    $.ajax({
        url: window.APP_URLS.FIFO_PAYMENT_URL || '/hotel/payment/process-fifo-payment/',
        method: 'POST',
        headers: { "X-CSRFToken": csrftoken },
        data: {
            'payment': amount,
            'ids': JSON.stringify(ids)
        },
        success: function (response) {

            if (!response.success) {
                alert(response.error || 'Payment failed');
                return;
            }

            alert('Paid: ' + response.paid);
            $('#fifo_payment').val('');
            loadPaymentList();

            if (window.selectedGuestUserId && typeof loadGuestTransactionHistory === 'function') {
                loadGuestTransactionHistory(window.selectedGuestUserId);
            }
        },
        error: function () {
            alert('Payment failed...');
        }
    });
});


// =========================
// PRINT REPORT
// =========================
$(document).on('click', '#printReportBtn', function (e) {
    e.preventDefault();

    let url = '/hotel/payment/report/pdf/'
        + '?q=' + encodeURIComponent($('#supplierSearch').val().trim())
        + '&start_date=' + $('#start_date').val()
        + '&end_date=' + $('#end_date').val()
        + '&tran_user=' + encodeURIComponent(window.selectedGuestUserId || '')
        + '&status=' + ($('#status').val() || '');

    window.open(url, '_blank');
});