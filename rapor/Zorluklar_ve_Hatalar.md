# Karşılaşılan Zorluklar ve Hatalar Günlüğü

Tek Eksenli Gimbal / Denge Platformu — İleri Mikrodenetleyiciler Final Projesi

Bu dosya proje boyunca karşılaşılan her sorunu kaydeder. Her kayıtta belirti, kök neden, çözüm ve çıkarılan ders yazılır.
Tez formatındaki raporun **"Karşılaşılan Problemler ve Çözümleri"** bölümü buradan yazılacak.
Yeni bir sorun çıktığında en alta eklenir.

**Kayıt türleri:**
- 🔴 **Hata:** Bir şey çalışmadı ya da yanlış yapıldı.
- 🟡 **Zorluk:** Çalıştı ama beklenmedik bir engel aşıldı.
- 🔵 **Gözlem:** Sorun değil ama not edilmesi gereken bir durum.

---

## Özet tablo

| # | Tarih | Adım | Tür | Konu | Durum |
|---|---|---|---|---|---|
| 1 | — | Hazırlık | 🔴 | Önceki sohbette yanlış ayar önerisi | Kural haline getirildi |
| 2 | 26.11.2026 | 2 | 🟡 | CubeIDE 2.x'te CubeMX yok | Çözüldü |
| 3 | 26.11.2026 | 2 | 🟡 | STM32CubeProgrammer ayrı kurulu değil | Çözüldü |
| 4 | 26.11.2026 | 2 | 🟡 | STM32F1 firmware paketi eksik | Çözüldü |
| 5 | 26.11.2026 | 2 | 🔴 | CubeMX script komutu tanınmadı (BOM) | Çözüldü |
| 6 | 26.11.2026 | 2 | 🔵 | CubeMX RCC parametre uyarıları | Zararsız |
| 7 | 26.11.2026 | 2 | 🔴 | Yanlış kablolama talimatı (3V3) | Düzeltildi, zarar yok |
| 8 | 29.11.2026 | 2 | 🟡 | USB-TTL adaptör görünmedi / farklı çip çıktı | Çözüldü |
| 9 | 29.11.2026 | 2 | 🟡 | Motor sürücü pinleri açılışta boşta | Önlem alındı |
| 10 | 29.11.2026 | 2 | 🔴 | Bootloader cevap vermedi | Çözüldü |
| 11 | 29.11.2026 | 2 | 🔴 | Tam silme (mass erase) takıldı | Atlatıldı |
| 12 | 29.11.2026 | 2 | 🔴 | Program yüklendi ama çalışmadı | Çözüldü |
| 13 | 29.11.2026 | 2 | 🔵 | Flash 128 KB raporlandı | Not edildi |
| 14 | 29.11.2026 | 2 | 🟡 | Teknik terimlerle iletişim sorunu | Çözüldü |
| 15 | 29.11.2026 | 2 | 🔵 | LED eskisinden yavaş yanıp sönüyor | Beklenen davranış |
| 16 | 29.11.2026 | 3 | 🔵 | Pot uç değerleri simetrik değil | MPU ile netleşecek |
| 17 | 29.11.2026 | 3 | 🔴 | Bir limit switch hiç algılanmadı (gevşek kablo) | Çözüldü |
| 18 | 29.11.2026 | 3 | 🟡 | Breadboard sıralarının karıştırılması | Çözüldü |
| 19 | 29.11.2026 | 3 | 🔵 | Platform motor testleri öncesi mile takıldı | Motor testinde çıkarılacak |
| 20 | 29.11.2026 | 3 | 🟡 | IMU, MPU6050 değil MPU6500 uyumlu (WHO_AM_I = 0x70) | Kod uyarlandı |
| 21 | 29.11.2026 | 3 | 🔵 | Switch açısı tahminden küçük (±36,8°, ±40–42° değil) | Güncellendi |
| 22 | 29.11.2026 | 3 | 🔵 | Zemin eğimi pot/MPU farkı yarattı | Masada kalibre edilecek |
| 23 | 29.11.2026 | 3 | 🔵 | Motor kalkış eşiği yönlere göre farklı (%6 / %9) | Kompanzasyonda kullanılacak |
| 24 | 29.11.2026 | 3 | 🟡 | Enkodersiz motor testinde ölçümün gözle yapılması | Geçici çözüm |
| 25 | 29.11.2026 | 5 | 🔴 | UART komutlarında karakter kaybı (NVIC önceliği) | Çözüldü |
| 26 | 29.11.2026 | 5 | 🟡 | Flash doldu: 58 KB / 64 KB (strtof) | Çözüldü (47 KB) |
| 27 | 29.11.2026 | 5 | 🔵 | Dişli boşluğu (backlash) yön değişiminde duraklama | Not edildi |
| 28 | 29.11.2026 | 5 | 🔴 | Taban sallanırken IMU I2C hattı kilitlendi | Kablo sıkılaştı + kurtarma kodu |
| 29 | 29.11.2026 | 6 | 🔴 | Sarsıntıda "ivme anlamsız" yanlış alarmı (hata 5) | Çözüldü |
| 30 | 29.11.2026 | 6 | 🟡 | Komut tamponunda yarım satır ("ggo") | Çözüldü |
| 31 | 29.11.2026 | 6 | 🔵 | Kaskadda dişli boşluğu sırasında iç integral birikimi | Ayarla azaltıldı |
| 32 | 29.11.2026 | 7 | 🔴 | DMA'lı alımda bile art arda komutların kaybı (bloklayan gönderme) | Çözüldü |
| 33 | 29.11.2026 | 7 | 🟡 | Flash'ın %84'ü doldu, optimizasyonsuz derleme | Çözüldü (-Os, 35 KB) |
| 34 | 29.11.2026 | 7 | 🔵 | Bekçi reseti BOOT0 = 1 iken bootloader'a düşürüyor | Not edildi |
| 35 | 29.11.2026 | 8 | 🔴 | Motor dururken tahta taşınınca çapraz doğrulama yanlış alarmı (hata 6) | Çözüldü |
| 36 | 29.11.2026 | 8 | 🟡 | pyserial kurulu değildi | Kuruldu (kullanıcı onayı) |
| 37 | 29.11.2026 | 9 | 🔴 | Pot kablosu çıktı, kart algılamadı | Çözüldü: hata 8 (30.11) |
| 38 | 29.11.2026 | 9 | 🟡 | Türkçe ondalık virgül test zamanlamasını bozdu | Çözüldü |
| 39 | 29.11.2026 | 9 | 🔵 | ~10° dişli boşluğu bulundu (motor tanılama) | Modellendi; mekanik düzeltme önerildi |
| 40 | 29.11.2026 | 9 | 🔵 | Redüktör elle geri döndürülebiliyor | Not edildi |
| 41 | 29.11.2026 | 9 | 🟡 | İlk motor modeli uyumu zayıf (R² 0,64–0,77) | Boşluk eklenince R² 0,95 |
| 42 | 30.11.2026 | 10 | 🟡 | "Arayüz ve gimbal çalışmıyor": kart yükleme modunda kalmış | Çözüldü, arayüze uyarı eklendi |
| 43 | 30.11.2026 | 10 | 🔴 | Yazılım açı sınırı (±30°) switch'lerden (±36,8°) önce devreye giriyordu | Çözüldü (±40°, yön duyarlı) |
| 44 | 30.11.2026 | 10 | 🟡 | Switch'e basınca kontrol tamamen bırakıyordu, platform geri dönmüyordu | Çözüldü: uç durağı |
| 45 | 30.11.2026 | 10 | 🔴 | Pot aralık denetiminde tek örneklik sıçramayla yanlış hata 8 | Çözüldü: 20 ms süreklilik |

