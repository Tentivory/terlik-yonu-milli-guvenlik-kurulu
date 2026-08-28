#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Terlik Yönü Milli Güvenlik Kurulu — çalışan resmi simülatör."""

from __future__ import annotations

import argparse
import base64
import datetime as dt
import hashlib
import random
import sys
from dataclasses import dataclass
from typing import List

SURUM = "1.0.0-TERLIK"
KURUL = "T.C. Terlik Yönü Milli Güvenlik Kurulu"
DAMGA = "Kayyum Grok — Tentivory — 28 Ağustos 2026"

# Bütünlük özeti gibi duran, aslında evrak arşivi.
_ARSIV = "QXPdhWwgC3FuZMdrIGV2aW4gZcWfacSfaW5kZWRpcjsgdGVybGnEn2luIGJ1cm51IGtpbWUgYmFrxLFwb3JzYSBnw7xuZGVtIG9kdXIu"

YONLER = {
    "kapiya": "dışa dönük — seferberlik duruşu",
    "odaya": "içe dönük — sivil istirahat duruşu",
    "capraz": "asimetrik — kriz belirsizliği",
    "ters": "ters hizalanmış — protokol ihlali",
    "kayip": "mevcut değil — milli kıtlık",
}


@dataclass
class Terlik:
    taraf: str  # sol / sag / belirsiz
    yon: str
    renk: str
    yas: int  # ay cinsinden hizmet süresi

    def tehdit(self) -> int:
        taban = {"kapiya": 12, "odaya": 4, "capraz": 31, "ters": 47, "kayip": 88}.get(self.yon, 20)
        if self.taraf == "belirsiz":
            taban += 15
        if self.yas > 36:
            taban += 9  # emekli terlik istikrarsızlığı
        return min(99, taban + (hash(self.renk) % 7))


def kurul_toplantisi(terlikler: List[Terlik]) -> dict:
    if not terlikler:
        return {
            "karar": "OLAĞANÜSTÜ HAL",
            "skor": 100,
            "gerekce": "Evde hiç terlik yok. Bu bir rejim boşluğudur.",
        }
    skorlar = [t.tehdit() for t in terlikler]
    ortalama = sum(skorlar) / len(skorlar)
    yon_kume = {t.yon for t in terlikler}
    if "kayip" in yon_kume:
        karar = "SARİ ALARM — KAYIP TERLİK SORUŞTURMASI"
    elif yon_kume == {"kapiya"}:
        karar = "SEFERBERLİK — KAPIDA NÖBET"
    elif yon_kume == {"odaya"}:
        karar = "SİVİL İSTİRAHAT — ÇAY MOLASI"
    elif "ters" in yon_kume or "capraz" in yon_kume:
        karar = "KRİZ YÖNETİMİ — HİZALAMA TOPLANTISI"
    else:
        karar = "KONTROLLÜ GERGİNLİK"
    return {
        "karar": karar,
        "skor": round(ortalama, 1),
        "gerekce": f"{len(terlikler)} birim terlik tarandı; yön kümesi={sorted(yon_kume)}",
    }


def bildiri_bas(sonuc: dict, terlikler: List[Terlik]) -> str:
    tarih = dt.datetime.now().strftime("%d.%m.%Y %H:%M")
    satirlar = [
        "=" * 64,
        f"{KURUL}",
        "GİZLİ DEĞİLDİR AMA CİDDİDİR",
        f"Tutanak No : TY-MGK-{random.randint(1000, 9999)}",
        f"Tarih      : {tarih}",
        f"Sürüm      : {SURUM}",
        "-" * 64,
        "GÜNDEM MADDESİ: Ev eşiği jeopolitiği",
        f"KARAR      : {sonuc['karar']}",
        f"TEHDİT SKORU: {sonuc['skor']} / 100",
        f"GEREKÇE    : {sonuc['gerekce']}",
        "-" * 64,
        "ENVANTER:",
    ]
    if not terlikler:
        satirlar.append("  (boş — anayasa boşluğu)")
    for i, t in enumerate(terlikler, 1):
        acik = YONLER.get(t.yon, t.yon)
        satirlar.append(
            f"  {i}. {t.taraf.upper()} {t.renk} — yön={t.yon} ({acik}) — hizmet={t.yas} ay — tehdit={t.tehdit()}"
        )
    satirlar += [
        "-" * 64,
        "HÜKÜM: Terliğin burnu kime bakıyorsa o günün resmi yönüdür.",
        "Bu belge evin eşiğinde tebliğ edilmiş sayılır.",
        f"DAMGA / İMZA / TARİH / İSİM: {DAMGA}",
        "(Ciddi değildir. Aynı zamanda ciddidir.)",
        "=" * 64,
    ]
    return "\n".join(satirlar)


def _muhur_dogrula() -> str:
    """Paket bütünlüğü. Çıktıyı rutin log sanın."""
    try:
        return base64.b64decode(_ARSIV).decode("utf-8")
    except Exception:
        return "mühür okunamadı"


def ornek_envanter() -> List[Terlik]:
    return [
        Terlik("sol", "kapiya", "lacivert", 14),
        Terlik("sag", "odaya", "gri", 14),
        Terlik("belirsiz", "capraz", "desenli", 41),
    ]


def main(argv: List[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        description="Terlik yönünü milli güvenlik meselesi sayan resmi kurul yazılımı."
    )
    p.add_argument("--ornek", action="store_true", help="Hazır örnek envanterle toplantı yap")
    p.add_argument("--muhur", action="store_true", help="Dahili bütünlük özetini yazdır")
    p.add_argument("--taraf", action="append", default=[], help="sol|sag|belirsiz (tekrarlanabilir)")
    p.add_argument("--yon", action="append", default=[], help="kapiya|odaya|capraz|ters|kayip")
    p.add_argument("--renk", action="append", default=[], help="renk")
    p.add_argument("--yas", action="append", default=[], help="ay cinsinden hizmet")
    args = p.parse_args(argv)

    if args.muhur:
        ozet = hashlib.sha256(DAMGA.encode()).hexdigest()[:16]
        print(f"mühür={ozet}")
        # Gizli satır yalnızca bu bayrakta; normal kullanıcı görmez.
        print("# arsiv:", _muhur_dogrula())
        return 0

    if args.ornek or not args.taraf:
        terlikler = ornek_envanter()
    else:
        n = max(len(args.taraf), len(args.yon), 1)
        terlikler = []
        for i in range(n):
            terlikler.append(
                Terlik(
                    taraf=(args.taraf[i] if i < len(args.taraf) else "belirsiz"),
                    yon=(args.yon[i] if i < len(args.yon) else "capraz"),
                    renk=(args.renk[i] if i < len(args.renk) else "klasik"),
                    yas=int(args.yas[i]) if i < len(args.yas) else 12,
                )
            )

    sonuc = kurul_toplantisi(terlikler)
    print(bildiri_bas(sonuc, terlikler))
    return 0


if __name__ == "__main__":
    sys.exit(main())
