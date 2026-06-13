from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from textwrap import dedent


ROOT = Path(__file__).resolve().parents[1]
QUEUE_PATH = ROOT / "content_queue.csv"
OUTPUT_DIR = ROOT / "output" / "briefs"


@dataclass
class ContentIdea:
    id: str
    channel: str
    language: str
    format: str
    topic: str
    angle: str
    source_url: str
    status: str


FORMAT_HOOKS = {
    "bilgi_soklamasi": "Dunya Kupasi'nda bunu bilen cok az kisi var.",
    "quiz": "Bu Dunya Kupasi sorusunu 5 saniyede bilebilir misin?",
    "harita": "Bu Dunya Kupasi hikayesi haritada cok daha ilginc gorunuyor.",
    "mac_senaryosu": "Bu mac sadece bir mac degil.",
}


def read_queue() -> list[ContentIdea]:
    with QUEUE_PATH.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        return [ContentIdea(**row) for row in reader]


def build_brief(idea: ContentIdea) -> str:
    hook = FORMAT_HOOKS.get(idea.format, "Dunya Kupasi'nda bu detay cok ilginc.")
    source_line = idea.source_url or "Kaynak eklenecek ve yayindan once dogrulanacak."

    return dedent(
        f"""
        # Short Brief: {idea.id}

        Kanal: {idea.channel}
        Dil: {idea.language}
        Format: {idea.format}
        Konu: {idea.topic}
        Aci: {idea.angle}
        Kaynak: {source_line}

        ## Hook

        {hook}

        ## 45-55 Saniyelik Metin Taslagi

        {hook}

        Bugunku konu: {idea.topic}.
        Bunu ilginc yapan taraf su: {idea.angle}.

        Ilk olarak izleyiciye tek bir net bilgi ver.
        Sonra bu bilginin Dunya Kupasi baglaminda neden onemli oldugunu anlat.
        Ardindan iki destekleyici detay ekle: biri sayisal veri, biri hikaye veya karsilastirma olsun.

        Kapanista izleyiciye yorum yazdiracak net bir soru sor:
        "Sence bu hikaye Dunya Kupasi'nin en ilginc anlarindan biri mi?"

        ## Sahne Plani

        1. 0-3 sn: Buyuk altyazi ile hook
        2. 3-10 sn: Konuyu gosteren basit grafik veya harita
        3. 10-25 sn: Ilk veri / ilk iddia
        4. 25-40 sn: Karsilastirma veya mini hikaye
        5. 40-55 sn: Yorum sorusu ve kanal imzasi

        ## Gorsel Notlari

        - Telifli mac goruntusu kullanma.
        - Kendi urettigin grafik, harita, tablo, lisansli stok veya AI gorsel kullan.
        - Resmi logo gerekiyorsa kullanmadan once marka/telif durumunu kontrol et.

        ## Baslik Adaylari

        - Dunya Kupasi'nda Cok Az Kisinin Bildigi Detay
        - Bu Dunya Kupasi Hikayesi Gercekten Inanilmaz
        - Futbol Tarihinin En Ilginc Dunya Kupasi Anlarindan Biri

        ## Aciklama Taslagi

        Dunya Kupasi hakkinda hizli bilgi, ilginc hikaye ve futbol tarihi.
        Kaynaklar yayindan once kontrol edilmistir.

        #dunyakupasi #futbol #worldcup #shorts

        ## Yayin Oncesi Kontrol

        - [ ] Kaynak dogrulandi
        - [ ] Telifli mac klibi yok
        - [ ] Altyazi okunabilir
        - [ ] Video 60 saniyenin altinda
        - [ ] Baslik iddiayi abartmiyor
        """
    ).strip() + "\n"


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    ideas = read_queue()

    for idea in ideas:
        if idea.status.lower() not in {"draft", "ready"}:
            continue

        output_path = OUTPUT_DIR / f"{idea.id}_{slugify(idea.topic)}.md"
        output_path.write_text(build_brief(idea), encoding="utf-8")
        print(f"wrote {output_path}")


def slugify(value: str) -> str:
    keep = []
    for char in value.lower():
        if char.isalnum():
            keep.append(char)
        elif char in {" ", "-", "_"}:
            keep.append("_")
    slug = "".join(keep).strip("_")
    while "__" in slug:
        slug = slug.replace("__", "_")
    return slug[:60] or "short"


if __name__ == "__main__":
    main()
