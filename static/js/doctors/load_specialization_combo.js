// ============================================================
// LOAD DOCTOR SPECIALIZATION COMBO
// ============================================================

function loadDoctorSpecializationCombo(selected_id = null, callback = null) {

    let $select = $("#specialization");

    $select.empty().append(
        '<option value="">-- Select Specialization --</option>'
    );

    $.ajax({

        url: "/doctors/load-specialization-combo/",

        type: "GET",

        dataType: "json",

        success: function (response) {

            console.log(
                "Doctor Specialization API Response:",
                response
            );

            if (response.status === "success") {

                let specializations = response.specializations || [];

                $.each(specializations, function (index, item) {

                    $select.append(
                        $("<option>", {
                            value: item.id,
                            text: item.name
                        })
                    );

                });

                // ==========================================
                // SELECT EXISTING VALUE FOR EDIT MODE
                // ==========================================

                if (
                    selected_id !== null &&
                    selected_id !== undefined &&
                    selected_id !== ""
                ) {

                    $select.val(String(selected_id));

                } else {

                    $select.val("");

                }

                console.log(
                    "Total Specializations:",
                    specializations.length
                );

                // ==========================================
                // CALLBACK
                // ==========================================

                if (typeof callback === "function") {

                    callback();

                }

            } else {

                console.error(
                    "Specialization Combo Error:",
                    response.message
                );

            }

        },

        error: function (xhr) {

            console.error(
                "Doctor Specialization Load Error:",
                xhr.status,
                xhr.responseText
            );

        }

    });

}


// ============================================================
// DOCUMENT READY
// ============================================================

$(document).ready(function () {

    console.log("Doctor Specialization JS Loaded");

    loadDoctorSpecializationCombo();

});