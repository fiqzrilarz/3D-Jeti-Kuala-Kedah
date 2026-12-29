# 3D Jeti Kuala Kedah

![Pandangan udara model](docs/preview.jpg)

Model 3D dan viewer web interaktif.

## Buka viewer
- **Setempat:** `python3 -m http.server 8000` di folder ini, kemudian buka http://localhost:8000 (membuka `index.html` terus dari fail tidak berfungsi).
- **Online:** Settings > Pages > Deploy from a branch > `main` / root. Tiada langkah build.

## Aset


Terminal Feri Kuala Kedah versi baharu (projek 2024-2027). Unit meter, skala 1:1.

| Fail | Guna |
|---|---|
| `export/JetiKualaKedah_LOD0.glb` | Butiran penuh (sekitar 375k segi tiga termasuk instance, 152k unik), tekstur terbenam |
| `export/JetiKualaKedah_LOD0.fbx` | Sama, untuk Unreal/Unity |
| `export/JetiKualaKedah_LOD1.glb/.fbx` | Ringan (sekitar 190k, 63k unik), untuk jarak jauh atau mobile |
| `export/JetiKualaKedah_COL.glb` | Mesh pelanggaran ringkas, letak pada asalan yang sama |
| `export/JetiKualaKedah.blend` | Sumber Blender 5.3, tekstur terbenam |
| `export/props/*.glb` | Feri, RORO, bot, kereta, bas, bangku, eskalator, lampu, pokok berasingan |
| `textures/` | Tekstur PBR 512 px boleh ulang (tileable) |
| `src/` | Skrip penjana: `python3 textures.py && python3 build.py hi full` |

## Paksi
- Blender: X sepanjang tebing (ke timur), Y ke arah sungai, Z ke atas. Asalan di pangkal jejambat barat, aras dek = 0. GLB: Y ke atas.
- Untuk utara sebenar, putar model 17 darjah lawan jam (dilihat dari atas).
- Aras air sederhana -2.7 m. Air TIDAK disertakan; guna sistem air engine.

## Tip engine
- Unreal: import sebagai scene, matikan "Combine Meshes" supaya pokok, kereta dan bangku kekal berkongsi mesh. Hidupkan Nanite kecuali untuk `M_Daun` dan `M_Kaca`. Tukar unit 1 m = 100 cm (automatik).
- Unity: GLB melalui glTFast, atau FBX dengan Scale Factor 1.
- Godot: seret GLB terus.
- Setiap objek ada data `label`, `kumpulan`, dan `bukti` (foto / lukisan / anggaran).

## Ketepatan
Tapak dari OpenStreetMap dan satelit Esri; bentuk dari lukisan rasmi projek; struktur dari foto tapak Nov-Dis 2026. Tiada pelan jurutera awam, jadi ukuran ialah anggaran terukur (utama boleh lari beberapa meter). Dalaman, papan nama, perabot, tangga pendaratan dan model feri ialah anggaran.

Three.js 0.170.0 dalam `vendor/` berlesen MIT. Data peta (c) penyumbang OpenStreetMap, ODbL.
