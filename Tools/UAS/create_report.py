"""Create the Indonesian final report from saved screenshots and measured evidence."""
from pathlib import Path
import json, os
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.lib.colors import HexColor,white
from reportlab.lib.utils import ImageReader
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'output/UAS'
pdfmetrics.registerFont(TTFont('Arial','C:/Windows/Fonts/arial.ttf'));pdfmetrics.registerFont(TTFont('ArialBold','C:/Windows/Fonts/arialbd.ttf'))
W,H=595.28,841.89;INK=HexColor('#17313b');TEAL=HexColor('#087f80');GRAY=HexColor('#50636b');GOLD=HexColor('#b57a35')
styles={'body':ParagraphStyle('body',fontName='Arial',fontSize=10.5,leading=16,textColor=INK),'small':ParagraphStyle('small',fontName='Arial',fontSize=9,leading=13,textColor=GRAY)}
assets=json.loads((OUT/'asset_verification.json').read_text())
runtime=[json.loads(x) for x in (OUT/'runtime-packaged.jsonl').read_text().splitlines() if x.strip()]
assert len(runtime)==3 and all(x['passed'] for x in runtime),'Do not publish a passing report without passing packaged tests'
team_path=OUT/'team.json';team=json.loads(team_path.read_text()) if team_path.exists() else []
page=0;y=0;c=canvas.Canvas(str(OUT/'Laporan_UAS_Jejak_Dua_Dunia.pdf'),pagesize=(W,H));c.setTitle('Laporan UAS - Jejak Dua Dunia VR')
def p(body,kind='body'):
 global y
 v=Paragraph(body,styles[kind]);_,height=v.wrap(W-84,H)
 if y-height<57:raise ValueError(f'Overflow page {page}: {body[:50]}')
 v.drawOn(c,42,y-height);y-=height+12
def start(kicker,title,subtitle=''):
 global page,y
 if page:c.showPage()
 page+=1;c.setFillAlpha(1);c.setFillColor(HexColor('#faf9f5'));c.rect(0,0,W,H,fill=1,stroke=0);c.setFillColor(TEAL);c.rect(0,H-10,W,10,fill=1,stroke=0)
 c.setFont('ArialBold',9);c.drawString(42,H-45,kicker.upper());c.setFillColor(INK);c.setFont('ArialBold',24);c.drawString(42,H-82,title);y=H-105
 if subtitle:p(subtitle,'small')
 c.setStrokeColor(HexColor('#d5dedc'));c.line(42,40,W-42,40);c.setFillColor(GRAY);c.setFont('Arial',8);c.drawString(42,25,'JEJAK DUA DUNIA VR  /  UAS IMMERSIVE COMPUTING  /  UE 5.8');c.drawRightString(W-42,25,f'{page:02d}')
def h(title):
 global y
 y-=5;c.setFillAlpha(1);c.setFillColor(TEAL);c.setFont('ArialBold',13);c.drawString(42,y,title);y-=23
def photo(name,height=265):
 global y
 path=OUT/'screenshots'/name
 if not path.exists():raise FileNotFoundError(path)
 im=ImageReader(str(path));iw,ih=im.getSize();width=W-84;height=min(height,width*ih/iw)
 c.saveState();c.drawImage(im,42,y-height,width=width,height=height,mask='auto');c.restoreState();y-=height+19
def flow(items,bh=57):
 global y
 width=(W-84-18*(len(items)-1))/len(items);x=42
 for i,s in enumerate(items):
  c.setFillAlpha(1);c.setFillColor(TEAL);c.roundRect(x,y-bh,width,bh,5,fill=1,stroke=0)
  q=Paragraph(s,ParagraphStyle('flow',fontName='Arial',fontSize=9,leading=12,textColor=white,alignment=1));_,ph=q.wrap(width-12,bh);q.drawOn(c,x+6,y-bh+(bh-ph)/2)
  if i<len(items)-1:c.setStrokeColor(TEAL);c.line(x+width+3,y-bh/2,x+width+15,y-bh/2);c.line(x+width+11,y-bh/2+3,x+width+15,y-bh/2);c.line(x+width+11,y-bh/2-3,x+width+15,y-bh/2)
  x+=width+18
 y-=bh+20

