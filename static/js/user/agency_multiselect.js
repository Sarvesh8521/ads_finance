$(document).ready(function () {
    if ($('#agency_ids').length) {
        $('#agency_ids').multiSelect({
            keepOrder: true,
            disableDoubleClick: true,
            selectableHeader: "<div class='custom-header px-2 py-1 font-semibold text-sm bg-gray-100 border-b'>Available Agencies</div>",
            selectionHeader: "<div class='custom-header px-2 py-1 font-semibold text-sm bg-gray-100 border-b'>Selected Agencies</div>",
            afterInit: function(ms){
                const $selectableContainer = ms.$selectableContainer;
                const $selectionContainer = ms.$selectionContainer;

                const $buttons = $(`
                    <div class="ms-arrow-buttons flex flex-col justify-center items-center space-y-2 mx-2">
                    <button type="button" id="btn-select" class="bg-green-500 text-white text-xs px-2 py-1 rounded hover:bg-green-600">→</button>
                    <button type="button" id="btn-deselect" class="bg-yellow-500 text-white text-xs px-2 py-1 rounded hover:bg-yellow-600">←</button>
                    <button type="button" id="select-all" class="bg-blue-500 text-white text-xs px-2 py-1 rounded hover:bg-blue-600">Choose All</button>
                    <button type="button" id="deselect-all" class="bg-red-500 text-white text-xs px-2 py-1 rounded hover:bg-red-600">Remove All</button>
                    </div>
                `);

                $selectableContainer.after($buttons);

                $('#btn-select').click(function () {
                    const selectedVals = $selectableContainer.find('select option:selected').map(function(){ return this.value; }).get();
                    $('#agency_ids').multiSelect('select', selectedVals);
                });

                $('#btn-deselect').click(function () {
                    const selectedVals = $selectionContainer.find('select option:selected').map(function(){ return this.value; }).get();
                    $('#agency_ids').multiSelect('deselect', selectedVals);
                });

                $('#select-all').click(function () {
                    $('#agency_ids').multiSelect('select_all');
                });

                $('#deselect-all').click(function () {
                    $('#agency_ids').multiSelect('deselect_all');
                });
            }
        });
    }
});
