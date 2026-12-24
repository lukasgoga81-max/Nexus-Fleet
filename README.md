# NEXUS FLEET

Interná evidencia dopravy a mechanizácie. Verzia 0.1.0-dev.

Lokálny demo prototyp: otvorte index.html. Údaje sú fiktívne a uložené iba v prehliadači. Cloudové prihlásenie a synchronizácia zatiaľ nie sú implementované. Nepoužívať na reálne firemné údaje.

Cieľ: oddelené spoločnosti, Supabase RLS, plánovanie, výkazy, servis, PHM, Windows a Android. Papierové stazky zostávajú zachované.

## NEXUS FLEET 3D · skúšobná verzia 0.2.0

| Platforma | Stiahnutie | Požiadavky |
| --- | --- | --- |
| Windows x64 | [NEXUS-FLEET-0.2.0-Windows-x64.exe](downloads/0.2.0/NEXUS-FLEET-0.2.0-Windows-x64.exe?raw=true) | Microsoft Edge WebView2. Prenosná aplikácia bez podpisu vydavateľa. |
| Android | [NEXUS-FLEET-0.2.0-Android.apk](downloads/0.2.0/NEXUS-FLEET-0.2.0-Android.apk?raw=true) | Android 8 alebo novší. APK je podpísaný vlastným kľúčom projektu. |

Táto lokálna verzia obsahuje dispečing, katalóg techniky a orientačný výpočet polohy stroja na podvalníku. V ukážke otvor **Nadrozmer → NF-701 → Otvoriť plán → Model 3D**. Pred prepravou over údaje meraním a vážením. Model nekontroluje kolízie.

Údaje sú uložené oddelene na každom zariadení. Pred odinštalovaním alebo prenosom údajov použi **Záloha a obnova → Uložiť JSON**. Obnova nahradí aktuálne údaje v cieľovom zariadení.

[Kontrolné súčty SHA-256](downloads/0.2.0/SHA256SUMS.txt) · Podpis APK a obsah balíkov boli overené. Rozhranie prešlo skúškou v Chromiu. Spustenie na cieľových zariadeniach zatiaľ nie je potvrdené.