start('Laporan project akhir / 1 Desember 2026','Jejak Dua Dunia VR','Museum virtual dengan tiga lingkungan dan interaksi Blueprint')
photo('Gallery.png',270)
h('Identitas dan ringkasan')
if team:p('<br/>'.join(x['name']+' - '+x['id'] for x in team))
else:p('Identitas kelompok: nama anggota dan NIM perlu diisi oleh kelompok sebelum pengumpulan. Ketentuan perkuliahan menetapkan 2-3 anggota.','small')
p('Jejak Dua Dunia VR mengembangkan rancangan galeri Week 10 menjadi tiga level: <b>Galeri Asal, Hutan Embun, dan Reruntuhan Senja</b>. Pengunjung membaca informasi, mengubah cahaya dan partikel, mengamati replika, serta berpindah level melalui portal atau menu.')
p('<b>Luaran:</b> project UE5, build Windows Development, laporan, video demonstrasi simulasi pengembangan, dan panduan presentasi. OpenXR serta pawn VR tersedia. Demonstrasi dan pengujian otomatis dilakukan tanpa headset; hasilnya tidak diklaim sebagai uji perangkat VR fisik.')

start('01 / Latar belakang dan tujuan','Konsep museum virtual')
h('Latar belakang')
p('Dua lingkungan pada project UTS sudah menunjukkan perbedaan bentuk, vegetasi dan warna. Rancangan Week 10 mengusulkan keduanya sebagai diorama dalam galeri. Pada tahap UAS, ketentuan minimal tiga scene dipenuhi dengan mempertahankan galeri sebagai ruang pengantar, kemudian membuka masing-masing lingkungan sebagai ruang eksplorasi tersendiri.')
h('Tujuan dan pengguna')
p('Aplikasi membantu mahasiswa dan pengunjung pameran kampus membandingkan dua suasana, memilih informasi dengan pointer, serta memeriksa objek melalui interaksi. Jalur, label dan menu memberi petunjuk bagi pengguna yang belum terbiasa dengan VR. Lingkungan dan replika adalah karya fiksi; teks informasi tidak mengklaim keaslian situs atau artefak sejarah.')
h('Keputusan implementasi')
p('UE 5.8 dipakai sesuai engine yang tersedia. OpenXR dan XR Framework dari template Epic menyediakan kamera terlacak, teleport, snap turn dan grip. Tanpa headset, aplikasi membuat karakter desktop dengan collision, WASD, kamera mouse, grab fisika dan teleport berbasis NavMesh. Ini merupakan mode pengembangan yang diizinkan dalam brief UAS.')
p('Tiga level final memakai peta biasa. Ukuran scene tidak memerlukan World Partition. Pemisahan ini menghindari ketergantungan navigasi streaming pada map UTS dan menyederhanakan packaging. Map UTS asli tetap tersedia sebagai sumber karya di folder Jejak, sedangkan aplikasi final hanya memuat map dalam folder UAS.')
h('Pengembangan dari template')
p('Tambahan project meliputi galeri dan diorama, empat jenis Blueprint exhibit, informasi objek, tiga sistem partikel, Sound Cue dengan attenuation, menu pilihan level, pause, pengaturan kualitas/audio, mode desktop serta build aplikasi. Project bukan template yang diserahkan tanpa modifikasi.')

