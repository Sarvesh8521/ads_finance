function initSelect2WithFix() {
  const selects = document.querySelectorAll("select.select2");
  selects.forEach(select => {
    if (!select.classList.contains("select2-hidden-accessible")) {
      $(select).select2({
        theme: "default",
        width: 'style',
        dropdownAutoWidth: true,
        allowClear: true,
        placeholder: select.getAttribute("data-placeholder") || "Select an option"
      }).on('select2:select select2:unselect', function () {
        // Manually trigger native change for HTMX
        this.dispatchEvent(new Event('change', { bubbles: true }));
      });
    }
  });
}

document.addEventListener("DOMContentLoaded", initSelect2WithFix);
document.addEventListener("htmx:afterSwap", initSelect2WithFix);
