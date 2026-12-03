/* Nuru project showcase: the "Try the score" buttons, the repository links and the loan amount tester.
   No external scripts, no build step. */

/* The live app's address. Leave empty and "Try the score" scrolls to the amount tester on this page. */
var APP_URL = "";

/* The GitHub repository, for example "https://github.com/<user>/<repo>" (no trailing slash). PLACEHOLDER: while it
   is empty, the footer's repository links stay href="#" unless the page is opened from a copy of the repository. */
var REPO_URL = "";
var REPO_BRANCH = "main";

(function () {
  "use strict";
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* "Try the score": the live app if APP_URL is set, otherwise the amount tester below */
  var tries = document.querySelectorAll(".js-try");
  for (var i = 0; i < tries.length; i++) {
    if (APP_URL) {
      tries[i].href = APP_URL;
      tries[i].rel = "noopener";
    } else {
      tries[i].addEventListener("click", function (e) {
        var target = document.getElementById("calculator");
        if (!target) { return; }
        e.preventDefault();
        target.scrollIntoView({ behavior: reduce ? "auto" : "smooth", block: "start" });
        var slider = document.getElementById("amount");
        if (slider) { slider.focus({ preventScroll: true }); }
      });
    }
  }

  /* Repository links: GitHub when REPO_URL is set; the local files when the page is opened from the repository
     (site/index.html, so the docs are one folder up); otherwise they stay placeholders. */
  var repoLinks = document.querySelectorAll("[data-repo-path]");
  for (var j = 0; j < repoLinks.length; j++) {
    var path = repoLinks[j].getAttribute("data-repo-path");
    if (REPO_URL) {
      repoLinks[j].href = REPO_URL + "/blob/" + REPO_BRANCH + "/" + path;
    } else if (window.location.protocol === "file:") {
      repoLinks[j].href = "../" + path;
    } else {
      repoLinks[j].title = "Repository link not set yet";
    }
  }

  /* Loan amount tester: the app's bands (src/predict.py, docs/scoring_function.md) for the documented sample vendor.
     Comfortable when the amount is at most 5.79% of monthly income, stretched up to 41.08%, heavy above. */
  var INCOME = 206300;           /* sample vendor's average monthly customer income, KES (about) */
  var COMFORTABLE = 0.0579, STRETCHED = 0.4108;
  var LIMIT = 29600;             /* that vendor's estimated limit, KES */
  var slider = document.getElementById("amount");
  if (!slider) { return; }
  var out = document.getElementById("amountOut"), band = document.getElementById("band"), pct = document.getElementById("pct");
  var oimg = document.getElementById("oimg"), ohead = document.getElementById("ohead"), otext = document.getElementById("otext");
  var min = parseFloat(slider.min), max = parseFloat(slider.max);

  function at(amount) { return Math.max(0, Math.min(100, (amount - min) / (max - min) * 100)); }
  var c = at(COMFORTABLE * INCOME), s = at(STRETCHED * INCOME);
  document.getElementById("z1").style.width = c + "%";
  document.getElementById("z2").style.width = (s - c) + "%";
  document.getElementById("z3").style.width = (100 - s) + "%";

  function money(v) { return "KES " + Math.round(v).toLocaleString("en-US"); }
  function run() {
    var amount = parseFloat(slider.value), share = amount / INCOME;
    var name = share <= COMFORTABLE ? "comfortable" : share <= STRETCHED ? "stretched" : "heavy";
    out.textContent = money(amount);
    band.textContent = name.charAt(0).toUpperCase() + name.slice(1);
    band.setAttribute("data-band", name);
    pct.textContent = (share * 100).toFixed(1) + "%";
    slider.setAttribute("aria-valuetext", money(amount) + ", " + name);
    var ok = amount <= LIMIT;
    oimg.src = ok ? "assets/decision-approved.webp" : "assets/decision-declined.webp";
    oimg.alt = ok ? "A vendor celebrating at her stall: within the limit"
                  : "A vendor tending a seedling: above the limit, try a smaller amount";
    ohead.textContent = ok ? "Within the estimated limit" : "Above the estimated limit";
    otext.textContent = ok ? "Apply would send this request to the lender, who makes the final decision."
                           : "Apply would refuse it and say the most this vendor can apply for: " + money(LIMIT) + ".";
  }
  slider.addEventListener("input", run);
  run();
})();