start('02 / Cakupan persyaratan','Fitur yang diterapkan')
for title,body in [
 ('Tiga level yang dapat dijelajahi','Gallery, Forest dan Ruins memiliki static mesh, material, collision, vegetasi, jalur dan titik mulai. Galeri memuat diorama; forest dan ruins mempertahankan karakter lingkungan UTS.'),
 ('Minimal tiga interaksi pada tiap level','Setiap scene memiliki pedestal informasi, toggle cahaya/partikel, reset replika dan portal. Galeri memiliki satu pedestal informasi tambahan. Masing-masing juga menyediakan tiga replika untuk latihan grab.'),
 ('Minimal tiga particle per level','PS_Fireflies, PS_WaterMist dan PS_GoldDust ditempatkan sebagai emitter ambience terpisah dan aktif saat scene berjalan. Komponen partikel tambahan merespons seleksi exhibit.'),
 ('Sound Cue, lokal dan spasial','Empat Sound Cue menghubungkan looping Wave Player ke output. Musik non-spatial mempertahankan volume di area scene. Sumber ambience memakai attenuation berbasis jarak dan arah.'),
 ('UI dan sistem informasi','Menu awal, pilihan tiga ruang, pause desktop, pengaturan kualitas/audio, petunjuk kontrol, penanda target dan satu panel informasi. Isi panel diganti, sehingga pemilihan tidak menumpuk widget.'),
 ('Blueprint dan build','Graph Selected pada empat Blueprint exhibit menjalankan alur interaksi. Fungsi pendukung native menangani input, widget, audio, navigasi dan fisika. Build Windows dijalankan terpisah dari Unreal Editor.')]:h(title);p(body)

for index,key,title in [('03','Gallery','Galeri Asal'),('04','Forest','Hutan Embun'),('05','Ruins','Reruntuhan Senja')]:
 start(index+' / Perancangan lingkungan',title,'Level: /Game/UAS/Maps/'+key)
 photo(key+'.png',280)
 if key=='Gallery':
  h('Lobi dan dua diorama');p('Ruang indoor memakai lantai abu batu, runner hijau, dinding gelap dan aksen kuningan. Diorama hutan berisi vegetasi mini; diorama reruntuhan menampilkan kolom. Meja replika, papan kontrol, pedestal dan portal membentuk urutan eksplorasi tanpa harus membuka Content Browser.')
 elif key=='Forest':
  h('Lingkungan hutan');p('Batang dan tajuk menggunakan hierarchical instancing: 120 batang dan 120 tajuk. Bukit dan batu membatasi tampilan scene. Kolam dan sanctuary menjadi landmark. Permukaan terrain final berupa mesh dengan collision, bukan Landscape streaming pada map UTS.')
 else:
  h('Lingkungan reruntuhan');p('Susunan kolom, balok, tangga dan monumen matahari memakai warna batu pasir. Vegetasi terdiri dari 170 segmen HISM yang membentuk 85 kelompok kaktus. Geometri ini bersifat stylized dan merupakan karya fiksi.')
 h('Interaksi di ruang ini');p('Arahkan pandangan ke pedestal informasi dan tekan F/E untuk membaca deskripsi. Pilih CAHAYA DAN PARTIKEL untuk mengubah respons visual. RESET REPLIKA mengembalikan objek bebas ke dudukan. RUANG BERIKUTNYA membuka level selanjutnya. Menu juga memberi pilihan level secara langsung.')
 h('Audio dan efek');p('Tiga emitter ambience menggunakan fireflies, mist dan gold dust. Satu musik latar non-spatial dipadukan dengan sumber ambience spasial. Pedestal informasi menggunakan satu komponen audio berulang; pemilihan ulang tidak membuat instance playback tambahan.')
 p('Gambar berasal dari runtime aplikasi dalam mode pengembangan desktop, bukan render konsep atau rekaman headset.','small')

