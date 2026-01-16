document.addEventListener("DOMContentLoaded", function(){
  const roleSelect = document.getElementById("role_id");
  const deptSelect = document.getElementById("department_id");

  function toggleDepartment(){
    const selectedText = roleSelect.options[roleSelect.selectedIndex].text.trim();
    if (selectedText === "Team Lead" || selectedText === "User"){
      deptSelect.disabled = false;
      deptSelect.classList.remove("opacity-50", "cursor-not-allowed");
      deptSelect.setAttribute("required", "required");
    } else {
      deptSelect.disabled = true;
      deptSelect.classList.add("opacity-50", "cursor-not-allowed");
      deptSelect.removeAttribute("required");
      deptSelect.selectedIndex = 0;
    }
  }

  roleSelect.addEventListener("change", toggleDepartment);
  toggleDepartment(); 
});
