# Dağıtık Yapay Zeka Çıkarım Geçidi

Genel STT ve LLM çalışanları için servis keşfi ve yönlendirme geçidinin temiz-oda, deterministik referans uygulamasıdır. Üretim kontrol düzlemi değil; yerel hata davranışı testi için tasarlanmıştır.

Varsayılan demo, işlem-içi mock çalışanlar ve sentetik istekler kullanır. Yetenek keşfi, sağlığa duyarlı seçim, sınırlı tekrar deneme, zaman aşımı bütçesi, idempotency, circuit breaker, eşzamanlılık sınırı, metrik, iz kancası, yük simülasyonu ve hata enjeksiyonu içerir.

## Hızlı başlangıç

~~~bash
python -m inference_gateway demo
python -m inference_gateway load --requests 24
python -m unittest discover -s tests -v
~~~

Depoda iç uç nokta, topoloji, istem, trafik, müşteri verisi, gizli değer veya üretim ölçeği iddiası yoktur.
