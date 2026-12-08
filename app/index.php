<?php
session_start();
$isLoggedIn = !empty($_SESSION['username']);
require __DIR__ . '/catalog.php';
require __DIR__ . '/theme.php';
?>
<!DOCTYPE html>
<html lang="id">
<head>
  <?php render_brutal_head('DINAMIT FEST 2026'); ?>
</head>
<body class="min-h-screen pb-16">
  <?php render_brutal_header($isLoggedIn); ?>

  <main class="mx-auto w-full max-w-6xl px-4 pt-8 sm:px-6">
    <section class="brutal-box-lg mb-12 bg-white p-6 sm:p-10">
      <div>
        <span class="inline-block border-[3px] border-black bg-[#FF7AA2] px-3 py-1 font-mono-bold text-xs uppercase text-black">
          OFFICIAL FESTIVAL TICKETS
        </span>
        <h1 class="mt-4 text-4xl font-black uppercase tracking-tight text-black sm:text-6xl">
          DINAMIT FEST 2026
        </h1>
        <p class="mt-3 max-w-2xl text-base font-bold text-black">
          Loket resmi tiket konser dan jadwal penampilan band DINAMIT Fest 2026. Pilih tiket panggung di bawah atau masuk ke akun untuk melihat akses Anda.
        </p>
      </div>
    </section>

    <section aria-labelledby="lineup-heading">
      <div class="mb-6 flex flex-wrap items-center justify-between gap-3">
        <h2 id="lineup-heading" class="inline-block border-4 border-black bg-black px-4 py-2 text-xl font-black uppercase text-[#FFE500] sm:text-2xl">
          LINEUP &amp; TIKET KONSER 2026
        </h2>
        <span class="border-[3px] border-black bg-white px-3 py-1.5 font-mono-bold text-sm text-black">
          <?php echo count($festival_items); ?> PENAMPIL
        </span>
      </div>

      <div class="grid grid-cols-1 gap-8 sm:grid-cols-2 lg:grid-cols-3">
        <?php foreach ($festival_items as $item): ?>
          <article
            class="brutal-card flex flex-col justify-between p-5"
            style="background-color: <?php echo htmlspecialchars($item['accent']); ?>;"
          >
            <div>
              <div class="brutal-poster mb-5 overflow-hidden bg-white">
                <img
                  class="h-full w-full object-cover"
                  width="400"
                  height="400"
                  src="<?php echo htmlspecialchars($item['image']); ?>"
                  alt="<?php echo htmlspecialchars($item['name']); ?>"
                >
              </div>
              <span class="inline-block border-2 border-black bg-white px-2.5 py-1 font-mono-bold text-xs uppercase text-black">
                <?php echo htmlspecialchars($item['stage']); ?>
              </span>
              <h3 class="mt-3 text-xl font-black leading-tight text-black">
                <?php echo htmlspecialchars($item['name']); ?>
              </h3>
            </div>

            <div class="mt-5 flex flex-wrap items-center justify-between gap-3 border-t-[3px] border-black pt-4">
              <p class="border-[3px] border-black bg-[#FFE500] px-3 py-1.5 font-mono-bold text-lg text-black">
                <?php echo htmlspecialchars($item['price']); ?>
              </p>
              <a
                class="brutal-btn bg-white px-4 py-2 text-sm text-black"
                href="product.php?name=<?php echo urlencode($item['name']); ?>"
              >
                View details
              </a>
            </div>
          </article>
        <?php endforeach; ?>
      </div>
    </section>
  </main>
</body>
</html>
