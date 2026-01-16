function addReleaseOrderMediaItem(media_rows=null) {
    let releaseOrderMediaItemstableBody = document.getElementById("releaseOrderMediaItemstableBody");
    let row = document.createElement("tr");
    let site_name_val = "";
    let ad_unit_val = "";
    let buying_type_val = "";
    let media_cost_val = "";
    if (media_rows){
        site_name_val = `value="${media_rows.site_name}"`;
        ad_unit_val = `value="${media_rows.ad_unit}"`;
        buying_type_val = `value="${media_rows.buying_type}"`;
        media_cost_val = `value="${media_rows.media_cost}"`;
    }


    row.innerHTML = `
        <td>
            <input type="text" name="site_name[]" placeholder="Site name"
                   class="w-full p-2 border border-gray-300 rounded required-toggleable-inp"
                   ${site_name_val} required>
        </td>
        <td>
            <input type="text" name="ad_unit[]" placeholder="Ad unit"
                   class="w-full p-2 border border-gray-300 rounded required-toggleable-inp"
                   ${ad_unit_val} required>
        </td>
        <td>
            <input type="text" name="buying_type[]" placeholder="Buying Type"
                   class="w-full p-2 border border-gray-300 rounded required-toggleable-inp"
                   ${buying_type_val} required>
        </td>
        <td>
            <input type="number" name="release_amount[]" placeholder="Media Cost"
                    class="w-full p-2 border border-gray-300 rounded release-media-cost required-toggleable-inp"
                    ${media_cost_val} required>

        </td>
        <td class="text-center border-r border-gray-300 border-l border-gray-300">
            <button type="button" onclick="removeReleaseOrderMediaItem(this)"
                class="ml-[0.2rem] group w-8 h-8 flex items-center justify-center border border-red-500
                text-red-500 rounded-full hover:bg-red-100 transition"
                title="Remove">
                <svg xmlns="http://www.w3.org/2000/svg" class="w-4 h-4 transition-colors duration-200 group-hover:text-red-700"
                     fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
                    <path stroke-linecap="round" stroke-linejoin="round"
                          d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4
                             a1 1 0 00-1-1h-4a1 1 0 00-1 1v3m-4 0h14" />
                </svg>
            </button>
        </td>

    `;
    releaseOrderMediaItemstableBody.appendChild(row);
    toggleNoMediaItemsMessage();

    if (typeof calculateReleaseOrderTotals === 'function') {
        calculateReleaseOrderTotals();
    }
}

function removeReleaseOrderMediaItem(button) {
    let releaseOrderMediaItemstableBody = document.getElementById("releaseOrderMediaItemstableBody");
    if (releaseOrderMediaItemstableBody.rows.length > 0) {
        const row = button.closest('tr');
        row.remove();
        toggleNoMediaItemsMessage();
        calculateReleaseOrderTotals();
    }
}


function toggleNoMediaItemsMessage() {
    const releaseOrderMediaItemstableBody = document.getElementById("releaseOrderMediaItemstableBody");
    const noReleaseOrderMediaItemsMessage = document.getElementById("noReleaseOrderMediaItemsMessage");
    if (releaseOrderMediaItemstableBody.rows.length === 0) {
        noReleaseOrderMediaItemsMessage.classList.remove('hidden');
    } else {
        noReleaseOrderMediaItemsMessage.classList.add('hidden');
    }
}

