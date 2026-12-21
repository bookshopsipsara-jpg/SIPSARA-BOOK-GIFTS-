
/* =====================================
   SIPSARA BOOK SHOP
   Website JavaScript
   Powered by Sachintha Bandara
===================================== */

// MOBILE NAVIGATION
const menuBtn = document.getElementById("menuBtn");
const nav = document.getElementById("nav");

if (menuBtn && nav) {
  menuBtn.addEventListener("click", () => {
    nav.classList.toggle("open");

    const isOpen = nav.classList.contains("open");
    menuBtn.setAttribute("aria-expanded", String(isOpen));
  });

  nav.querySelectorAll("a").forEach(link => {
    link.addEventListener("click", () => {
      nav.classList.remove("open");
      menuBtn.setAttribute("aria-expanded", "false");
    });
  });
}

// AUTOMATIC CURRENT YEAR
const year = document.getElementById("year");

if (year) {
  year.textContent = new Date().getFullYear();
}

// SAFE HTML DISPLAY
function escapeHTML(value) {
  return String(value ?? "").replace(/[&<>"']/g, character => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#039;"
  })[character]);
}

// LOAD AI DAILY POSTS
async function loadPosts() {
  const postsContainer = document.getElementById("posts");

  if (!postsContainer) return;

  try {
    const response = await fetch("posts.json?t=" + Date.now());

    if (!response.ok) {
      throw new Error("Unable to load posts");
    }

    const posts = await response.json();

    if (!Array.isArray(posts) || posts.length === 0) {
      postsContainer.innerHTML = `
        <article class="card">
          <h3>✨ අලුත් Updates ළඟදීම!</h3>
          <p>SIPSARA වෙතින් අලුත්ම පුවත් බලාපොරොත්තු වන්න.</p>
        </article>
      `;
      return;
    }

    postsContainer.innerHTML = posts.map(post => `
      <article class="card">
        <h3>${escapeHTML(post.title)}</h3>
        <p>${escapeHTML(post.content)}</p>
        <small>📅 ${escapeHTML(post.date)}</small>
      </article>
    `).join("");

  } catch (error) {
    console.error("AI Posts Error:", error);

    postsContainer.innerHTML = `
      <article class="card">
        <h3>Updates ළඟදීම!</h3>
        <p>නැවත උත්සාහ කරන්න.</p>
      </article>
    `;
  }
}

// START WEBSITE
loadPosts();