start('06 / Desain interaksi','Alur pengguna dan kontrol')
flow(['Menu awal','Pilih ruang<br/>atau mulai','Jelajah dan<br/>pilih exhibit'])
flow(['Baca informasi<br/>ubah efek','Grab / reset<br/>replika','Portal / menu<br/>ruang lain'])
h('Kontrol desktop')
p('<b>WASD</b> berjalan, <b>mouse</b> melihat, <b>F/E</b> memilih pedestal yang dibidik, <b>G</b> mengambil/melepas objek fisika dalam jangkauan, <b>T</b> teleport ke lantai valid, <b>R</b> reset replika, dan <b>Escape</b> menu. Menu desktop menghentikan simulasi dan menampilkan cursor. Lanjutkan mengembalikan input permainan.')
h('Kontrol VR')
p('Jika OpenXR mendeteksi HMD aktif, GameMode membuat BP_XRPawn. Teleport, snap turn dan grip mengikuti mapping template. Right trigger memilih exhibit atau menekan menu dunia, sedangkan tombol B kanan membuka menu museum. Di VR, menu tidak mem-pause tracking. Perilaku controller, keterbacaan panel dan kenyamanan perlu diperiksa pada headset fisik.')
h('Informasi dan kondisi aman')
p('Satu widget menampilkan judul serta deskripsi objek. Pemilihan baru mengganti konten dan menghentikan efek/audio exhibit informasi sebelumnya. Toggle menggunakan status bActive yang sama dengan cahaya, partikel dan audio. Portal hanya menerima tiga tujuan terdaftar. Teleport menolak dinding, permukaan curam dan titik yang tidak dapat diproyeksikan ke NavMesh.')
h('Replika dan reset')
p('Desktop menggunakan PhysicsHandle; VR menggunakan GrabComponent template. Transform awal komponen fisika disimpan per level. Reset menghentikan kecepatan linear dan sudut, kemudian mengembalikan transform. Objek yang masih terikat pada tangan VR dilewati untuk menjaga status grab; lepaskan objek sebelum reset.')

start('07 / Implementasi Blueprint','Empat graph exhibit')
h('BP_InfoExhibit')
flow(['Event Selected<br/>Visitor','Show Details<br/>ganti panel','Set Exhibit Active<br/>true'])
p('Event menerima player controller yang memilih objek. Show Details menampilkan data judul/deskripsi dan mengganti exhibit terpilih. Set Exhibit Active menyalakan satu komponen audio, partikel dan accent light. Audio hanya diputar bila belum bermain.')
h('BP_ToggleExhibit')
flow(['Event Selected','Branch<br/>bActive','Set Active<br/>false / true'])
p('Pin true mematikan exhibit dan pin false menyalakannya. Kedua jalur menuju Show Details. Nilai status dan respons visual tetap konsisten; dua kali pemilihan mengembalikan status awal.')
h('BP_ResetExhibit dan BP_PortalExhibit')
flow(['Event Selected<br/>BP_ResetExhibit','Reset Replicas'],44)
flow(['Event Selected<br/>BP_PortalExhibit','Travel To Destination'],44)
p('Reset mengembalikan transform replika. Portal memvalidasi Destination terhadap Gallery, Forest dan Ruins sebelum Open Level. Graph asli berada di Content/UAS/Blueprints. Diagram ini adalah ringkasan alur, bukan screenshot editor.')
h('Batas antara Blueprint dan native')
p('Alur pemilihan exhibit berada dalam Blueprint Visual Scripting. Input ray, UMG, fisika, audio, validasi tujuan dan initialization navigasi berada di JejakRuntime.cpp. Menu menggunakan UMG yang dibangun dalam C++, berbeda dari contoh Widget Blueprint pada slide UI. Pawn, grip dan teleport VR memakai Blueprint template Epic.')

