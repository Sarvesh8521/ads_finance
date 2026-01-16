const platform_data = agency_services_data.filter(item => item.type === "media");


function addEstimateMediaItem(is_auto_added=false, mediaItemRow=null) {
    let media_platform_val = null, media_amount_val = "";
    let media_agency_fee_percentage_val = `value="10"`, media_agency_fee_fixed_val = `value="0"`;
    let amount_plus_agency_fee_val = "";
    if(mediaItemRow){
        console.log(mediaItemRow);
        media_platform_val = mediaItemRow.agency_service_id;
        media_amount_val = `value="${mediaItemRow.estimate_amount}"`;
        media_agency_fee_percentage_val = `value="${mediaItemRow.media_agency_fee_percentage}"`;
        media_agency_fee_fixed_val = `value="${mediaItemRow.media_agency_fee_fixed}"`;
        amount_plus_agency_fee_val = `<div>
                                        <span>${formatCurrencyWithoutDigits(mediaItemRow.estimate_amount)}</span>
                                        <span>+ ${formatCurrencyWithoutDigits(mediaItemRow.media_agency_fee)}</span>
                                     </div>`;
    }
    let estimateMediaItemstableBody = document.getElementById("estimateMediaItemstableBody");
    platform_index = is_auto_added ? estimateMediaItemstableBody.rows.length : platform_data.length;
    let row = document.createElement("tr");
    row.innerHTML = `
        <td class="text-center border border-gray-300 rounded">
            <div>
                <select name="platform_id[]"
                        class="min-h-[2.55rem] h-full w-full p-2 border border-gray-300 media-platform-select"
                        required>
                </select>
            </div>
        </td>
        <td class="text-center border border-gray-300 rounded">
            <div>
                <input type="number" name="media_amount[]" min="0" placeholder="Enter Amount" ${media_amount_val}
                       class="min-h-[2.55rem] w-full p-2 border border-gray-300 rounded media-amount" required>
            </div>
        </td>
        <td class="text-center border border-gray-300 rounded">
            <div>
                <input type="number" name="media_agency_fee_percentage[]" min="0" placeholder="Enter Fee in %"
                        ${media_agency_fee_percentage_val} required
                        class="min-h-[2.55rem] w-full p-2 border border-gray-300 rounded media-agency-fee-perc">
            </div>
        </td>
        <td class="text-center border border-gray-300 rounded">
            <div>
                <input type="number" name="media_agency_fee_fixed[]" min="0" placeholder="Enter Fee in INR"
                        ${media_agency_fee_fixed_val} required
                        class="min-h-[2.55rem] w-full p-2 border border-gray-300 rounded media-agency-fee-fixed">
            </div>
        </td>
        <td class="text-center border border-gray-300 rounded">
            <div class="bg-gray-200 w-full p-2 border border-gray-300 rounded text-sm media-total whitespace-normal break-words min-h-[2.55rem] relative placeholder-div"
                data-placeholder="Amount + Agency Fee ₹"
                contenteditable="false">${amount_plus_agency_fee_val}</div>
        </td>
        <td class="text-center border border-gray-300 rounded">
            <div class="mt-[0.05rem]">
                ${showRemoveRowIcon("removeEstimateMediaItem(this)")}
            </div>
        </td>

    `;
    estimateMediaItemstableBody.appendChild(row);
    const platformSelectObj = $(row).find('select.media-platform-select');
    init_select2(platformSelectObj, platform_data, 'Select Platform', 'Type Platform Name...', platform_index);
    if(media_platform_val){
        platformSelectObj.val(media_platform_val).trigger('change');
    }
    document.getElementById('media_row_items_count_span')
        .textContent = updateTabItemCounts(estimateMediaItemstableBody);
    toggleNoMediaItemsMessage();
}

function removeEstimateMediaItem(button) {
    let estimateMediaItemstableBody = document.getElementById("estimateMediaItemstableBody");
    if (estimateMediaItemstableBody.rows.length > 0) {
        const row = button.closest('tr');
        row.remove();
        calcMedia();
        toggleNoMediaItemsMessage();
        document.getElementById('media_row_items_count_span')
            .textContent = updateTabItemCounts(estimateMediaItemstableBody);
    }
}


function toggleNoMediaItemsMessage() {
    const estimateMediaItemstableBody = document.getElementById("estimateMediaItemstableBody");
    const noItemsMessage = document.getElementById("noMediaItemsMessage");
    if (estimateMediaItemstableBody.rows.length === 0) {
        noItemsMessage.classList.remove('hidden');
    } else {
        noItemsMessage.classList.add('hidden');
    }
}


function addMediaRows(){
    addEstimateMediaItem(true);
    addEstimateMediaItem(true);
    addEstimateMediaItem(true);
    addEstimateMediaItem(true);
}




