<?php

namespace Tests\Feature;

use App\Models\Gelombang;
use App\Models\JenisBerkas;
use App\Models\Jenjang;
use App\Models\Pendaftaran;
use App\Models\ProfilYayasan;
use App\Models\User;
use Illuminate\Foundation\Testing\DatabaseTransactions;
use Illuminate\Http\UploadedFile;
use Illuminate\Support\Facades\Storage;
use Tests\TestCase;

/** Revisi Des 2026: upload bukti pembayaran saat mendaftar dan jadwal seleksi per gelombang. */
class BuktiBayarSeleksiTest extends TestCase
{
    use DatabaseTransactions;

    private Gelombang $gel;

    protected function setUp(): void
    {
        parent::setUp();

        Gelombang::query()->update(['is_aktif' => false]);
        $this->gel = Gelombang::create([
            'nama' => 'Gelombang Uji Bayar', 'tahun_ajaran' => '2090/2091', 'tgl_buka' => today()->subDay(), 'tgl_tutup' => today()->addDays(10),
            'tgl_pengumuman' => today()->addDays(20), 'is_aktif' => true,
        ]);
        $mi = Jenjang::where('kode', 'MI')->firstOrFail();
        $this->gel->biaya()->create(['jenjang_id' => $mi->id, 'nama' => 'Formulir Uji', 'nominal' => 100000, 'urutan' => 1]);
        $this->gel->biaya()->create(['jenjang_id' => $mi->id, 'nama' => 'Baju Uji', 'nominal' => 150000, 'urutan' => 2]);
        $this->gel->biaya()->create(['jenjang_id' => $mi->id, 'nama' => 'SPP Uji', 'nominal' => null, 'urutan' => 3]);
    }

    private function waliTerkirim(string $jenjang = 'MI', string $nik = '3277010101190009'): User
    {
        $u = User::create(['name' => 'Wali Bayar', 'email' => 'bayar'.random_int(1000, 9999).'@uji.test', 'phone' => '0818'.random_int(10000000, 99999999), 'password' => 'rahasia123']);
        $u->forceFill(['role' => 'pendaftar'])->save();
        $this->actingAs($u)->post('/pendaftar/form-data', ['aksi' => 'kirim', 'jenjang' => $jenjang, 'nama' => 'Anak Bayar', 'nik' => $nik, 'jk' => 'L',
            'tempat_lahir' => 'Bogor', 'tgl_lahir' => '2019-01-01', 'alamat' => 'Bogor', 'ayah' => 'Ayah', 'ibu' => 'Ibu', 'hp' => '081200002222', 'setuju' => 1,
        ])->assertSessionHasNoErrors();

        return $u;
    }

    private function unggah(User $u, string $kode)
    {
        $jenis = JenisBerkas::where('kode', $kode)->firstOrFail();

        return $this->actingAs($u)->post('/pendaftar/upload-berkas/'.$jenis->id, ['berkas' => UploadedFile::fake()->create($kode.'.pdf', 100, 'application/pdf')]);
    }

    public function test_halaman_upload_menampilkan_bukti_bayar_total_dan_rekening(): void
    {
        ProfilYayasan::first()->update(['bank_nama' => 'Bank Uji', 'bank_rekening' => '9988776655', 'bank_atas_nama' => 'Yayasan Uji']);
        $u = $this->waliTerkirim();

        $this->actingAs($u)->get('/pendaftar/upload-berkas')->assertOk()
            ->assertSee('Bukti Pembayaran')
            ->assertSee('Rp. 250.000,-')               // 100.000 + 150.000, baris Gratis tidak dihitung
            ->assertSee('Bank Uji 9988776655')->assertSee('a.n. Yayasan Uji')
            ->assertSeeInOrder(['KTP Ibu', 'Total biaya pendaftaran', 'Bukti Pembayaran']);
    }

    public function test_status_menunggu_baru_setelah_bukti_bayar_diunggah(): void
    {
        Storage::fake();
        $u = $this->waliTerkirim();

        foreach (['kk', 'akta', 'ktp_ayah', 'ktp_ibu'] as $kode) {
            $this->unggah($u, $kode)->assertSessionHasNoErrors();
        }
        $p = Pendaftaran::where('user_id', $u->id)->first();
        $this->assertSame('draft', $p->status, 'berkas lengkap tapi belum bayar: masih draft');
        $this->assertSame(1, $p->berkasWajibKurang());

        $this->unggah($u, 'bukti_bayar')->assertSessionHasNoErrors();
        $this->assertSame('menunggu', $p->fresh()->status);

        $admin = User::where('role', 'admin')->firstOrFail();
        $this->actingAs($admin)->get('/admin/pendaftar?gelombang='.$this->gel->id)->assertOk()->assertSee('5/5')->assertSee('Bukti Pembayaran');
    }