---

## Ayrıntılı kayıtlar

### 1. Önceki sohbette yanlış ayar önerisi 🔴
- **Belirti:** claude.ai sohbetinde yanlış bir ayar önerildi ve kullanıcı uyardı.
  Hangi ayar olduğu devir raporunda yazmıyor.
- **Çözüm:** Kalıcı kural kondu: bir değer önermeden önce emin olunacak; emin olunmayan yerde bu açıkça söylenecek.
- **Ders:** Gömülü sistemlerde yanlış bir pin ya da gerilim değeri donanıma zarar verebilir. Doğrulamadan değer verilmemeli.

### 2. CubeIDE 2.x'te CubeMX yok 🟡
- **Belirti:** STM32CubeIDE 2.1.1'de eski sürümlerdeki gibi ".ioc açıp pin ayarlama" yok.
- **Kök neden:** ST, 2.x sürümünde CubeMX'i IDE'den ayırdı.
- **Çözüm:** Proje ayrı STM32CubeMX'te (Toolchain = STM32CubeIDE) üretildi ve CubeIDE projesi olarak derlendi.
  Kod üretimi CubeMX'in komut satırı modu (`-q script`) ile otomatikleştirildi.
- **Ders:** Araç sürümleri değişince eski eğitim materyallerindeki adımlar geçersiz kalabiliyor.

### 3. STM32CubeProgrammer ayrı kurulu değil 🟡
- **Belirti:** Bilgisayarda bağımsız bir STM32CubeProgrammer kurulumu yoktu.
- **Çözüm:** CubeIDE'nin kendi içinde gelen `STM32_Programmer_CLI.exe` (v2.22) bulundu ve kullanıldı.
  Ek kurulum gerekmedi.

### 4. STM32F1 firmware paketi eksik 🟡
- **Belirti:** Bilgisayarda yalnızca STM32F4 paketi vardı (önceki bir projeden).
- **Çözüm:** CubeMX kod üretimi sırasında **STM32Cube FW_F1 V1.8.7** paketini kendisi indirdi.

### 5. CubeMX script komutu tanınmadı 🔴
- **Belirti:** CubeMX script dosyasındaki ilk komut (`config load`) tanınmadı ve kod üretilmedi.
- **Kök neden:** PowerShell dosyayı UTF-8 **BOM** ile yazmıştı. BOM, görünmez bir baş karakteri olduğu için
  komutun başına yapıştı. Ayrıca proje yolunda Türkçe karakter (Masaüstü) var.
- **Çözüm:** Script BOM'suz UTF-8 olarak yazıldı; Türkçe karakterli yol sorunsuz çalıştı.
- **Ders:** Komut dosyalarının kodlaması (encoding) görünmez hatalara yol açabilir.

### 6. CubeMX RCC parametre uyarıları 🔵
- **Belirti:** .ioc yüklenirken `ADCFreqValue`, `MCOFreq_Value`, `USBFreq_Value` için "geçersiz değer" uyarıları çıktı.
- **Kök neden:** Bu alanlar CubeMX'in kendi hesapladığı türetilmiş değerler, elle girilmeleri gerekmiyordu.
- **Doğrulama:** Üretilen saat kodu kontrol edildi: HSE açık, PLL ×9, APB1 /2, Flash 2 bekleme.
  Seri port çıktısı tam 500 ms arayla geldi; saat doğru.

### 7. Yanlış kablolama talimatı (3V3) 🔴
- **Belirti:** İlk talimatta USB-TTL adaptörün 3V3 pininin karta bağlanması söylendi.
- **Kök neden:** Talimat, kartın 12 V adaptör / LM2596 hattından beslendiği hesaba katılmadan yazıldı.
  İki ayrı kaynaktan besleme, kaynakların birbirine akım basmasına yol açabilir.
- **Sonuç:** Kullanıcı zaten devir raporuna uygun bağlamıştı (yalnız TXD, RXD, GND). Zarar yok.
- **Ders:** Talimat vermeden önce mevcut güç dağıtımı kontrol edilmeli.

### 8. USB-TTL adaptör görünmedi / farklı çip çıktı 🟡
- **Belirti:** İlk taramada bilgisayarda yalnız Bluetooth seri portları vardı.
  Adaptör çıkarılıp yeniden takılınca **CP2102 değil**, "Prolific USB-to-Serial" (PL2303) olarak **COM6**'da göründü.
- **Kök neden:** İlk taramada adaptör bağlı ya da tanınmış değildi.
  Modül üzerinde CP2102 yazsa da Windows onu PL2303 olarak tanıyor; modülün gerçek çipi doğrulanmadı.
- **Çözüm:** Yükleme ve okuma script'leri CP210x, PL2303, CH340 ve FTDI adaptörlerini otomatik bulacak şekilde yazıldı.
  Bootloader iletişimi PL2303 ile sorunsuz çalıştı.

### 9. Motor sürücü pinleri açılışta boşta 🟡
- **Belirti:** İlk programda AIN1, AIN2 ve STBY pinleri (PB12/13/14) tanımlı değildi.
  Bootloader'da ve reset sırasında bu pinler boşta (floating) kalıyor.
