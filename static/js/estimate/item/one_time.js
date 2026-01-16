const one_time_data = agency_services_data.filter(item => item.type === "one_time");
one_time_id = one_time_data[0].id


function setOneTimeRowItemsCountSpan(text){
    document.getElementById('one_time_row_items_count_span')
            .textContent = text;
}

function addEstimateOneTimeItem(oneTimeItemRow=null) {
    let one_time_particular_val = null, one_time_amount_val = "";
    if(oneTimeItemRow){
        one_time_particular_val = oneTimeItemRow.one_time_particular;
        one_time_amount_val = `value=${oneTimeItemRow.estimate_amount}`
    }

    let estimateOneTimeItemsTableBody = document.getElementById("estimateOneTimeItemsTableBody");
    let row = document.createElement("tr");
    row.innerHTML = `
        <td class="hidden">
            <input type="text" name="one_time_id[]" value="${one_time_id}" required>
        </td>
        <td class="border-l border-gray-300">
            <input type="text" name="one_time_particular[]" min="0" placeholder="Enter Particular"
                   ${one_time_particular_val}
                   class="w-full p-2 border border-gray-300 rounded one-time-particular" required>
        </td>
        <td>
            <input type="number" name="one_time_amount[]" min="0" placeholder="Enter Amount"
                   ${one_time_amount_val}
                   class="w-full p-2 border border-gray-300 rounded one-time-amount" required>
        </td>
        <td class="text-center border-r border-gray-300 border-l border-gray-300">
            ${showRemoveRowIcon("removeEstimateOneTimeItem(this)")}
        </td>
    `;
    estimateOneTimeItemsTableBody.appendChild(row);
    toggleNoOneTimeItemsMessage();
    setOneTimeRowItemsCountSpan(updateTabItemCounts(estimateOneTimeItemsTableBody));
}

function removeEstimateOneTimeItem(button) {
    let estimateOneTimeItemsTableBody = document.getElementById("estimateOneTimeItemsTableBody");
    if (estimateOneTimeItemsTableBody.rows.length > 0) {
        const row = button.closest('tr');
        row.remove();
        calcOneTime();
        toggleNoOneTimeItemsMessage();
        setOneTimeRowItemsCountSpan(updateTabItemCounts(estimateOneTimeItemsTableBody));
    }
}


function toggleNoOneTimeItemsMessage() {
    const estimateOneTimeItemsTableBody = document.getElementById("estimateOneTimeItemsTableBody");
    const noItemsMessage = document.getElementById("noOneTimeItemsMessage");
    if (estimateOneTimeItemsTableBody.rows.length === 0) {
        noItemsMessage.classList.remove('hidden');
    } else {
        noItemsMessage.classList.add('hidden');
    }
}

function addOneTimeRows(){
    addEstimateOneTimeItem();
}




