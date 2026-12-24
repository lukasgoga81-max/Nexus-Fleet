# NEXUS FLEET

## [Verzia 0.3.0 – Účty, firmy a synchronizácia](https://github.com/lukasgoga81-max/Nexus-Fleet/releases/tag/v0.3.0)

- [NEXUS-FLEET-0.3.0-Android.apk](https://github.com/lukasgoga81-max/Nexus-Fleet/releases/download/v0.3.0/NEXUS-FLEET-0.3.0-Android.apk)
- [NEXUS-FLEET-0.3.0-Windows-x64.exe](https://github.com/lukasgoga81-max/Nexus-Fleet/releases/download/v0.3.0/NEXUS-FLEET-0.3.0-Windows-x64.exe)
- [NEXUS-FLEET-0.3.0.nfu](https://github.com/lukasgoga81-max/Nexus-Fleet/releases/download/v0.3.0/NEXUS-FLEET-0.3.0.nfu)

## Prihlásenie a zdieľanie medzi zariadeniami

- Z verzie 0.2.0 prejdi raz ručne. Najprv ulož JSON zálohu. Vo Windows spusti nový EXE s WebView2, na Androide nainštaluj APK cez existujúcu aplikáciu.
- Otvor **Účet a nastavenia → Prihlásenie**. Zaregistruj e-mail, potvrď ho v pošte a vráť sa do aplikácie. Na druhom zariadení použi ten istý účet.
- Prvá firma správcu sa volá **Moja firma**. Premenovanie a členovia sú v časti **Firma**. Ostatné firmy podliehajú schváleniu. Dispečer môže zapisovať, manažér iba číta.
- Lokálny režim je oddelený. Ak máš vlastnú evidenciu, v prázdnej firme na jednom zariadení vyber **Skopírovať lokálne údaje do prázdnej firmy**. Na druhom zvoľ **Synchronizovať**. Pri konflikte najskôr exportuj svoju verziu do JSON.
- **Aktualizácie** overujú podpis po spustení s prihláseným účtom. Ponuku môžeš odložiť o deň. Súbor NFU slúži na aktualizáciu bez pripojenia od 0.3.0. Nie je to inštalačný súbor.

Dáta sa prenášajú po celých firemných evidenciách. Zmeny sa automaticky nezlučujú. Odhlásenie vyžaduje dokončenú synchronizáciu. EXE nemá podpis vydavateľa. Pred ostrým nasadením over obe zariadenia a obnovu zálohy.

[Zdrojové súbory aplikácií](apps/fleet/) · Starší demo prototyp index.html v koreni pracuje len lokálne.

## [NEXUS FLEET 3D · vydanie 0.2.0](https://github.com/lukasgoga81-max/Nexus-Fleet/releases/tag/v0.2.0)

| Platforma | Stiahnutie | Požiadavky |
| --- | --- | --- |
| Windows x64 | [NEXUS-FLEET-0.2.0-Windows-x64.exe](https://github.com/lukasgoga81-max/Nexus-Fleet/releases/download/v0.2.0/NEXUS-FLEET-0.2.0-Windows-x64.exe) | Microsoft Edge WebView2. Prenosná aplikácia bez podpisu vydavateľa. |
| Android | [NEXUS-FLEET-0.2.0-Android.apk](https://github.com/lukasgoga81-max/Nexus-Fleet/releases/download/v0.2.0/NEXUS-FLEET-0.2.0-Android.apk) | Android 8 alebo novší. APK je podpísaný vlastným kľúčom projektu. |

Táto lokálna verzia obsahuje dispečing, katalóg techniky a orientačný výpočet polohy stroja na podvalníku. V ukážke otvor **Nadrozmer → NF-701 → Otvoriť plán → Model 3D**. Pred prepravou over údaje meraním a vážením. Model nekontroluje kolízie.

Údaje sú uložené oddelene na každom zariadení. Pred odinštalovaním alebo prenosom údajov použi **Záloha a obnova → Uložiť JSON**. Obnova nahradí aktuálne údaje v cieľovom zariadení.

[Kontrolné súčty SHA-256](https://github.com/lukasgoga81-max/Nexus-Fleet/releases/download/v0.2.0/SHA256SUMS.txt) · Podpis APK a obsah balíkov boli overené. Rozhranie prešlo skúškou v Chromiu. Spustenie na cieľových zariadeniach zatiaľ nie je potvrdené.
