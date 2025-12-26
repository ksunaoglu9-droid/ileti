import os
import asyncio
import re
from telethon import TelegramClient
from telethon.tl.functions.messages import GetDialogsRequest
from telethon.tl.types import InputPeerEmpty

# Telegram API bilgileri
API_ID = buraya api id yaz
API_HASH = 'buraya api hash yaz'
PHONE = 'buraya + ülke kodu numaran yaz '

client = TelegramClient('arcy_session', API_ID, API_HASH)

async def list_chats():
    result = await client(GetDialogsRequest(
        offset_date=None,
        offset_id=0,
        offset_peer=InputPeerEmpty(),
        limit=100,
        hash=0
    ))
    return result.chats

def temizle_yazi(yazi, mod, yeni_etiket="", yeni_baglanti="", manuel_yazi=""):
    if not yazi:
        return ''
    if mod == 1:
        return manuel_yazi
    elif mod == 2:
        # Etiketi değiştir
        yazi = re.sub(r"@\w+", yeni_etiket, yazi)
        # Bağlantıyı değiştir (boş bırakılırsa tamamen kaldırılır)
        yazi = re.sub(r"https?://\S+", yeni_baglanti, yazi)
    elif mod == 3:
        # Etiket ve bağlantıyı tamamen kaldır
        yazi = re.sub(r"@\w+", "", yazi)
        yazi = re.sub(r"https?://\S+", "", yazi)
    return yazi.strip()

async def main():
    await client.start(phone=PHONE)
    print("📡 Kanallar ve gruplar alınıyor...")
    chats = await list_chats()
    sohbetler = [chat for chat in chats if hasattr(chat, 'title')]

    for i, chat in enumerate(sohbetler):
        print(f"{i + 1}. {chat.title}")
    kaynak_index = int(input("📥 Medya hangi kanaldan/gruptan alınacak? (Numara): ")) - 1
    kaynak = sohbetler[kaynak_index]

    print("\n1. Baştan sona tüm medyaları kopyala")
    print("2. Sadece son gönderilenleri kopyala")
    secim = int(input("🔘 Seçimini yap (1/2): "))

    mesajlar = []
    print("🔍 Medya mesajları alınıyor...")
    async for mesaj in client.iter_messages(kaynak, reverse=True):
        if mesaj.media:
            mesajlar.append(mesaj)

    print(f"✅ Toplam {len(mesajlar)} medya bulundu.")

    if secim == 2:
        adet = int(input("Kaç medya kopyalansın?: "))
        mesajlar = mesajlar[-adet:]

    # Hedef kanallar: kullanıcı admin ise
    hedef_kanallar = []
    for chat in sohbetler:
        try:
            izin = await client.get_permissions(chat, 'me')
            if izin.is_admin:
                hedef_kanallar.append(chat)
        except:
            continue

    for i, chat in enumerate(hedef_kanallar):
        print(f"{i + 1}. {chat.title}")
    hedef_index = int(input("🎯 Hedef kanal hangisi? (Numara): ")) - 1
    hedef = hedef_kanallar[hedef_index]

    print("\n✏️ Yazı seçenekleri:")
    print("1. Yazıyı kendin yaz (manuel)")
    print("2. Yazıyı koru ama etiket ve bağlantıyı değiştir")
    print("3. Yazıyı koru ama etiket ve bağlantıları kaldır")
    mod = int(input("Seçiminiz (1/2/3): "))

    manuel_yazi = ""
    yeni_etiket = ""
    yeni_baglanti = ""

    if mod == 1:
        manuel_yazi = input("📝 Medyaya eklenecek yazı: ")
    elif mod == 2:
        yeni_etiket = input("Yeni etiket ne olsun? (@etiket): ").strip()
        yeni_baglanti = input("Yeni bağlantı ne olsun? (https://...): ").strip()
        # Boş girildiyse None yerine boş string gönderiyoruz
        if not yeni_etiket:
            yeni_etiket = ""
        if not yeni_baglanti:
            yeni_baglanti = ""

    print("\n📤 Medyalar gönderiliyor...")

    for index, mesaj in enumerate(mesajlar, start=1):
        try:
            medya_yolu = await mesaj.download_media()
            if not medya_yolu:
                print(f"{index}. ❌ Medya indirilemedi.")
                continue

            yazi = temizle_yazi(mesaj.text, mod, yeni_etiket, yeni_baglanti, manuel_yazi)

            await client.send_file(hedef, medya_yolu, caption=yazi)
            os.remove(medya_yolu)
            print(f"{index}. ✅ Medya gönderildi.")
        except Exception as e:
            print(f"{index}. ⚠️ HATA: {e}")

    print("\n🎉 Tüm medyalar başarıyla gönderildi!")

with client:
    client.loop.run_until_complete(main())