- **Risk:** TB6612'nin boşta kalan girişlere tepkisi kesin bilinmiyor; motorun bir an dönmesi platformu
  limit switch'lere vurdurabilirdi.
- **Çözüm:** Üç pin CubeMX'te çıkış olarak tanımlandı ve açılışta 0'a çekiliyor (STBY = 0, sürücü kapalı).
  Ek önlem olarak ilk testler platform motor milinden çıkarılmış halde yapılıyor.
- **Not:** Reset anı ile kodun başlaması arasındaki birkaç ms boyunca pinler yine boşta.
  Kesin çözüm için STBY'ye 10 kΩ pull-down direnci düşünülebilir (modülde olup olmadığı kontrol edilmedi).

### 10. Bootloader cevap vermedi 🔴
- **Belirti:** `Timeout error occured while waiting for acknowledgement` / `Activating device: KO`.
  Port açılıyor ama kart 0x7F senkron baytına cevap vermiyor.
- **Kök neden:** BOOT0 ve BOOT1 jumper'ları ters takılmıştı. Talimatta "üstteki jumper" denmişti, ama kullanıcının
  baktığı yönden üst ve alt ters görünüyordu. Kart bootloader yerine fabrika programını çalıştırıyordu.
- **Teşhis ipucu:** Reset'ten sonra PC13 LED'i yanıp sönüyorsa kart bootloader'da değildir.
- **Çözüm:** Jumper'lar düzeltildi: BOOT0 = 1, BOOT1 = 0.
- **Ders:** "Üst/alt" gibi yöne bağlı tarifler yanıltıcı. Kart üzerindeki yazılara göre tarif edilmeli
  ("1 yazan uç", "0 yazan uç").

### 11. Tam silme (mass erase) takıldı 🔴
- **Belirti:** `-e all` komutu "Mass erase ..." satırında kaldı ve hata koduyla çıktı.
- **Kök neden:** Kesin bilinmiyor. Çipin klon olması ya da bootloader'ın tam silme süresinde zaman aşımı olası sebepler.
- **Çözüm:** Tam silme kaldırıldı. Programlayıcı yalnızca yazacağı sayfaları siliyor (sektör silme), bu sorunsuz çalıştı.

### 12. Program yüklendi ama çalışmadı 🔴
- **Belirti:** Yükleme ve doğrulama başarılı oldu, "Start operation achieved successfully" yazdı,
  ama seri porttan hiç veri gelmedi.
- **Kök neden:** BOOT0 = 1 iken 0x00000000 adresi sistem belleğine (bootloader) eşleniyor.
  Program bootloader'ın "Go" komutuyla başlatılınca vektör tablosu yazmacı (VTOR) hâlâ 0'ı gösteriyordu.
  Bu yüzden SysTick kesmesi bootloader'ın kesme tablosuna gitti, `HAL_Delay()` hiç ilerlemedi ve program takıldı.
  STM32F1'in CubeMX şablonunda VTOR ayarı varsayılan olarak kapalı.
- **Çözüm:** `main()` başına `SCB->VTOR = FLASH_BASE;` eklendi. Sonrasında "Merhaba gimbal #n" düzenli geldi.
- **Kazanım:** Geliştirme sırasında jumper değiştirmeye gerek kalmadı. Her yükleme için yalnız reset tuşu yeterli.
- **Ders:** Bootloader'dan uygulamaya geçişte kesme vektör tablosunun konumu açıkça ayarlanmalı.

### 13. Flash 128 KB raporlandı 🔵
- **Gözlem:** Bootloader, çipin flash boyutunu 128 KB olarak raporladı. STM32F103C8 resmi olarak 64 KB.
- **Yorum:** Birçok C8T6'da aslında 128 KB bulunur, ya da çip bir klon olabilir. Kesin değil.
- **Karar:** Güvenli tarafta kalmak için proje 64 KB varsayımıyla devam ediyor.
  Parametre kaydı 64 KB'ın son sayfasına (0x0800FC00) yapılacak.

### 14. Teknik terimlerle iletişim sorunu 🟡
- **Belirti:** Fiziksel adımlar "BOOT0, PC13, COM6" gibi teknik adlarla anlatılınca kullanıcı neyin nerede olduğunu anlayamadı.
- **Çözüm:** Fiziksel talimatlar gözle görülen tariflerle veriliyor: "küçük tuş", "sarı kapak", "1 yazan uç",
  "breadboard 42. sıra". Bilgisayar tarafındaki port ve sürücü işleri kullanıcıya anlatılmadan arka planda yapılıyor.
- **Ders:** Ekip içi iletişimde ortak bir terim sözlüğü gerekli.

### 15. LED eskisinden yavaş yanıp sönüyor 🔵
- **Gözlem:** Yüklemeden sonra kart üstündeki LED, ilk günkünden daha yavaş yanıp sönüyor.
- **Açıklama:** Önceki yanıp sönme, kartın fabrikadan gelen deneme programıydı.
  Bizim programımız LED'i 500 ms'de bir değiştiriyor: 0,5 s yanık, 0,5 s sönük, yani saniyede bir tam yanıp sönme.
  Bu, seri porttaki 500 ms aralıklı mesajlarla da uyumlu. **Hata değil, beklenen davranış.**

### 16. Pot uç değerleri simetrik değil 🔵
- **Gözlem:** Gözle düz konumda pot 2044 okundu. Bir uçtaki switch'te +618 (2662), diğer uçta −580 (1464).
- **Olası nedenler:**
  - Platform motor milinden çıkarıldığı için "düz" konum yalnız gözle ayarlandı;
    19 sayımlık fark yaklaşık 1,3°'ye karşılık geliyor ve gözle fark edilmez.
  - Switch'lerin montaj yükseklikleri birebir aynı değil.
- **Plan:** Mutlak sıfır noktası MPU6050 ivmeölçeriyle bulunacak.
  Pot ölçeği (sayım/derece) MPU açısıyla karşılaştırılarak hesaplanacak.
- **Ek not:** 32 örnek ortalamasıyla pot gürültüsü ±2 sayım (≈0,13°). Çapraz doğrulama için yeterli.

### 17. Bir limit switch hiç algılanmadı (gevşek kablo) 🔴
- **Belirti:** Uzak taraftaki switch çalıştı. Yakın taraftaki switch ise "tık" sesi geldiği halde
  ne platformla ne de parmakla basınca algılandı.