start('08 / Audio, partikel dan arsitektur','Komponen lingkungan')
h('Sound Cue dan attenuation')
flow(['Sound Wave<br/>audio asli','Wave Player<br/>looping','Sound Cue output'])
p('SC_Forest_Music, SC_Forest_Ambience, SC_Desert_Music dan SC_Desert_Ambience memakai empat WAV asli. Musik memakai playback non-spatial. SA_Exhibit mengaktifkan distance attenuation dengan inner radius 100 cm dan falloff 1.100 cm. Suara ambience melemah saat listener menjauh. Pemilihan berulang memakai kembali AudioComponent yang sama.')
h('Tiga sistem partikel')
p('Fireflies menggunakan sprite kecil hijau yang bergerak perlahan. WaterMist memakai sprite biru lebih besar. GoldDust memakai sprite keemasan. Ketiganya adalah particle system Cascade CPU, bukan Niagara. Modul meliputi Spawn, Lifetime, Initial Size, Initial Velocity, Initial Location dan Initial Color. Tiga emitter ambience berdiri sendiri di tiap map; exhibit dapat menyalakan komponen tambahan.')
h('Navigasi dan pemuatan level')
p('GameMode menginisialisasi navigation data lalu membangun NavMesh setelah actor scene terdaftar. Ini penting agar build runtime tidak bergantung pada data navigasi editor. Native desktop teleport dan Blueprint teleport template menggunakan proyeksi titik ke navigation mesh. Pergantian level dilakukan melalui menu atau event portal, kemudian state replika dan pilihan exhibit dimulai kembali di scene baru.')
h('Foliage dan aset')
p('Vegetasi memakai HISM Blueprint untuk mengelompokkan mesh berulang. Galeri memiliki delapan instance tajuk di diorama. Forest memiliki 240 instance batang/tajuk; Ruins memiliki 170 segmen kaktus. Mesh, material, audio prosedural dan diorama dibuat untuk project ini. Template XR, basic shapes, font, cubemap dan material partikel berasal dari Epic.')

start('09 / Pengujian aplikasi','Hasil build dan verifikasi')
h('Bukti yang dapat diulang')
p('Editor modules dikompilasi dengan MSVC dan Windows SDK. Pemeriksaan aset memuat ulang ketiga map, memeriksa komponen dan mengompilasi '+str(len(assets['blueprints']))+' Blueprint. Build Development Windows kemudian dijalankan tanpa Unreal Editor dengan mode integration test. Hasil berikut diambil dari runtime-packaged.jsonl, bukan asumsi dari struktur aset.')
for row in runtime:
 h(row['map']+' - '+('LULUS' if row['passed'] else 'GAGAL'))
 p(f"{row['interactions']} exhibit interaktif; {row['particle_components']} komponen partikel; {row['spatial_sources']} sumber spasial; {row['replicas']} replika. Proyeksi navigasi valid: {row['nav_valid']}. Skenario memanggil graph informasi berulang, toggle dua kali, dan pemulihan transform replika.")
h('Batas pengujian')
p('Pengujian otomatis memverifikasi logika dan navigasi, tetapi tidak menggantikan pemeriksaan kenyamanan VR, tracking, input controller nyata, kualitas pendengaran dengan headphone, dan performa headset. Video menunjukkan runtime development simulation dengan pemilihan event otomatis. Tidak ada klaim pengujian Quest standalone atau APK.')
h('Pemeriksaan manual sebelum presentasi')
p('Ekstrak build, jalankan Launch_Desktop, coba ketiga tombol level, F/E pada setiap jenis pedestal, G untuk grab/release, R untuk reset, T ke lantai dan dinding, serta Escape untuk pause/resume. Dengarkan perubahan volume ambience saat mendekat dan menjauh. Jika headset tersedia, ulangi teleport, grip, trigger dan menu B pada runtime OpenXR yang aktif.')

