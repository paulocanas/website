```{=html}
<div class="past-confs">
<ul id="upcoming"><li data-end="2027-07-15"><a href="https://www.isi-next.org/conferences/isi-wsc2027/" target="_blank" rel="noopener"><strong>ISI WSC 2027: World Statistics Congress of the International Statistical Institute</strong></a><br><span class="pc-meta">July 11–15, 2027 · Lusaka, Zambia</span></li></ul>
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
