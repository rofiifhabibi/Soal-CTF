<?php
function render_brutal_head(string $title): void {
    $safeTitle = htmlspecialchars($title, ENT_QUOTES, 'UTF-8');
    echo <<<HTML
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{$safeTitle}</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <style>
    :root {
      --bg-yellow: #FFE500;
      --bg-white: #FFFFFF;
      --bg-blue: #38BDF8;
      --bg-pink: #FF7AA2;
      --bg-brick: #B91C1C;
      --ink: #000000;
    }

    body {
      background-color: var(--bg-yellow);
      color: var(--ink);
      font-family: "Arial Black", "Segoe UI", system-ui, -apple-system, sans-serif;
      overflow-x: clip;
    }

    .font-mono-bold {
      font-family: ui-monospace, Consolas, "Courier New", monospace;
      font-weight: 800;
    }

    .brutal-box {
      border: 4px solid #000000;
      box-shadow: 6px 6px 0px 0px #000000;
    }

    .brutal-box-lg {
      border: 4px solid #000000;
      box-shadow: 8px 8px 0px 0px #000000;
    }

    .brutal-card {
      border: 4px solid #000000;
      box-shadow: 6px 6px 0px 0px #000000;
      transition: transform 0.1s ease, box-shadow 0.1s ease;
    }

    .brutal-card:hover {
      transform: translate(6px, 6px);
      box-shadow: 0px 0px 0px 0px #000000;
    }

    .brutal-poster {
      border: 4px solid #000000;
      box-shadow: 4px 4px 0px 0px #000000;
      width: 100%;
      aspect-ratio: 1 / 1;
      overflow: hidden;
      background-color: #FFFFFF;
    }

    .brutal-poster img {
      display: block;
      width: 100%;
      height: 100%;
      max-width: 100%;
      max-height: 100%;
      object-fit: cover;
      object-position: center;
    }

    .brutal-btn {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      min-height: 44px;
      border: 3px solid #000000;
      box-shadow: 4px 4px 0px 0px #000000;
      font-weight: 900;
      text-transform: uppercase;
      transition: transform 0.08s ease, box-shadow 0.08s ease;
      cursor: pointer;
    }

    .brutal-btn:hover {
      transform: translate(4px, 4px);
      box-shadow: 0px 0px 0px 0px #000000;
    }

    .brutal-btn:active {
      transform: translate(4px, 4px);
      box-shadow: 0px 0px 0px 0px #000000;
    }

    .brutal-input {
      border: 4px solid #000000;
      box-shadow: 4px 4px 0px 0px #000000;
      background-color: #FFFFFF;
      color: #000000;
      font-family: ui-monospace, Consolas, "Courier New", monospace;
      font-weight: 700;
    }

    .brutal-input:focus-visible,
    a:focus-visible,
    button:focus-visible {
      outline: 4px solid #000000;
      outline-offset: 3px;
    }

    @media (prefers-reduced-motion: reduce) {
      .brutal-card,
      .brutal-btn {
        transition: none !important;
      }
      .brutal-card:hover,
      .brutal-btn:hover {
        transform: none;
        box-shadow: 6px 6px 0px 0px #000000;
      }
    }
  </style>
HTML;
}

function render_brutal_header(bool $isLoggedIn): void {
    echo '<header class="mx-auto mt-6 w-full max-w-6xl px-4 sm:px-6">';
    echo '  <div class="brutal-box flex flex-wrap items-center justify-between gap-4 bg-white px-5 py-4">';
    echo '    <a href="index.php" class="inline-flex min-h-[44px] items-center bg-[#000000] px-4 py-2 text-base font-black uppercase tracking-wider text-[#FFE500] hover:bg-[#38BDF8] hover:text-[#000000]">DINAMIT FEST 2026</a>';
    echo '    <nav class="flex flex-wrap items-center gap-3" aria-label="Primary">';
    echo '      <a href="index.php" class="brutal-btn bg-[#FFFFFF] px-4 py-2 text-sm text-[#000000]">Home</a>';
    if ($isLoggedIn) {
        echo '      <a href="my-account.php" class="brutal-btn bg-[#38BDF8] px-4 py-2 text-sm text-[#000000]">My account</a>';
        echo '      <a href="logout.php" class="brutal-btn bg-[#FF7AA2] px-4 py-2 text-sm text-[#000000]">Log out</a>';
    } else {
        echo '      <a href="login.php" class="brutal-btn bg-[#38BDF8] px-4 py-2 text-sm text-[#000000]">LOGIN</a>';
    }
    echo '    </nav>';
    echo '  </div>';
    echo '</header>';
}
