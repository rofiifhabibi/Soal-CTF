<?php
session_start();
$isLoggedIn = !empty($_SESSION['username']);
$name = $_GET['name'] ?? 'Tiket Festival';
require __DIR__ . '/catalog.php';
require __DIR__ . '/theme.php';

$selected = null;
foreach ($festival_items as $item) {
    if ($item['name'] === $name) {
        $selected = $item;
        break;
    }
}
?>
<!DOCTYPE html>
<html lang="id">
<head>
  <?php render_brutal_head($name . ' · DINAMIT FEST 2026'); ?>
</head>
<body class="min-h-screen pb-16">
  <?php render_brutal_header($isLoggedIn); ?>

  <main class="mx-auto w-full max-w-6xl px-4 pt-8 sm:px-6">
    <?php if ($selected): ?>
      <div class="brutal-box-lg grid max-w-4xl grid-cols-1 gap-8 bg-white p-6 sm:p-8 md:grid-cols-[320px_1fr]">
        <div class="brutal-poster mx-auto max-w-[320px] overflow-hidden bg-white">
          <img
            class="h-full w-full object-cover"
            width="320"
            height="320"
            src="<?php echo htmlspecialchars($selected['image']); ?>"
            alt="<?php echo htmlspecialchars($selected['name']); ?>"
          >
        </div>
        <div class="flex flex-col justify-between gap-6">
          <div>
            <span class="inline-block border-[3px] border-black bg-[#FF7AA2] px-3 py-1 font-mono-bold text-xs uppercase text-black">
              DINAMIT FEST 2026
            </span>
            <h1 class="mt-3 text-3xl font-black uppercase leading-tight text-black">
              <?php echo htmlspecialchars($selected['name']); ?>
            </h1>
            <p class="mt-3 inline-block border-2 border-black bg-[#38BDF8] px-3 py-1 font-mono-bold text-sm text-black">
              <?php echo htmlspecialchars($selected['stage']); ?>
            </p>
            <p class="mt-4 inline-block border-[3px] border-black bg-[#FFE500] px-4 py-2 font-mono-bold text-2xl text-black">
              <?php echo htmlspecialchars($selected['price']); ?>
            </p>
            <p class="mt-5 text-base font-bold leading-relaxed text-black">
              <?php echo htmlspecialchars($selected['description']); ?>
            </p>
          </div>
          <div>
            <a class="brutal-btn bg-[#38BDF8] px-5 py-2.5 text-sm text-black" href="index.php">
              Back to home
            </a>
          </div>
        </div>
      </div>
    <?php else: ?>
      <div class="brutal-box-lg max-w-2xl bg-white p-6 sm:p-8">
        <span class="inline-block border-[3px] border-black bg-[#FF7AA2] px-3 py-1 font-mono-bold text-xs uppercase text-black">
          DINAMIT FEST 2026
        </span>
        <h1 class="mt-3 text-3xl font-black uppercase text-black">
          <?php echo htmlspecialchars($name); ?>
        </h1>
        <p class="mt-4 text-base font-bold text-black">
          Detail tiket festival untuk item ini belum tersedia.
        </p>
        <a class="brutal-btn mt-6 bg-[#38BDF8] px-5 py-2.5 text-sm text-black" href="index.php">
          Back to home
        </a>
      </div>
    <?php endif; ?>
  </main>
</body>
</html>