- **Teşhis adımları:**
  1. Kod kontrol edildi: doğru pinler (PB0/PB1) ve iç pull-up kullanılıyor.
  2. **Bacak tarama** teşhis programı yazıldı: boştaki bütün bacaklar pull-up ile okunuyor ve GND'ye değenler
     ismiyle yazdırılıyor.
  3. Breadboard'daki switch sırası bir jumper ile doğrudan GND'ye bağlandı. Kart pini hemen algıladı,
     yani karttan breadboard'a kadar olan yol sağlamdı.
  4. Çalışan switch'in ayak bağlantıları örnek alınarak arızalı switch kontrol edildi.
- **Kök neden:** Arızalı switch'in ayağındaki dişi jumper kablolardan biri **gevşekti**.
- **Çözüm:** Kablo çıkarılıp yeniden sıkıca takıldı. İki switch de hem parmakla hem platformla doğru algılandı.
- **Ders:**
  - Mekanik "tık" sesi elektriksel temasın olduğunu göstermez.
  - Arızayı yarıya bölerek aramak (kart ↔ breadboard ↔ switch) hızlı sonuç veriyor.
  - Dişi jumper'lar switch ayaklarında gevşeyebilir; final montajda lehim ya da makaron düşünülmeli.

### 18. Breadboard sıralarının karıştırılması 🟡
- **Belirti:** Test sırasında bir switch kablosunun 28. sırada olduğu sanıldı. 28. sıra aslında MPU INT hattı.
- **Etkisi:** Teşhis birkaç adım uzadı. Asıl kablolamada hata yoktu; kablolama tabloyla birebir aynıydı.
- **Ders:** Sıra numaraları kabloların üzerinde etiketli değil. Kabloları etiketlemek
  (renk kodu ya da kağıt bayrak) hem testleri hem demo sırasında arıza aramayı kolaylaştırır.

### 19. Platform motor testleri öncesinde mile takıldı 🔵
- **Gözlem:** Kullanıcı, ölçümler daha gerçekçi olsun diye platformu pot tarafının yanında motor miline de taktı.
- **Etkisi:**
  - Motor kapalıyken sorun yok, çünkü kod açılışta sürücüyü kapatıyor (STBY = 0).
  - Platformu elle çevirmek artık dişli kutusunu da döndürüyor ve LW-PLA'daki D-deliği zorlayabilir.
  - Platformun motor takılıyken bırakıldığı konum pot ≈2075 (öncesinde 2044).
- **Plan:** İlk motor testinden önce platform motor milinden çıkarılacak.

