```{=html}
<div class="past-confs">
<ul id="upcoming"><li data-end="2026-12-17"><a href="https://www.daset.org/daset2026/" target="_blank" rel="noopener"><strong>DaSET 2026: The 5th International Conference on Data Science and Emerging Technologies</strong></a><br><span class="pc-meta">December 16–17, 2026 · Kuala Lumpur, Malaysia</span></li><li data-end="2026-12-18"><a href="https://www3.stat.sinica.edu.tw/swt2026/" target="_blank" rel="noopener"><strong>Statistics Week Taiwan 2026</strong></a><br><span class="pc-meta">December 14–18, 2026 · Taipei and Taichung, Taiwan</span></li></ul>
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
