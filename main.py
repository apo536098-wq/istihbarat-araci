import asyncio
import httpx
from rich.console import Console
from rich.table import Table
from rich.progress import Progress

console = Console()

# Sorgulanacak genişletilmiş platform listesi
PLATFORMLAR = {
    "GitHub": "https://github.com/{}",
    "Twitter": "https://twitter.com/{}",
    "Instagram": "https://instagram.com/{}",
    "Reddit": "https://www.reddit.com/user/{}",
    "Pinterest": "https://www.pinterest.com/{}",
    "Twitch": "https://www.twitch.org/{}",
    "Youtube": "https://www.youtube.com/@{}",
    "Steam": "https://steamcommunity.com/id/{}",
    "Medium": "https://medium.com/@{}",
    "Spotify": "https://open.spotify.com/user/{}",
    "Letterboxd": "https://letterboxd.com/{}",
    "Snapchat": "https://www.snapchat.com/add/{}",
    "Telegram": "https://t.me/{}",
    "TikTok": "https://www.tiktok.com/@{}"
}

async def site_kontrol(client, isim, url_template, username):
    url = url_template.format(username)
    try:
        # User-agent ekleyerek bot olduğumuzu gizlemeye çalışıyoruz (Basit seviye)
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
        response = await client.get(url, headers=headers, timeout=10.0, follow_redirects=True)
        
        if response.status_code == 200:
            return (isim, url, "[bold green]BULUNDU[/bold green]")
        else:
            return (isim, url, "[red]Yok[/red]")
    except Exception:
        return (isim, url, "[yellow]Hata/Zaman Aşımı[/yellow]")

async def ana_islem(username):
    results = []
    console.print(f"\n[bold cyan]@{username}[/bold cyan] araştırılıyor...\n")
    
    # İlerleme çubuğu ile görsel şölen başlasın
    with Progress() as progress:
        gorev = progress.add_task("[yellow]Sorgulanıyor...", total=len(PLATFORMLAR))
        
        async with httpx.AsyncClient() as client:
            tasks = []
            for isim, url_tipi in PLATFORMLAR.items():
                tasks.append(site_kontrol(client, isim, url_tipi, username))
            
            # Tüm sorguları aynı anda başlat
            for coro in asyncio.as_completed(tasks):
                res = await coro
                results.append(res)
                progress.update(gorev, advance=1)
                
    return results

def sonuclari_bas(results):
    table = Table(title="OSINT Arama Sonuçları", show_lines=True)
    table.add_column("Platform", style="white")
    table.add_column("Sonuç", justify="center")
    table.add_column("Profil Linki", style="blue")

    # Sadece bulunanları en üste alacak şekilde sıralayalım
    sirali_sonuclar = sorted(results, key=lambda x: "BULUNDU" not in x[2])

    for p, l, d in sirali_sonuclar:
        table.add_row(p, d, l)

    console.print(table)

if __name__ == "__main__":
    target = input("Kullanıcı Adı Girin: ")
    if target:
        final_results = asyncio.run(ana_islem(target))
        sonuclari_bas(final_results)
    else:
        console.print("[red]Lütfen geçerli bir isim girin![/red]")