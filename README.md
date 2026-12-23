# anns_bakehouse_test


### Instalasi & Konfigurasi

1. Clone repositori ini ke komputer lokal: 
```
git clone https://github.com/alwy95/anns_bakehouse_test.git
cd anns_bakehouse_test
```

2. Jalankan command dibawah ini
- buat file odoo.conf didalam folder conf, ambil contoh isinya dari odoo.conf.example
- Jalankan command `docker compose up -d` 
- lalu buka `http://localhost:8069`


3. Buat database baru & install module melalui UI Odoo
- diawal pembuatan database baru bisa men-set email login dan password dengan nama "admin" atau boleh menentukan sendiri namanya
- ceklist demo data
- setelah database berhasil dibuat, login dan aktifkan developer mode lalu ke menu apps dan cari module purchase_approval_rule, lalu install

4. Setup Odoo
- buatkan outgoing mail servers agar pengiriman email dapat dilakukan dan email2 yang terkait pada user demo dapat diubah untuk menyesuaikan email akan dikirim dan diterima kemana
- pastikan company yg terpilih pada user yang sedang login adalah company2 yang ada di demo

5. Update module
```
docker compose exec odoo18 odoo -d odoo18 -u purchase_approval_rule --stop-after-init
docker compose restart odoo18
```

6. Menjalankan unit test
```
docker compose stop odoo18
docker compose run --rm odoo18 odoo -d odoo18 -u purchase_approval_rule --test-tags /purchase_approval_rule --stop-after-init
docker compose start odoo18
```


<br/>


### Data User
|User|Login|Password|Position|Email|Role/Akses|Company|
|---|----|----|----|----|----|----|
|Admin|admin|admin|Admin|-|All Access|All Company|
|Alwy|alwy|alwy|Direktur|alwymourteza1@gmail.com|Purchase Manager, Purchase Approver|PT Maju Jaya, PT Alfamidi|
|Paula|paula|paula|Manager|alwymourteza1@gmail.com|Purchase Manager, Purchase Approver|PT Maju Jaya|
|Renata|renata|renata|Manager|alwymourteza1@gmail.com|Purchase Manager|PT Alfamidi|
|Wisnu|wisnu|wisnu|Manager|alwymourteza1@gmail.com|Purchase Manager|PT Maju Jaya|
|Koala|koala|koala|Staff|alwymourteza1@gmail.com|Purchase User|PT Alfamidi|
|Sanjaya|sanjaya|sanjaya|Staff|alwymourteza1@gmail.com|Purchase User|PT Maju Jaya|


<br/>


### Data Approval
|Rule|Company|Currency|Nominal|Approvers|Active|
|----|----|----|----|----|----|
|Approval Manager|PT. Maju Jaya|IDR|Rp 10,000.000.00|Paula, Wisnu|True|
|Approval Direktur|PT. Maju Jaya|IDR|Rp 50,000.000.00|Alwy|True|
|Base Approval|PT. Alfamidi|IDR|Rp 25,000.000.00|Alwy, Renata|True|



<br/>


### Asumsi yang diambil

1. ketika PO tersebut mau diajukan kembali yang sebelumnya di Reject dan alasanya tersimpan di PO, maka ketika mau diajukan kembali PO tersebut alasannya saya kosongkan kembali agar tidak membingungkan user dan karena itu terhitung data baru meskipun pakai PO sebelumnya, namun untuk yang di chatter tetap ada
2. Alasan pembatalan PO saya buatkan masternya agar user tidak perlu selalu menulis secara manual, meskipun tetap ada opsi untuk ditulis manual atau diubah
3. Field waiting_approval_date di PO sengaja saya tidak readonly kan agar reviewer bisa test hasil remider jika lebih dari 3 hari bagaimana
4. Awalnya saya berasumsi ringan karena ini hanya test dan saya biarkan folder conf yang isinya .conf ikut ter-push, tetapi ditengah jalan saya berubah pikiran dan saya exclude folder tersebut
5. untuk sementara agar lebih mem-filter mana2 saja PO yang harus di approve "My Approvals" saya tambahkan `('activity_ids.summary', 'ilike', 'Approval Needed:')`, mungkin jika dilain waktu bisa ketemu yang jauh lebih baik filternya saya coba terapkan


<br/>


### Hal yang Belum Sempat Dikerjakan

1. Perubahan setelah approval: masih butuh waktu lagi untuk mengerjakannya, adapun pendekatannya ketika amount_total PO nilainya berubah setelah diapprove maka akan muncul popup/wizard yang menegaskan ke user yang mengubahnya "Perubahan harga pada PO setelah di approve akan membuat status menjadi Draft. Apakah anda yakin perubahan pada PO ini ?" jika iya maka akan kembali ke status draft dan akan meninggalkan pesan di chatter