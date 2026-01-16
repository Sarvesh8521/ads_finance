$(document).ready(function () {
    if ($('#team_lead_ids').length) {
        $('#team_lead_ids').multiSelect({
            keepOrder: true,
            disableDoubleClick: true,
            selectableHeader: "<div class='custom-header px-2 py-1 font-semibold text-sm bg-gray-100 border-b'>Available Team Leads</div>",
            selectionHeader: "<div class='custom-header px-2 py-1 font-semibold text-sm bg-gray-100 border-b'>Selected Team Leads</div>",
            afterInit: function(ms){
                const $selectableContainer = ms.$selectableContainer;
                const $selectionContainer = ms.$selectionContainer;

                const $buttons = $(`
                    <div class="ms-arrow-buttons flex flex-col justify-center items-center space-y-2 mx-2">
                    <button type="button" id="btn-select-tl" class="bg-green-500 text-white text-xs px-2 py-1 rounded hover:bg-green-600">→</button>
                    <button type="button" id="btn-deselect-tl" class="bg-yellow-500 text-white text-xs px-2 py-1 rounded hover:bg-yellow-600">←</button>
                    <button type="button" id="select-all-tl" class="bg-blue-500 text-white text-xs px-2 py-1 rounded hover:bg-blue-600">Choose All</button>
                    <button type="button" id="deselect-all-tl" class="bg-red-500 text-white text-xs px-2 py-1 rounded hover:bg-red-600">Remove All</button>
                    </div>
                `);

                $selectableContainer.after($buttons);

                $('#btn-select-tl').click(function () {
                    const selectedVals = $selectableContainer.find('select option:selected').map(function(){ return this.value; }).get();
                    $('#team_lead_ids').multiSelect('select', selectedVals);
                });

                $('#btn-deselect-tl').click(function () {
                    const selectedVals = $selectionContainer.find('select option:selected').map(function(){ return this.value; }).get();
                    $('#team_lead_ids').multiSelect('deselect', selectedVals);
                });

                $('#select-all-tl').click(function () {
                    $('#team_lead_ids').multiSelect('select_all');
                });

                $('#deselect-all-tl').click(function () {
                    $('#team_lead_ids').multiSelect('deselect_all');
                });
            }
        });
    }
});
