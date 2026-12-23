# Adar için kullanım

Bu sürüm, önceki genel indirim projesinin kupon odaklı güncellemesidir. Masaüstündeki mor `DSA210-Yemeksepeti_DSA210_Veri_Paketi (1)` klasörü özel kaynak. Buradaki orders.csv ve yanındaki iki ledger dosyası çalıştırma girdisi. Mevcut yeşil proje klasörünü silmedik.

GitHub'daki projeyi indir, içindeki klasöre Terminal ile gir. Herkes özel kaynağa ihtiyaç duymadan şu komutlarla sonuçları yeniden hesaplayabilir:

```sh
python3 src/coupon_analysis.py
python3 src/figures.py
python3 -m unittest discover -s tests -v
```

Python 3.10+; kurulum/API yok. Notebook'u Jupyter ile açmak istersen özel orders.csv'yi yerel `private/orders.csv` içine kopyalayabilirsin; `private/` gitignore'da. Notebook özel veri bulunmasa da data/ içindeki takma kimlikli 240 restoran kaydı, 232 eşleştirme adayı ve market agregalarıyla sonuçları sıfırdan hesaplar. İsteğe bağlı özel kaynak denetimi için `--input` kullan. Orijinal sipariş numaraları, restoran isimleri, tam tarihler ve e-posta kayıtları yüklenmemeli.

Proje özeti: Kupon satırı görünen 181 ve görünmeyen 55 restorana ait sipariş karşılaştırılıyor. Aynı satıcı/çeyrek karşılaştırması 103 sipariş: sepet +%17,37, nihai tutar −%9,92. Daha sıkı zaman kontrolünde fark zayıflıyor. Kuponun harcamaya *neden olduğunu*, daha çok sipariş verdirdiğini veya toplam para tasarrufu sağladığını iddia etmiyoruz.

GitHub değerlendirme sırasında public olmalı; teslim edilmiş URL değişmemeli. Notebook gerçek Jupyter kernelinde özel veriyle yeniden çalıştırıldı; sunumun son provası hâlâ yapılmalı.
