// Auto-dismiss flash messages after 4 seconds
document.querySelectorAll(".flash").forEach(function (el) {
  setTimeout(function () {
    el.style.transition = "opacity .5s";
    el.style.opacity = "0";
    setTimeout(function () { el.remove(); }, 500);
  }, 4000);
});

// Confirm before leaving a cart quantity at 0 (removes the item)
document.querySelectorAll("input.qty").forEach(function (input) {
  input.form.addEventListener("submit", function (e) {
    if (parseInt(input.value, 10) === 0 && !confirm("Remove this item from your cart?")) {
      e.preventDefault();
    }
  });
});
