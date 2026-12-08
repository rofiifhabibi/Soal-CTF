<?php
session_start();

if (!empty($_SESSION['username'])) {
    header('Location: my-account.php');
    exit;
}

$conn = new mysqli("sqli-db", "root", getenv("DB_PASS") ?: "ganti-juga-ini", "ctf");
if ($conn->connect_error) {
    die("DB Error");
}

$error = "";

if ($_SERVER["REQUEST_METHOD"] === "POST") {
    $u = $_POST["username"] ?? "";
    $p = $_POST["password"] ?? "";

    // Intentionally vulnerable for the lab.
    $sql = "SELECT id, username, role FROM users WHERE username='$u' AND password='$p'";
    $res = $conn->query($sql);

    if ($res && $res->num_rows > 0) {
        $row = $res->fetch_assoc();
        $_SESSION['username'] = $row['username'];
        $_SESSION['role'] = $row['role'];
        header('Location: my-account.php');
        exit;
    } else {
        $error = "Invalid username or password.";
    }
}

require __DIR__ . '/theme.php';
?>
<!DOCTYPE html>
<html lang="id">
<head>
  <?php render_brutal_head('Login · DINAMIT FEST 2026'); ?>
</head>
<body class="min-h-screen pb-16">
  <?php render_brutal_header(false); ?>

  <main class="mx-auto w-full max-w-6xl px-4 pt-8 sm:px-6">
    <div class="max-w-2xl">
      <div class="mb-6">
        <span class="inline-block border-[3px] border-black bg-[#FF7AA2] px-3 py-1 font-mono-bold text-xs uppercase text-black">
          DINAMIT FEST 2026
        </span>
        <h1 class="mt-3 text-4xl font-black uppercase tracking-tight text-black sm:text-5xl">
          Login Akun
        </h1>
      </div>

      <div class="brutal-box-lg bg-[#38BDF8] p-6 sm:p-10">
        <form method="POST" action="login.php" autocomplete="off" class="space-y-6">
          <div>
            <label for="username" class="mb-2 block text-base font-black uppercase text-black">
              Username
            </label>
            <input
              id="username"
              name="username"
              type="text"
              required
              class="brutal-input h-12 w-full max-w-[440px] px-4 text-base"
            >
          </div>

          <div>
            <label for="password" class="mb-2 block text-base font-black uppercase text-black">
              Password
            </label>
            <input
              id="password"
              name="password"
              type="password"
              required
              class="brutal-input h-12 w-full max-w-[440px] px-4 text-base"
            >
          </div>

          <div class="pt-2">
            <button type="submit" class="brutal-btn bg-[#FFE500] px-8 py-3 text-lg text-black">
              Log in
            </button>
          </div>
        </form>

        <?php if ($error): ?>
          <div role="status" aria-live="polite" class="brutal-box mt-6 bg-[#B91C1C] px-4 py-3 text-base font-black text-white">
            <?php echo htmlspecialchars($error); ?>
          </div>
        <?php endif; ?>
      </div>
    </div>
  </main>
</body>
</html>