    public function test_berkas_jenjang_lain_tidak_bisa_diunggah(): void
    {
        Storage::fake();
        $u = $this->waliTerkirim();

        $this->unggah($u, 'ijazah')->assertSessionHas('error');   // Ijazah/SKL hanya untuk SMP
        $this->assertSame(0, Pendaftaran::where('user_id', $u->id)->first()->berkas()->count());
    }

    public function test_admin_mengisi_jadwal_seleksi_dan_pendaftar_melihatnya(): void
    {
        $admin = User::where('role', 'admin')->firstOrFail();
        $mulai = today()->addDays(12);
        $isian = [
            'nama' => $this->gel->nama, 'tahun_ajaran' => '2090/2091',
            'tgl_buka' => $this->gel->tgl_buka->toDateString(), 'tgl_tutup' => $this->gel->tgl_tutup->toDateString(),
            'tgl_pengumuman' => $this->gel->tgl_pengumuman->toDateString(),
            'kuota' => ['MI' => 10, 'SMP' => 10], 'is_aktif' => 1,
        ];

        // seleksi setelah pengumuman ditolak
        $this->actingAs($admin)->put('/admin/gelombang/'.$this->gel->id, $isian + ['tgl_seleksi_mulai' => today()->addDays(25)->toDateString()])
            ->assertSessionHasErrors('tgl_seleksi_mulai');
        // selesai sebelum mulai ditolak
        $this->actingAs($admin)->put('/admin/gelombang/'.$this->gel->id, $isian + [
            'tgl_seleksi_mulai' => $mulai->toDateString(), 'tgl_seleksi_selesai' => today()->addDays(11)->toDateString(),
        ])->assertSessionHasErrors('tgl_seleksi_selesai');

        $this->actingAs($admin)->put('/admin/gelombang/'.$this->gel->id, $isian + [
            'tgl_seleksi_mulai' => $mulai->toDateString(), 'tgl_seleksi_selesai' => $mulai->toDateString(),
            'keterangan_seleksi' => 'Pukul 08.00 di aula, bawa alat tulis',
        ])->assertSessionHasNoErrors();

        $g = $this->gel->fresh();
        $this->assertTrue($g->tgl_seleksi_mulai->isSameDay($mulai));
        $tanggal = $mulai->copy()->locale('id')->translatedFormat('j M Y');
        $this->assertSame($tanggal, $g->jadwalSeleksi(), 'mulai = selesai tampil satu tanggal');

        $u = $this->waliTerkirim();
        $this->actingAs($u)->get('/pendaftar/dashboard')->assertOk()
            ->assertSee('Seleksi')->assertSee($tanggal)->assertSee('Pukul 08.00 di aula, bawa alat tulis');
        $this->get('/')->assertOk()->assertSee($mulai->copy()->locale('id')->translatedFormat('j F Y'));
    }

    public function test_jadwal_seleksi_menyusul_bila_belum_diisi(): void
    {
        $this->assertSame('Menyusul', $this->gel->jadwalSeleksi());

        $this->gel->update(['tgl_seleksi_mulai' => today()->addDays(11), 'tgl_seleksi_selesai' => today()->addDays(12)]);
        $this->assertStringContainsString(' – ', $this->gel->fresh()->jadwalSeleksi());
    }

    public function test_admin_menyimpan_rekening_pembayaran(): void
    {
        $admin = User::where('role', 'admin')->firstOrFail();
        $profil = ProfilYayasan::first();
        $isi = ['visi' => $profil->visi, 'misi' => $profil->misi, 'alamat' => $profil->alamat];

        $this->actingAs($admin)->put('/admin/konten/profil', $isi + ['bank_nama' => 'BSI', 'bank_rekening' => '12ab', 'bank_atas_nama' => 'X'])
            ->assertSessionHasErrors('bank_rekening');
        $this->actingAs($admin)->put('/admin/konten/profil', $isi + ['bank_nama' => 'BSI', 'bank_rekening' => '7001234567', 'bank_atas_nama' => 'Yayasan Uji'])
            ->assertSessionHasNoErrors();

        $this->assertSame('7001234567', $profil->fresh()->bank_rekening);
        $this->actingAs($admin)->get('/admin/konten/profil')->assertOk()->assertSee('Rekening pembayaran')->assertSee('7001234567');
    }
}
