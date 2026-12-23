```{=html}
<div class="past-confs">
<ul id="upcoming"><li data-end="2027-06-03"><a href="https://emr2027.fmi.uni-sofia.bg/Home.html" target="_blank" rel="noopener"><strong>EMR 2027: 13th International Conference of the International Biometric Society&#x27;s Eastern Mediterranean Region</strong></a><br><span class="pc-meta">May 30–June 3, 2027 · Sofia, Bulgaria</span></li><li data-end="2027-06-04"><a href="https://congresoestadistica.sce.org.co/v-congreso/" target="_blank" rel="noopener"><strong>V Congreso Colombiano de Estadística</strong></a><br><span class="pc-meta">May 31–June 4, 2027 · Cali, Colombia · Keynote speaker</span></li><li data-end="2027-07-15"><a href="https://www.isi-next.org/conferences/isi-wsc2027/" target="_blank" rel="noopener"><strong>ISI WSC 2027: World Statistics Congress of the International Statistical Institute</strong></a><br><span class="pc-meta">July 11–15, 2027 · Lusaka, Zambia</span></li></ul>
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
