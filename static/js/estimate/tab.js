function addContainerRows(tabName){
    if(tabName == 'media'){
        addMediaRows();
        console.log("pp");
    }else if(tabName == 'retainer'){
        addRetainerRows();
    }else if(tabName == 'one_time'){
        addOneTimeRows();
    }
}




function setTabColor(tabName, color) {
    const tabBtn = document.querySelector(`.tab-button[data-tab="${tabName}"]`);
    const rowItemsCountSpan = document.getElementById(`${tabName}_row_items_count_span`);

    if (tabBtn) {
        // Remove all previous classes
        tabBtn.classList.remove(
            'tab-active',
            'bg-blue-100', 'border-blue-600', 'text-blue-700',
            'bg-yellow-100', 'border-yellow-600', 'text-yellow-700',
            'hover:bg-blue-200', 'hover:text-blue-600',
            'hover:bg-yellow-200', 'hover:text-yellow-600',
            'font-semibold', 'shadow-sm'
        );

        // Add new active and hover styles
        tabBtn.classList.add(
            'tab-active',
            `bg-${color}-100`,
            `border-${color}-600`,
            `text-${color}-700`,
            `hover:bg-${color}-200`,
            `hover:text-${color}-600`,
            'font-semibold',
            'shadow-sm'
        );

        // Adjust count span color
        rowItemsCountSpan.classList.remove('text-yellow-600', 'text-blue-600');
        rowItemsCountSpan.classList.add(`text-${color}-600`);
    }
}

function switchTab(tabName, reset = true){
    const lastSelectedValue = $('#business_estimate_item_type').val();
    if ((tabName === lastSelectedValue) && reset) return;
    $('#business_estimate_item_type').val(tabName);
    showEmptyTab(tabName);
}


function showTab(tabName) {
    const allTabs = ['media', 'retainer', 'one_time'];
//    const reordeyellowTabs = [tabName, ...allTabs.filter(t => t !== tabName)];
    const reordeyellowTabs = allTabs;
    const tabTitles = {
        media: 'Media',
        retainer: 'Retainer',
        one_time: 'One Time'
    };

    const tabContainer = document.getElementById('business-type-tabs');
    tabContainer.innerHTML = ''; // Clear current buttons

    reordeyellowTabs.forEach((tab, index) => {
        const color = tab == tabName ? 'blue' : 'yellow';
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.dataset.tab = tab;
        btn.className = 'tab-button w-full px-4 py-2 rounded-t-lg relative border';
        btn.setAttribute('onclick', `showEmptyTab('${tab}')`);

        const titleSpan = document.createElement('span');
        titleSpan.className = 'text';
        titleSpan.textContent = tabTitles[tab];

        const countSpan = document.createElement('span');
        countSpan.id = `${tab}_row_items_count_span`;
        countSpan.className = 'row-count block text-xs font-medium mt-1';
        countSpan.textContent = '-';

        btn.appendChild(titleSpan);
        btn.appendChild(countSpan);
        tabContainer.appendChild(btn);

        setTabColor(tab, color);
    });

    // Show the selected tab content
    $('.estimate-tab:not(.hidden)').addClass('hidden');
    $(`#${tabName}_container`).removeClass('hidden');
}


function showEmptyTab(tabName){
    showTab(tabName);
    addContainerRows(tabName);

    // Clear data for hidden tabs
    $('.estimate-tab.hidden .estimate-tab-table table tbody').empty();
    allTabs.forEach((item) => {
        if (item !== tabName) {
            document.getElementById(`${item}_row_items_count_span`).textContent = '';
        }else{
            const addEstimateItemMessage = document.getElementById(`addEstimateItemMessage`);
            if(addEstimateItemMessage){
                if(tabName == 'one_time'){
                    addEstimateItemMessage.textContent = `Add One-Time Items`;
                }else if(tabName == 'media'){
                    addEstimateItemMessage.textContent = `Add Media Items`;
                }else if(tabName == 'retainer'){
                    addEstimateItemMessage.textContent = `Add Retainer Items`;
                }
            }


        }
    });
}


$(document).ready(function () {
    $('#business_estimate_item_type').on('change', function () {
        const selectedValue = $(this).val();
        console.log(selectedValue);
        showEmptyTab(selectedValue);
        retainerGrossTotal = calculateRetainerGrossTotal();
        if(selectedValue == 'media'){
            agencyFeeSpanBox.style.display = 'flex';
        }else{
            agencyFeeSpanBox.style.display = 'none';
        }
        const {mediaEstimateTotal, mediaAgencyFeeTotal} = calculateMediaGrossTotal();
        oneTimeGrossTotal = calculateOneTimeGrossTotal();
        calculateGrandTotals(mediaEstimateTotal, mediaAgencyFeeTotal, retainerGrossTotal, oneTimeGrossTotal);
    });
});


function updateTabItemCounts(tableBody){
    if(tableBody.rows.length == 1){
        return `${tableBody.rows.length} item`;
    }else{
        return `${tableBody.rows.length} items`;
    }
}