start('10 / Kendala, kesimpulan dan sumber','Penyerahan project')
h('Kendala dan solusi')
p('<b>Navigasi:</b> map UTS memakai World Partition dan tidak menghasilkan tujuan teleport yang valid dalam percobaan runtime. Scene final dipindahkan ke map biasa dan navigation data dibangun saat StartPlay. Skenario runtime kemudian lulus pada ketiga level.<br/><b>Packaging:</b> cook pertama gagal pada Zen store. Project memakai standard pak dengan Zen Store/IoStore nonaktif.<br/><b>Penyimpanan:</b> cache compiler dipertahankan, dikompresi atau dipindah ke folder task di D: agar source dan aset tidak dihapus.<br/><b>Perangkat:</b> headset tidak tersedia; build Windows memakai mode desktop untuk demonstrasi dan tidak mengklaim hasil uji HMD.')
h('Kesimpulan')
p('Project mengembangkan konsep galeri menjadi tiga ruang eksplorasi dengan interaksi informasi, perubahan lingkungan, reset dan pergantian level. Blueprint memegang alur exhibit; native support menjaga input, UI, audio dan navigasi. Project, build Windows, video simulasi, bukti pengujian dan panduan presentasi disiapkan untuk ditinjau. Pengujian headset serta pengisian identitas kelompok tetap dilakukan oleh kelompok sebelum pengumpulan.')
h('Sumber dan lisensi')
p('Referensi perkuliahan: UAS IC.pdf (rubrik level/interaksi/particle/sound/dokumentasi); Project UAS Immersive Computing (1).pdf (komponen dan luaran); VR Locomotion Interaction.pdf (navigasi dan interaksi); UI-UE5 (1).pdf (menu/pause); Week-8 Audio and Sound.pdf (Sound Cue/attenuation); Week10_Rancangan_UAS.pdf (konsep awal galeri). Dokumen kelas tidak disalin ke repository.')
p('<link href="https://dev.epicgames.com/documentation/en-us/unreal-engine/vr-template-in-unreal-engine" color="#087f80">Epic Games - VR Template</link><br/><link href="https://dev.epicgames.com/documentation/en-us/unreal-engine/packaging-your-project" color="#087f80">Epic Games - Packaging Your Project</link><br/>Rincian atribusi aset tercantum dalam ATTRIBUTION.md di repository. Konten engine/template tetap mengikuti lisensi Epic; tidak dilisensikan ulang sebagai aset bebas.','small')
c.save()
print(OUT/'Laporan_UAS_Jejak_Dua_Dunia.pdf')

# A concise handout for a live presentation, not a fabricated recording of a presenter.
c=canvas.Canvas(str(OUT/'Panduan_Presentasi_dan_Demo.pdf'),pagesize=(W,H));page=0
start('Panduan presentasi / 3-5 menit','Urutan demonstrasi')
p('Gunakan build Windows yang sudah diekstrak. Tutup menu dengan Mulai/Lanjutkan, lalu demonstrasikan interaksi secara langsung. Video yang disediakan adalah cadangan berupa runtime development simulation; jelaskan bahwa headset belum diuji.')
for title,body in [('00:00-00:35 - Konsep dan tiga level','Perkenalkan museum virtual dan dua lingkungan fiksi. Jelaskan perluasan dari satu galeri Week 10 menjadi tiga scene sesuai rubrik. Tunjukkan menu Gallery, Forest dan Ruins.'),('00:35-01:20 - Galeri dan informasi','Jalankan galeri. Perlihatkan diorama, pilih informasi dengan F/E, lalu pilih lagi. Jelaskan satu panel informasi dan satu AudioComponent, sehingga seleksi tidak menumpuk widget atau audio.'),('01:20-02:00 - Toggle dan replika','Pilih CAHAYA DAN PARTIKEL dua kali. Ambil kubus dengan G, pindahkan, lepaskan, lalu tekan R. Tunjukkan perbedaan antara memilih exhibit dan memegang replika fisika.'),('02:00-03:00 - Forest, audio dan portal','Buka Forest dari menu atau portal. Tunjukkan foliage dan tiga emitter. Berjalan mendekati dan menjauhi sumber ambience. Gunakan T ke lantai dan dinding untuk menjelaskan validasi navigasi.'),('03:00-04:00 - Ruins dan Blueprint','Buka Ruins. Perlihatkan vegetasi, kolom, informasi dan portal kembali. Bila editor tersedia, buka BP_ToggleExhibit dan jelaskan Event Selected, Branch bActive, Set Exhibit Active, lalu Show Details.'),('04:00-04:30 - Hasil dan batas uji','Tunjukkan tiga hasil integration test yang lulus. Jelaskan build Windows dijalankan tanpa editor, sementara tracking, ergonomi dan performa HMD belum diuji. Tutup dengan pengembangan selanjutnya: uji OpenXR fisik dan penyesuaian kenyamanan.')]:h(title);p(body)
c.save();print(OUT/'Panduan_Presentasi_dan_Demo.pdf')
