const service_data = agency_services_data.filter(item => item.type === "retainer");

let lastSearchTerm = ''; // Track search term
function init_service_select(selectObj, selectData, selectPlaceholder, searchPlaceholder, platform_index){
    selectObj.select2({
        placeholder: selectPlaceholder,
        data: [],
        escapeMarkup: function (markup) {
            return markup;
        },
        matcher: function (params, data) {
            if ($.trim(params.term) === '') {
                return data;
            }
            if (data.text.toLowerCase().includes(params.term.toLowerCase())) {
                return data;
            }
            if (data.text === "Other") {
                return data;
            }
            return null;
        }
    });
    loadselectOptions(selectObj, selectData);
    selectObj.on('select2:open', function () {
        const input = $(this).data('select2').dropdown.$search || $('.select2-search__field');
        input.attr('placeholder', 'Type Service Name...');

        // Store latest search value
        input.on('input', function () {
            lastSearchTerm = $(this).val();
        });
    });
    const selectedId = selectData[platform_index]?.id;
    selectObj.val(selectedId).trigger('change'); // Set selected value after loading
}


function addEstimateRetainerItem(is_auto_added=false, retainerItemRow=null) {
    let estimateRetainerItemsTableBody = document.getElementById("estimateRetainerItemsTableBody");
    retainer_index = is_auto_added ? estimateRetainerItemsTableBody.rows.length : service_data.length;
    otherRemarkDisplay = service_data[retainer_index]?.name === "Other" ? "" : 'style="display: none;"'
    otherRemarkValue = service_data[retainer_index]?.name === "Other" ? "" : '-'
    let retainer_id_val = null, retainer_amount_val = "";
    if(retainerItemRow){
        retainer_id_val = retainerItemRow.agency_service_id;
        retainer_amount_val = `value=${retainerItemRow.estimate_amount}`;
        if(retainerItemRow.retainer_remark !== '-'){
            otherRemarkDisplay = "";
            otherRemarkValue = retainerItemRow.retainer_remark
        }
    }

    let row = document.createElement("tr");
    row.innerHTML = `
    <td class="border-l border-gray-300">
        <select name="retainer_id[]"
                class="w-full h-10 text-sm rounded-lg border border-gray-300 select2 retainer-service-select"
                required>
            <option></option>
        </select>
    </td>
    <td>
        <input type="number" name="retainer_amount[]" min="0" placeholder="Enter Amount" ${retainer_amount_val}
               class="min-h-[2.39rem] w-full p-2 border border-gray-300 rounded retainer-amount" required>
    </td>
    <td class="border border-gray-300 rounded">
        <input type="text" name="retainer_remark[]" placeholder="Enter Remark" ${otherRemarkDisplay}
               class="min-h-[2.39rem] w-full p-2 border border-gray-300 rounded retainer-remark" value="${otherRemarkValue}" required>
    </td>
    <td class="text-center border-r border-gray-300 border-l border-gray-300">
        ${showRemoveRowIcon("removeEstimateRetainerItem(this)")}
    </td>
`;

    estimateRetainerItemsTableBody.appendChild(row);
    const platformSelectObj = $(row).find('select.retainer-service-select');
    const remarkInput = $(row).find('input.retainer-remark');
    init_service_select(platformSelectObj, service_data, 'Select Service',
                        'Type Service Name...', retainer_index);

    platformSelectObj.on('change', function () {
        const selectedText = $(this).find("option:selected").text();
        if (selectedText === "Other") {
            remarkInput.val('').show();  // Auto-fill remark
        } else {
            remarkInput.hide().val('-');
        }
    });
    retainer_id_val
    if(retainer_id_val){
        platformSelectObj.val(retainer_id_val).trigger('change');
    }
    toggleNoRetainerItemsMessage();
    document.getElementById('retainer_row_items_count_span')
        .textContent = updateTabItemCounts(estimateRetainerItemsTableBody);

}


function removeEstimateRetainerItem(button) {
    let estimateRetainerItemsTableBody = document.getElementById("estimateRetainerItemsTableBody");
    if (estimateRetainerItemsTableBody.rows.length > 0) {
        const row = button.closest('tr');
        row.remove();
        calcRetainer();
        toggleNoRetainerItemsMessage();
        document.getElementById('retainer_row_items_count_span')
            .textContent = updateTabItemCounts(estimateRetainerItemsTableBody);
    }
}


function toggleNoRetainerItemsMessage() {
    const estimateRetainerItemsTableBody = document.getElementById("estimateRetainerItemsTableBody");
    const noItemsMessage = document.getElementById("noRetainerItemsMessage");
    if (estimateRetainerItemsTableBody.rows.length === 0) {
        noItemsMessage.classList.remove('hidden');
    } else {
        noItemsMessage.classList.add('hidden');
    }
}


function addRetainerRows(){
    addEstimateRetainerItem(true);
    addEstimateRetainerItem(true);
    addEstimateRetainerItem(true);
    addEstimateRetainerItem(true);
    addEstimateRetainerItem(true);

}




