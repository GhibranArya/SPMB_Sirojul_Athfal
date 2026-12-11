<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Schema;

/**
 * Revisi Des 2026:
 * - Bukti pembayaran: jenis berkas baru `bukti_bayar` (wajib, semua jenjang). Biaya dibayar saat mendaftar.
 * - Rekening tujuan pembayaran di profil_yayasan (diisi admin di Profil & Kontak). Isi awal = DATA CONTOH, ganti sebelum dipakai.
 * - Jadwal seleksi per gelombang: tanggal mulai, tanggal selesai (opsional), dan keterangan (jam, tempat, yang dibawa).
 */
return new class extends Migration
{
    public function up(): void
    {
        $now = now();

        DB::table('jenis_berkas')->updateOrInsert(['kode' => 'bukti_bayar'], [
            'nama' => 'Bukti Pembayaran', 'icon' => 'fa-receipt', 'urutan' => 6, 'wajib' => true, 'is_aktif' => true,
            'jenjang' => null, 'updated_at' => $now, 'created_at' => $now,
        ]);

        Schema::table('profil_yayasan', function (Blueprint $t) {
            $t->string('bank_nama', 60)->nullable();
            $t->string('bank_rekening', 30)->nullable();
            $t->string('bank_atas_nama', 100)->nullable();
        });
        DB::table('profil_yayasan')->whereNull('bank_rekening')->update([
            'bank_nama' => 'BSI', 'bank_rekening' => '1234567890', 'bank_atas_nama' => 'Yayasan Sirojul Athfal', // contoh
        ]);

        Schema::table('gelombang', function (Blueprint $t) {
            $t->date('tgl_seleksi_mulai')->nullable()->after('tgl_tutup');
            $t->date('tgl_seleksi_selesai')->nullable()->after('tgl_seleksi_mulai');
            $t->string('keterangan_seleksi', 500)->nullable()->after('tgl_seleksi_selesai');
        });
    }

    public function down(): void
    {
        Schema::table('gelombang', fn (Blueprint $t) => $t->dropColumn(['tgl_seleksi_mulai', 'tgl_seleksi_selesai', 'keterangan_seleksi']));
        Schema::table('profil_yayasan', fn (Blueprint $t) => $t->dropColumn(['bank_nama', 'bank_rekening', 'bank_atas_nama']));
        DB::table('jenis_berkas')->where('kode', 'bukti_bayar')->update(['is_aktif' => false]); // berkas yang sudah diunggah tetap ada
    }
};
