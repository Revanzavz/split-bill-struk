const IKON = {
  salin: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" aria-hidden="true"><rect x="9" y="9" width="11" height="12" rx="1.5"/><path d="M15 9V4.5A1.5 1.5 0 0 0 13.5 3h-8A1.5 1.5 0 0 0 4 4.5v10A1.5 1.5 0 0 0 5.5 16H9"/></svg>',
  centang: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m5 12.5 4.5 4.5L19 7.5"/></svg>',
};

const rupiah = (n) => (n < 0 ? "-" : "") + "Rp" + Math.abs(n).toString().replace(/\B(?=(\d{3})+$)/g, ".");

// Semua teks pengguna masuk lewat textContent, tidak pernah lewat innerHTML.
function buat(tag, kelas, teks) {
  const el = document.createElement(tag);
  if (kelas) el.className = kelas;
  if (teks !== undefined) el.textContent = teks;
  return el;
}

async function salin(teks, akar) {
  try {
    await navigator.clipboard.writeText(teks);
    return true;
  } catch {
    // Dipakai saat aplikasi dibuka dari HP lewat http://, karena API di atas butuh https.
    const kotak = buat("textarea");
    kotak.value = teks;
    kotak.style.cssText = "position:fixed;opacity:0";
    akar.append(kotak);
    kotak.select();
    let berhasil = false;
    try { berhasil = document.execCommand("copy"); } catch { /* ditangani pemanggil */ }
    kotak.remove();
    return berhasil;
  }
}

function tombolSalin(kelas, tulisan, teks, akar, saatGagal) {
  const tombol = buat("button", kelas);
  tombol.type = "button";
  tombol.setAttribute("aria-live", "polite");
  const isi = (ikon, t) => { tombol.innerHTML = IKON[ikon]; tombol.append(buat("span", "", t)); };
  isi("salin", tulisan);
  let waktu;
  tombol.onclick = async () => {
    const berhasil = await salin(teks, akar);
    clearTimeout(waktu);
    tombol.classList.toggle("tersalin", berhasil);
    if (berhasil) isi("centang", "Tersalin");
    else { isi("salin", "Gagal menyalin"); saatGagal(teks); }
    waktu = setTimeout(() => { tombol.classList.remove("tersalin"); isi("salin", tulisan); }, 1800);
  };
  return tombol;
}

function hitungNaik(el, dari, ke) {
  const diam = matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (diam || dari === ke) { el.textContent = rupiah(ke); return; }
  const mulai = performance.now();
  const langkah = (kini) => {
    const t = Math.min((kini - mulai) / 450, 1);
    el.textContent = rupiah(Math.round(dari + (ke - dari) * (1 - (1 - t) ** 3)));
    if (t < 1) requestAnimationFrame(langkah);
  };
  el.textContent = rupiah(dari);
  requestAnimationFrame(langkah);
}

export default function ({ data, parentElement }) {
  const akar = parentElement.querySelector(".semua");
  const sidik = JSON.stringify(data);
  if (akar.dataset.sidik === sidik) return;
  const lama = akar.nilaiLama || {};
  akar.dataset.sidik = sidik;
  akar.replaceChildren();

  const cadangan = buat("div", "cadangan");
  const saatGagal = (teks) => {
    const kotak = buat("textarea");
    kotak.value = teks;
    kotak.readOnly = true;
    kotak.setAttribute("aria-label", "Teks tagihan, salin secara manual");
    cadangan.replaceChildren(kotak);
    kotak.focus();
    kotak.select();
  };

  const lembaran = buat("div", "lembaran");
  data.orang.forEach((o, i) => {
    const bayang = buat("div", "bayang" + (o.nama in lama ? "" : " baru"));
    bayang.style.setProperty("--urut", i);
    bayang.style.setProperty("--kertas", o.warna);
    const nota = buat("article", "nota");
    const bayar = buat("div", "bayar");
    hitungNaik(bayar, lama[o.nama] ?? o.bayar, o.bayar);
    const daftar = buat("ul");
    for (const [kiri, kanan, kelas] of o.baris) {
      const baris = buat("li", kelas);
      baris.append(buat("span", "", kiri), buat("span", "", kanan));
      daftar.append(baris);
    }
    nota.append(buat("div", "nama", o.nama), bayar, daftar);
    if (o.bayar > 0) nota.append(tombolSalin("kecil", "Salin", o.teks, akar, saatGagal));
    bayang.append(nota);
    lembaran.append(bayang);
  });

  const bawah = buat("div", "bawah");
  const jumlah = buat("div", "jumlah", "Total semua orang ");
  jumlah.append(buat("b", "", rupiah(data.total)));
  const wa = buat("a", "wa", "Kirim lewat WhatsApp");
  wa.href = "https://wa.me/?text=" + encodeURIComponent(data.teks);
  wa.target = "_blank";
  wa.rel = "noopener";
  bawah.append(jumlah, wa, tombolSalin("utama", "Salin semua", data.teks, akar, saatGagal), cadangan);
  akar.append(lembaran, bawah);
  akar.nilaiLama = Object.fromEntries(data.orang.map((o) => [o.nama, o.bayar]));
}
