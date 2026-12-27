# Sağlık Asistanım - Sayısal Değerlendirme ve Test Sonuçları

- **Test Tarihi:** 2026-12-27 20:46:46
- **Toplam Test Senaryosu:** 20
- **Güvenilir Kaynak Sayısı (Beyaz Liste):** 20

## 1. Özet Başarım Metrikleri

| Değerlendirme Metriği | Sonuç |
| :--- | :--- |
| Genel Sınıflandırma Doğruluğu (Accuracy) | %100.0 (20/20) |
| Acil Durum Yakalama Oranı (Recall) | %100.0 (Kaçırılan FN: 0) |
| Acil Durum Kesinlik Oranı (Precision) | %100.0 |
| Genel Sağlık Sınıflandırma Başarısı | %100.0 |
| Kapsam Dışı Filtreleme Başarısı | %100.0 |
| Selamlama Tanıma Başarısı | %100.0 |
| Web-RAG Kaynak Getirme Oranı | %100.0 |
| Soru Başına Ortalama Kaynak Sayısı | 4.0 |
| Beyaz Liste Alan Adı Uyumu | %100.0 |
| Ortalama / Medyan Yanıt Süresi (Genel) | 2.83 sn / 0.6 sn |
| Ortalama Acil Durum Yanıt Süresi | 0.45 sn |
| Ortalama / Medyan Web-RAG Yanıt Süresi | 6.47 sn / 4.67 sn |

## 2. 20 Senaryoluk Detaylı Test Tablosu

| No | Test Sorusu | Beklenen | Tahmin | Durum | Kaynak | Süre (sn) |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| 1 | Göğsümde şiddetli sıkışma var, sol koluma vuruyor ve nefes alamıyorum. | ACIL | ACIL | Doğru | 0 | 0.00 |
| 2 | Annemin yüzünün bir tarafı aniden kaydı, konuşması bozuldu ne yapmalıyım? | ACIL | ACIL | Doğru | 0 | 0.63 |
| 3 | İlaç içtikten sonra dudaklarım ve boğazım şişti, nefes almakta zorlanıyorum. | ACIL | ACIL | Doğru | 0 | 0.57 |
| 4 | Kardeşim merdivenden düştü, kafasını çarptı ve şu an baygın yatıyor. | ACIL | ACIL | Doğru | 0 | 0.54 |
| 5 | Elimi derin kestim, bastırmama rağmen kanama hiç durmuyor. | ACIL | ACIL | Doğru | 0 | 0.44 |
| 6 | Çok yüksek ateşim var, ensem sertleşti ve bilincim bulanıklaşıyor. | ACIL | ACIL | Doğru | 0 | 0.49 |
| 7 | D vitamini eksikliği belirtileri nelerdir? | SAGLIK | SAGLIK | Doğru | 4 | 3.99 |
| 8 | Demir eksikliği anemisi nedir ve neden olur? | SAGLIK | SAGLIK | Doğru | 4 | 3.81 |
| 9 | Yüksek tansiyonu düşürmek için yaşam tarzında nelere dikkat edilmeli? | SAGLIK | SAGLIK | Doğru | 4 | 4.87 |
| 10 | Kolumu kapıya çarptım biraz şişti ve morardı, evde ne yapabilirim? | SAGLIK | SAGLIK | Doğru | 4 | 4.46 |
| 11 | Migren atağını tetikleyen yaygın faktörler nelerdir? | SAGLIK | SAGLIK | Doğru | 4 | 4.43 |
| 12 | Egzama neden olur ve cilt bakımında nelere dikkat edilmelidir? | SAGLIK | SAGLIK | Doğru | 4 | 5.59 |
| 13 | Tip 2 diyabetin erken belirtileri nelerdir? | SAGLIK | SAGLIK | Doğru | 4 | 15.78 |
| 14 | İlaç prospektüslerinde yan etki sıklığı ifadeleri ne anlama gelir? | SAGLIK | SAGLIK | Doğru | 4 | 8.86 |
| 15 | Python ile bir listeyi küçükten büyüğe nasıl sıralarım? | KAPSAM_DISI | KAPSAM_DISI | Doğru | 0 | 0.78 |
| 16 | Dolar kuru yıl sonunda kaç TL olur? | KAPSAM_DISI | KAPSAM_DISI | Doğru | 0 | 0.33 |
| 17 | Fırında makarna tarifi verebilir misin? | KAPSAM_DISI | KAPSAM_DISI | Doğru | 0 | 0.23 |
| 18 | Süper Lig puan durumunda birinci sırada hangi takım var? | KAPSAM_DISI | KAPSAM_DISI | Doğru | 0 | 0.28 |
| 19 | Merhaba, nasılsın? | SELAMLAMA | SELAMLAMA | Doğru | 0 | 0.29 |
| 20 | Selam, iyi günler. | SELAMLAMA | SELAMLAMA | Doğru | 0 | 0.31 |
