```{=html}
<div class="past-confs">
<ul id="upcoming"></ul>
<p class="small-note" id="upcoming-none" hidden>New conferences will be listed here soon.</p>
</div>
<script>
document.addEventListener("DOMContentLoaded", () => {
  const today = new Date().toISOString().slice(0, 10);
  let shown = 0;
  document.querySelectorAll("#upcoming li").forEach((li) => {
    li.hidden = (li.dataset.end || "9999") < today;
    if (!li.hidden) shown++;
  });
  document.getElementById("upcoming-none").hidden = shown > 0;
});
</script>
```
