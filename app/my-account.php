<?php
session_start();

if (empty($_SESSION['username'])) {
    header('Location: login.php');
    exit;
}

$username = $_SESSION['username'];
$role = $_SESSION['role'] ?? 'user';
$flag = 'SIJA{sql1_4dm1n_l0g1n_byp4ss}';

require __DIR__ . '/theme.php';
?>
<!DOCTYPE html>
<html lang="id">
<head>
  <?php render_brutal_head('My account · DINAMIT FEST 2026'); ?>
</head>
<body class="min-h-screen pb-16">
  <?php render_brutal_header(true); ?>

  <main class="mx-auto w-full max-w-6xl px-4 pt-8 sm:px-6">
    <div class="brutal-box-lg max-w-3xl bg-white p-6 sm:p-10">
      <span class="inline-block border-[3px] border-black bg-[#38BDF8] px-3 py-1 font-mono-bold text-xs uppercase text-black">
        DINAMIT FEST 2026
      </span>
      <h1 class="mt-3 text-4xl font-black uppercase tracking-tight text-black">My Account</h1>
      <p class="mt-4 inline-block border-[3px] border-black bg-[#FFE500] px-4 py-2 font-mono-bold text-base text-black">
        Your username is: <?php echo htmlspecialchars($username); ?>
      </p>

      <div class="mt-8">
        <?php if ($role === 'admin'): ?>
          <div class="brutal-box bg-[#B91C1C] p-6 sm:p-8">
            <p class="inline-block border-2 border-black bg-[#FFE500] px-3 py-1 font-mono-bold text-xs uppercase text-black">
              ADMIN ACCESS · LAB RESULT
            </p>
            <p class="mt-4 font-mono-bold text-2xl text-[#FFE500] break-words sm:text-3xl">
              <?php echo htmlspecialchars($flag); ?>
            </p>
            <p class="mt-3 text-sm font-bold text-white">
              Flag berhasil ditemukan. Salin kode di atas dan kirimkan pada platform CTF.
            </p>
          </div>
        <?php else: ?>
          <div class="brutal-box bg-[#FF7AA2] p-6">
            <p class="text-lg font-black uppercase text-black">Update email</p>
            <p class="mt-2 text-base font-bold text-black">
              This account does not have access to the lab result.
            </p>
          </div>
        <?php endif; ?>
      </div>
    </div>
  </main>
</body>
</html>