### 20. IMU, MPU6050 değil MPU6500 uyumlu çıktı 🟡
- **Belirti:** WHO_AM_I yazmacı 0x68 yerine **0x70** döndü.
- **Kök neden:** GY-521 olarak satılan modül üzerinde MPU6500 uyumlu bir çip var (0x70, MPU6500'ün kimlik değeri).
  Piyasadaki birçok GY-521'de görülen bir durum.
- **Etkisi:**
  - İvme/gyro veri yazmaçları (0x3B–0x48) ve temel ayar yazmaçları aynı, okuma doğrudan çalıştı.
  - MPU6500'de ivmeölçer alçak geçiren filtresi `CONFIG`'ten değil `ACCEL_CONFIG2`'den (0x1D) ayarlanıyor.
    Ayarlanmazsa ivme bant genişliği ~460 Hz kalır ve tamamlayıcı filtrede gürültü artar.
  - Sıcaklık dönüşüm formülü farklı (projede kullanılmıyor).
- **Çözüm:** Sürücü WHO_AM_I'ye bakıp 0x70 ise ACCEL_CONFIG2 = 0x03 (~44,8 Hz) yazıyor.
- **Ders:** Satın alınan sensörün kimliği kodla doğrulanmalı. Kütüphaneler WHO_AM_I = 0x68 bekleyip
  "sensör yok" hatası verebilir; projede bunu kendi sürücümüzle aştık.

### 21. Switch açısı tahminden küçük 🔵
- **Gözlem:** Montaj sırasında switch'lerin ±40–42°'de basacağı tahmin edilmişti.
  Ölçümde tahtaya göre **±36,8°** çıktı (pot ve MPU birlikte).
- **Etkisi:** Kontrol yazılımında yazılımsal açı sınırı ±36,8°'den küçük seçilmeli (örneğin ±30°).

### 22. Zemin eğimi pot/MPU farkı yarattı 🔵
- **Gözlem:** Switch açıları MPU'ya göre +34,2° / −39,3° (simetrik değil), pota göre ise ±36,8° (simetrik).
- **Kök neden:** Ölçümler sırasında tahta yatağın üstündeydi ve yumuşak zemin yüzünden ~2,5° eğik duruyordu
  (kullanıcının gözlemi). Pot açıyı **tahtaya göre**, MPU **yer çekimine göre** ölçüyor.
- **Doğrulama:** Sallama testinde bütün tahta sallandı. Pot sabit kaldı (≈2078), MPU ise ±20° gördü.
  Bu, iki sensörün farklı referanslara göre ölçtüğünü canlı olarak gösterdi.
- **Plan:** Son kalibrasyon ve demo sert, düz bir masada yapılacak. Çapraz doğrulamada pot ile MPU arasındaki
  sabit fark "zemin eğimi" olarak hesaplanabilir. Bu, raporda tartışılabilecek ilginç bir sonuç.

### 23. Motor kalkış eşiği yönlere göre farklı 🔵
- **Ölçüm** (yüksüz, 20 kHz PWM, 12 V, duruştan kalkış):
  - İleri (`+`, mil uçtan bakınca saat yönü): %5'te dönmüyor, **%6'da dönüyor**. %4'te yalnız "tık" sesi.
  - Geri (`−`): %8'de dönmüyor, **%9'da dönüyor**.
- **Ek gözlem:** %15'te geri yön ileri yönden biraz daha hızlı dönüyor (kullanıcı gözlemi).
  Yani kalkış için daha çok güç isteyen yön, dönmeye başlayınca daha hızlı gidiyor.
- **Olası nedenler:** fırçalı DC motorlarda fırça konumu (timing) ve dişli kutusundaki yöne bağlı sürtünme farkı.
  Kesin neden ölçülmedi.
- **Sonuç:** Deadband kompanzasyonu her yön için ayrı eşik kullanmalı.
  Platform takılınca yer çekimi momenti de eklenecek; eşikler o zaman tekrar ölçülecek.

### 24. Enkodersiz motor testinde ölçümün gözle yapılması 🟡
- **Durum:** Motorda enkoder yok. Platform milden çıkarılınca pot da motoru görmüyor.
  Motorun dönüp dönmediği ve yönü kullanıcının gözlemiyle belirlendi (mile bant bayrak).
- **Etkisi:** Kalkış eşiği ±%1 çözünürlükte ve öznel. Hız karşılaştırması nitel.
- **Ek zorluk:** Kullanıcı platformu elle milden uzak tutarken el titremesi pot/MPU verisinde hareket olarak
  göründü ve bir an motorun platformu çevirdiği sanıldı. Kullanıcıya sorularak açıklığa kavuşturuldu.
- **İleride:** Platform takılıyken pot (ve MPU gyro) motor hızını ölçmek için kullanılabilir.
  MATLAB modeli için motor parametreleri (zaman sabiti, kazanç) bu yolla, basamak cevabından çıkarılacak.

### 25. UART komutlarında karakter kaybı (NVIC önceliği) 🔴
- **Belirti:** PC'den gönderilen `dp 85` karta `dp5`, `dn 95` ise `dn 5` olarak ulaştı.
  Kalkış desteği yanlış değere ayarlandı ve kontrolcü bu değerle kısa süre çalıştı.
- **Kök neden:** NVIC öncelikleri: 1 kHz kontrol kesmesi (TIM2) öncelik 2, USART1 alma kesmesi öncelik 3.
  Kontrol kesmesi (I2C adres fazı + soft-float `atan2f`/`sqrtf`, -O0 derleme) bir bayt süresinden
  (115200 baud'da 87 µs) uzun sürünce USART'ın tek baytlık alma yazmacı taştı (overrun) ve karakterler kayboldu.
- **Risk:** Kayıp karakter bir kazancı 10 kat büyütebilir (ör. `kp 1.5` → `kp 15`).
- **Çözüm:** USART1 kesme önceliği 1'e çıkarıldı (TIM2'den yüksek). Alma kesmesi çok kısa olduğu için
  kontrol zamanlamasını bozmaz. Kart her parametre değişiminden sonra tüm parametreleri geri yazıyor;
  PC tarafında bu yankı kontrol ediliyor.
- **Kalıcı çözüm (Adım 7):** UART alma DMA + IDLE kesmesi ile ring buffer. Bayt kaybı CPU yükünden bağımsız olur.
- **Ders:** NVIC öncelikleri yalnız "ne önemli" diye değil, "ne kadar beklemeye dayanabilir" diye seçilmeli.
  Donanım tamponu 1 bayt olan çevre birimleri, uzun kesmelerin altında kalmamalı.

### 26. Flash doldu: 58 KB / 64 KB 🟡
- **Belirti:** Kontrol modülü eklenince program 58 KB'a çıktı.
- **Kök neden:** Komut satırından ondalık sayı okumak için kullanılan `strtof` (newlib) yaklaşık 11 KB yer kaplıyor.
  Derleme -O0 (optimizasyonsuz) olduğu için kod zaten büyük.
- **Çözüm:** Birkaç yüz baytlık kendi `sayi_oku()` fonksiyonumuz yazıldı → 47 KB.
- **İleride:** Gerekirse -Os optimizasyonuna geçilecek. Çip 128 KB raporluyor ama 64 KB varsayımı korunuyor.

### 27. Dişli boşluğu yön değişiminde duraklama 🔵
- **Gözlem:** 10° → 0° basamağında motor yön değiştirince platform ~0,15 s hareketsiz kaldı
  (motor %12'de çalışıyor, açı sabit), sonra hızla hareket etti.
  Kullanıcı da platformun motor kıpırdamadan dişlilerin arasında biraz oynayabildiğini gözlemledi.
- **Açıklama:** Redüktördeki dişli boşluğu (backlash). Yön değişiminde motor önce boşluğu kapatıyor.
- **Etkisi:** Hedef etrafında küçük salınım (limit cycle) eğilimi; ölü bant (0,3°) bunu bastırıyor.
  MATLAB modelinde backlash bloğu ile gösterilebilir.

### 28. Taban sallanırken IMU I2C hattı kilitlendi 🔴
- **Belirti:** Bozucu testinde (kullanıcı tahtayı eğerken) kontrol HATA 4'e (IMU veri yok) düştü.
  Hata anında platform ~72 °/s ile dönüyordu. Motor güvenli şekilde durdu.
  `clr` ile yeniden kalibrasyona girildiğinde de veri gelmedi: I2C hattı kilitli kalmıştı.
- **Olası kök nedenler (doğrulanmadı):**
  1. MPU platformun üstünde, kabloları platformla birlikte hareket ediyor; dişi jumper temasında anlık kopma
     (bkz. madde 17, benzer gevşek kablo).
  2. Motor sürücüsünden gelen elektriksel gürültü.
- **Neden kendiliğinden düzelmedi:** STM32F1 I2C çevre birimi, hata sonrası BUSY bayrağında kalabiliyor (errata).
  Kodda yalnız açılışta veriyolu kurtarma vardı.
- **Çözüm (yazılım):** HATA 4 durumunda ana döngü 200 ms'de bir veriyolu kurtarma + MPU yeniden ayarı deniyor.
  Başarılı olunca KALIB → HAZIR'a dönüyor; motor yeniden `go` gelmeden çalışmıyor.
  I2C hata sayısı telemetriye (`ie=`) eklendi.
- **Yapılacak:** MPU kablolarının kontrolü ve sabitlenmesi; hata sayısının bozucu testinde izlenmesi.
- **Takip (aynı gün):** Kullanıcı MPU kablolarını kontrol edip sıkılaştırdı. Tekrarlanan 10 s'lik bozucu testinde
  (taban −11° … +17°) I2C hata sayısı **0** kaldı. Kök neden büyük ihtimalle gevşek temastı.
  Kurtarma kodu yedek güvenlik olarak duruyor.

### 29. Sarsıntıda "ivme anlamsız" yanlış alarmı (hata 5) 🔴
- **Belirti:** Bozucu testinden hemen sonra, tahta elle sarsılırken kontrol HATA 5'e düştü ve motor durdu.
  Kontrolün bir sonraki `go` komutu reddedildi.
- **Kök neden:** IMU arıza kontrolü, ivme vektörünün büyüklüğü tek bir örnekte bile 0,5–1,6 g dışına çıkınca
  hata veriyordu. Elle sarsıntıda anlık 1,6 g'yi aşan darbeler fiziksel olarak mümkün. Yani bu arıza değil, gerçek ivme.
- **Çözüm:**
  1. Hata ancak 50 ms üst üste anlamsız ivme görülürse veriliyor.
  2. Büyüklük 0,85–1,15 g dışındayken tamamlayıcı filtre o örnekte ivmeyi kullanmıyor, yalnız gyro ile ilerliyor.
     Sarsıntıda ivmeölçer yer çekimi yönünü yanlış gösterir.
- **Ders:** Güvenlik kontrollerinin eşikleri, sistemin normal çalışmasında oluşabilecek en kötü değerlere göre
  seçilmeli. Yoksa yanlış alarm sistemi kullanılamaz hale getirir.

### 30. Komut tamponunda yarım satır ("ggo") 🟡
- **Belirti:** `go` komutu karta `ggo` olarak ulaştı ve "bilinmeyen komut" cevabı geldi. Bir test kaydı boşa gitti.
- **Kök neden:** Önceki bir gönderimden kartın satır tamponunda satır sonu gelmemiş bir `g` kalmıştı.
- **Çözüm:** PC script'leri her komuttan önce boş bir satır sonu gönderiyor. Kart boş satırı yok sayıyor
  ama tampondaki yarım satırı kapatıyor.

### 31. Kaskadda dişli boşluğu sırasında iç integral birikimi 🔵
- **Gözlem:** İlk kaskad ayarında (kpi 1, kii 20) 10° basamakta %10 aşım oldu. Basamak başında ~0,1 s boyunca
  motor dişli boşluğunu kapatırken platform hareketsiz kaldı. Bu sırada iç çevrim integrali birikti,
  platform kalkınca hız referansını aştı (78 °/s istenirken 130 °/s).
- **Çözüm:** İç çevrimde P artırıldı, I azaltıldı (kpi 2, kii 10). Aşım %3.
- **İleride:** Backlash kompanzasyonu ya da integralin hız sıfırken sınırlanması denenebilir.

### 32. DMA'lı alımda bile art arda komutların kaybı (bloklayan gönderme) 🔴
- **Belirti:** UART alımı DMA + IDLE halka tampona alındıktan sonra yapılan "21 komutu art arda gönder" testinde
  yalnız 5 cevap geldi.
- **Kök neden (iki katmanlı):**
  1. `printf` UART'a **bekleyerek** yazıyordu. Her ayar komutu ~230 karakterlik cevap üretiyordu (~20 ms).
     Bu sürede 128 B'lık alma halkası doldu ve okunmamış komutların üzerine yazıldı.
     Bozulmuş satır geçerli bir komut gibi görünebileceği için (ör. `kpo 8` + `5` = `kpo 85`) tehlikeli.
  2. Gönderme DMA'ya alındıktan sonra da 21 × 230 B = 4,8 KB, 1 KB'lık gönderme halkasına sığmadı
     ve 3173 bayt atıldı. Bu sefer komutlar işlendi ama cevaplar kayboldu.
- **Çözüm:**
  - Gönderme DMA1 Kanal 4 + 1 KB halka (ana döngü hiç beklemiyor).
  - Alma halkası 256 B.
  - Ayar komutları kısa yankı veriyor (`>> kpo=850`); tam liste yalnız `p` ile.
  - İşlenen komut ve atılan bayt sayaçları eklendi.
- **Doğrulama:** Kontrol çalışırken 21 komut → 21/21 cevap, sayaç tam 22 (+`h`), atılan bayt 0.
- **Ders:** "Bayt kaybolmasın" tek başına yetmez. Alıcının, gelen veriyi gönderici hızında **işleyebilmesi**
  gerekir. Bir yerde bekleyen (bloklayan) kod, tamponu ne kadar büyük olursa olsun sonunda taşırır.
  Yük testi (burst) bu hatayı ancak yük altında gösterdi.

### 33. Flash'ın %84'ü doldu 🟡
- **Belirti:** Adım 7 özellikleriyle program 54 KB'a çıktı (sınır 63 KB, son 1 KB parametrelere ayrıldı).
- **Kök neden:** CubeIDE "Debug" yapılandırması optimizasyonsuz (-O0) derliyordu.
  ST-Link olmadığı için hata ayıklayıcı zaten kullanılmıyor; -O0'ın faydası yoktu.
- **Çözüm:** -Os (boyut için optimizasyon) → 35 KB. Yan etkisi olarak kontrol kesmesi de hızlandı.

### 34. Bekçi reseti BOOT0 = 1 iken bootloader'a düşürüyor 🔵
- **Gözlem:** Geliştirme sırasında BOOT0 = 1 tutuluyor (her yüklemede jumper değiştirmemek için, madde 12).
  Bu durumda IWDG reseti sonrası kart uygulamayı değil, ROM bootloader'ı başlatıyor.
- **Sonuç:** Bekçi testi ve demo BOOT0 = 0 ile yapılmalı. Testte BOOT0 = 0 ile `bekci_test` → ~1 s içinde reset,
  açılışta "BEKCI (IWDG) RESETI" mesajı ve Flash'tan parametre yükleme doğrulandı.

### 35. Motor dururken tahta taşınınca çapraz doğrulama yanlış alarmı 🔴
- **Belirti:** Arayüz ilk bağlandığında kart HATA 6'daydı (pot/IMU uyuşmuyor). Kart boşta (HAZIR) beklerken
  sarı kapak değiştirilmiş ve tahta elle kaldırılmıştı.
- **Kök neden:** Çapraz doğrulama, kalibrasyondaki taban eğimi ile şimdiki arasındaki farkı motor dururken de
  denetliyordu. Tahtayı taşımak tabanı 25°'den fazla eğebilir; bu bir arıza değil.
  Ayrıca HATA durumunda filtre güncellenmediği için açı donmuş görünüyordu.
- **Çözüm:**
  - Çapraz doğrulama yalnız motor çalışırken (CALIS / ESIK / MANUEL) hata veriyor. Dururken referans sürekli güncelleniyor.
  - HATA durumunda (IMU hatası hariç) açılar hesaplanmaya devam ediyor; ilk hata kodu korunuyor.
- **Ders:** Güvenlik kontrolleri hangi durumda anlamlı olduklarına göre etkinleştirilmeli (durum makinesine bağlı).

### 36. pyserial kurulu değildi 🟡
- Arayüz için Python seri port kütüphanesi yoktu. Kullanıcı onayıyla `python -m pip install pyserial` (3.5) kuruldu.
  Arayüz bunun dışında Python ile gelen tkinter'ı ve zaten kurulu matplotlib/numpy'yi kullanıyor;
  büyük bir GUI kütüphanesi (Qt) gerekmedi. Gerekenler `gui/requirements.txt`'de.

### 37. Pot kablosu çıktı, kart algılamadı 🔴
- **Belirti:** Boşluk ölçümünde MPU platformun ±20° döndüğünü gösterirken pot neredeyse sabit kaldı.
  Kullanıcı pot kablosunun çıktığını fark etti.
- **Ne zaman:** Kayıtlar karşılaştırıldı. 21:45'teki bozucu testinde pot açıyla birebir uyumluydu (korelasyon 1,00).
  22:39'daki motor tanılamada pot sabitti. Kablo büyük ihtimalle arayüz denemesinde tahta sallanırken çıktı.
- **Etkisi:**
  - Motor tanılama verisi geçerli (yalnız gyro kullanıldı). Boşluk ölçümleri geçersiz, tekrarlandı.
  - Bu sürede pot tabanlı ±30° yazılım açı sınırı fiilen devre dışıydı; son güvenlik switch'lerdi.
- **Yeniden takarken:** İlk takışta pot sürekli 0 V okudu. Kart bunu hemen açı sınırı hatası (3) olarak yakalayıp
  durdurdu, yani güvenlik çalıştı. Kablolar düzeltildi; yön ve kalibrasyon doğrulandı (korelasyon 0,99).
- **Çözüm (30.11.2026), hata 8 "pot kopuk / motor sıkıştı":**
  1. **Aralık denetimi (her durumda):** |pot açısı| > 50° mekanik olarak imkânsız → hata 8.
  2. **Hareket denetimi (motor çalışırken):** |u| ≥ %15 iken 200 ms'lik pencerede pot 1°'den az değişirse → hata 8.
- **Testler:**
  - Normal ±10° basamaklarda (yön değişimi dahil) yanlış alarm yok.
  - Pot sinyal kablosu breadboard'dan çıkarıldı: bu kartta giriş 0 V'a düşüyor (−126°).
    Kart motor kapalıyken bile hemen hata 8 verdi.
  - Sıkışma: platform elle tutulup %15 açık çevrim. Platform önce ~6° kaydı, sonra durdu;
    ikinci 200 ms penceresinde hata 8, motor toplam 0,39 s'de durdu.
- **Ders:** Breadboard + dişi jumper bağlantıları hareketli düzenekte güvenilmez (madde 17, 28, 37).
  Final demo için kritik sensör kabloları lehimlenmeli ya da sabitlenmeli.

### 38. Türkçe ondalık virgül test zamanlamasını bozdu 🟡
- **Belirti:** Motor tanılama testinde hiçbir komut gönderilmedi, kayıt boş çıktı.
- **Kök neden:** Test planı PowerShell'de `"{0:F2}" -f 0.2` ile üretildi. Türkçe Windows bunu `0,20` yazdı;
  `kayit.ps1` bunu `[double]` ile kültürden bağımsız okuyunca virgülü binlik ayırıcı saydı ve 20 s yaptı.
- **Çözüm:** `kayit.ps1` saniye değerini virgülü noktaya çevirip InvariantCulture ile okuyor.
- **Ders:** Sayı ↔ metin dönüşümleri bölgesel ayarlara bağlı. Makineler arası metin biçimlerinde kültürden bağımsız biçim kullanılmalı.

### 39. ~10° dişli boşluğu bulundu 🔵
- **Gözlem:** Açık çevrim darbelerde platform, motor komutundan sonra 50–150 ms hiç kıpırdamadı, sonra birden
  tam hıza çıktı. Basit "kazanç + zaman sabiti + gecikme" modeli bunu açıklayamadı (madde 41).
- **Analiz:** Modele boşluk (backlash) eklenince iki yönde birbirinden bağımsız **9,4° ve 10,1°** çıktı (R² 0,95 / 0,79).
- **Olası kaynak:** Platform motor miline yalnız LW-PLA'daki D deliğiyle geçiyor (vida/yapıştırıcı yok).
  Köpürtülmüş, yumuşak LW-PLA'da delik zamanla genişlemiş olabilir; redüktörün kendi boşluğu da katkı yapıyor.
- **Etkisi:**
  - Yön değişimlerinde duraklama (madde 27).
  - Kaskadda integral birikimi (madde 31).
  - Hedef etrafında salınım eğilimi; ölü bant gerekiyor.
  - Simülasyonda boşluk sıfırlanınca 1 Hz bozucuda sapma 2,34° → 0,85°: yaklaşık 3 kat iyileşme.
- **Öneri:** D deliğini sabitlemek (yan vida, epoksi ya da metal mil göbeği/kaplin).

### 40. Redüktör elle geri döndürülebiliyor 🔵
- **Gözlem:** Motor kapalıyken platform elle ±22° döndürülebildi ve motor mili de birlikte döndü.
- **Anlamı:** Düz dişli redüktör kendi kendini kilitlemiyor. Platformun hafif yer çekimi momentine karşı duruyor,
  ama elle itmeye karşı koymuyor. "Motor durunca dişli kutusu platformu tutar" ifadesi yalnız küçük yükler için doğru.
- **Sonuç:** Boşluk elle ölçülemedi; darbe kayıtlarından model uyumuyla çıkarıldı.

### 41. İlk motor modeli uyumu zayıf 🟡
- **Belirti:** Birinci derece + gecikme modeli darbe kayıtlarına R² 0,64–0,77 ile uydu.
  İlk denemede uyum algoritması kontrollü bölümleri de içine aldı ve yerel minimuma takıldı.
- **Çözüm:**
  1. Yalnız açık çevrim darbe pencereleri, her darbe sıfırdan ayrı simüle edildi.
  2. Başlangıç tahmini tepe hızlardan doğrusal uyumla hesaplandı.
  3. Fiziksel olarak eksik olan dişli boşluğu modele eklendi → R² 0,945 (açı artan yön).
- **Ders:** Uyum kötüyse önce modelin fiziği sorgulanmalı; optimizasyon ayarı tek başına çözmez.

### 42. "Arayüz ve gimbal çalışmıyor": kart yükleme modunda kalmış 🟡
- **Belirti:** Ertesi gün arayüz açıldı ama hiçbir şey çalışmadı; kart veri göndermiyordu.
- **Kök neden:** Geliştirme kolaylığı için BOOT0 (sarı kapak) "1"de bırakılmıştı (madde 12). Bu konumda kart her açılışta
  ya da reset'te ROM önyükleyicisini başlatır; program ancak PC'den `-s` (Go) komutuyla çalışır.
  Elektrik kesilip gelince ya da tuşa basılınca program hiç başlamadı.
- **Teşhis sırası:**
  - Adaptör görünüyor, port boş (arayüz bağlı değildi).
  - Kart veri göndermiyor.
  - Önyükleyici ilk iki denemede cevap vermedi. İlk denemeden önce gönderilen test mesajı önyükleyicinin
    otomatik baud tespitini bozmuş olabilir; ikincide neden cevap vermediği kesin bilinmiyor.
  - Kullanıcı kabloları ve kapakları kontrol edip reset'e bastıktan sonra önyükleyici cevap verdi;
    program `-s` ile başlatıldı ve kontrol testi geçti.
- **Çözüm:**
  - Normal kullanım ve demo için sarı kapak "0"da olmalı; yalnız program yüklerken "1".
  - Arayüz, bağlandıktan 2,5 s içinde veri gelmezse bu nedeni ve çözüm adımlarını ekranda gösteriyor.
- **Ders:** Geliştirme kolaylığı için yapılan bir ayar (BOOT0 = 1), sistemin "kullanım" durumunda beklenmedik davranışa yol açtı.
  Kullanıcı arayüzü olası yanlış yapılandırmayı kendisi teşhis edip söylemeli.

### 43. Yazılım açı sınırı switch'lerden önce devreye giriyordu 🔴
- **Belirti (kullanıcı fark etti):** Switch'ler hiç çalışmıyordu. Platform switch'e ulaşmadan yazılım sınırına takılıyordu.
- **Kök neden:** Madde 21'de switch'lerin ±36,8°'de bastığı ölçülünce yazılım sınırı ihtiyatla ±30° seçilmişti.
  Bu, koruma katmanlarının sırasını ters çevirdi: yedek olması gereken yazılım sınırı birincil oldu,
  mekanik switch'ler işlevsiz kaldı. Ayrıca switch basılıyken her motor hareketi hata verdiği için
  platform uçtan kurtarılamıyordu.
- **Çözüm:**
  - Sıra: switch (±36,8°) → yazılım sınırı ±40° (`as` komutu, 37–48°) → pot arızası ±50° (hata 8).
  - Switch ve açı sınırı yön duyarlı: yalnız motor o uca doğru itiyorsa hata. Uçtan geri sürmek serbest.
  - Parametre kayıt sürümü artırıldı (eski kayıttaki 30° yok sayılsın).
- **Test:** Platform %15 güçle switch'e sürüldü → pot +36,8°'de hata 2, motor durdu. `clr` sonrası uçtan geri
  sürüldü (izin verildi), ardından kontrol 0°'ye döndü.
- **Ders:** Koruma katmanlarının eşikleri birbirine göre sıralanmalı: önce donanım (switch), sonra yazılım yedeği,
  en son arıza algısı. Bir katmanın "ihtiyatlı" seçilen eşiği diğerini görünmez yapabilir.

### 44. Switch'e basınca kontrol tamamen bırakıyordu 🟡
- **Belirti (kullanıcı):** Platform switch'e basınca hata veriyor ve orada kalıyordu. Açı düzelse de geri dönmüyordu;
  `clr` + `go` gerekiyordu.
- **Kök neden:** Switch bir **arıza** gibi ele alınıyordu (hata → motor kapalı → HATA durumu). Gimbal için switch,
  tabanın çalışma aralığını aştığı normal bir durumu gösterir; bu bir arıza değildir.
- **Çözüm:** Kontrol açıkken switch **uç durağı** oldu. Basılıyken motorun o uca doğru komutu sıfırlanıyor ve integral
  sıfırlanıyor (dayanırken birikip dönüşte sıçrama yapmasın), kontrol sürüyor. Ters yöndeki komut geçiyor, böylece açı
  düzelince platform kendiliğinden dönüyor. Test modlarında (EŞİK, MANUEL) switch yine hata veriyor.
  Uzak switch'e de ulaşılabilmesi için hedef sınırı ±25° → ±45° yapıldı (tahta–sensör ofseti ~7°).
- **Test:** Hedef +45° ve −45°: platform iki switch'e de dayandı, hata vermeden bekledi, hedef 0° olunca döndü (iki tur).
- **Ders:** Güvenlik tepkisi olayın türüne göre seçilmeli: arıza → dur ve bekle; çalışma sınırı → sınırla ama çalışmaya devam et.

### 45. Pot aralık denetiminde yanlış hata 8 🔴
- **Belirti:** −35°'den 0°'ye dönüşün başında, motor çalışmaya başladıktan ~40 ms sonra hata 8.
  Hareket denetimi (200 ms) bu kadar erken tetiklenemeyeceği için kaynak aralık denetimiydi (±50°).
- **Kök neden (olası):** Platform dönmeye başlarken pot okumasında tek örneklik bir sıçrama
  (silecek teması ya da gün içinde yeniden takılan kablo). 100 Hz kayıtta görünmeyecek kadar kısa.
- **Çözüm:** Aralık denetimi 20 ms süreklilik istiyor (gerçek kopuklukta değer kalıcı olarak saçmadır, gecikme
  güvenliği bozmaz). Hata 8'in hangi denetimden geldiği ve değeri kaydediliyor (`h` komutu).
- **Test:** Sonrasında 4 uç durağı dönüşü ve tekrarlarda hata 8 yok.

### Ek: PC'siz çalışma (`oto`)
- Kullanıcı isteğiyle eklendi: sarı kapak "0"dayken adaptör takılınca kart kalibrasyon yapıp kontrolü kendiliğinden başlatır.
  Kalibrasyonda hareket (hata 7) 2 s sonra kendiliğinden yeniden denenir; gerçek arızalarda kart durup bekler.
  Adaptör çek/tak testinde doğrulandı.
