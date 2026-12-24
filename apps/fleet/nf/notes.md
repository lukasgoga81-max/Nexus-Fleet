## Prihlásenie a zdieľanie medzi zariadeniami

- Z verzie 0.2.0 prejdi raz ručne. Najprv ulož JSON zálohu. Vo Windows spusti nový EXE s WebView2, na Androide nainštaluj APK cez existujúcu aplikáciu.
- Otvor **Účet a nastavenia → Prihlásenie**. Zaregistruj e-mail, potvrď ho v pošte a vráť sa do aplikácie. Na druhom zariadení použi ten istý účet.
- Prvá firma správcu sa volá **Moja firma**. Premenovanie a členovia sú v časti **Firma**. Ostatné firmy podliehajú schváleniu. Dispečer môže zapisovať, manažér iba číta.
- Lokálny režim je oddelený. Ak máš vlastnú evidenciu, v prázdnej firme na jednom zariadení vyber **Skopírovať lokálne údaje do prázdnej firmy**. Na druhom zvoľ **Synchronizovať**. Pri konflikte najskôr exportuj svoju verziu do JSON.
- **Aktualizácie** overujú podpis po spustení s prihláseným účtom. Ponuku môžeš odložiť o deň. Súbor NFU slúži na aktualizáciu bez pripojenia od 0.3.0. Nie je to inštalačný súbor.

Dáta sa prenášajú po celých firemných evidenciách. Zmeny sa automaticky nezlučujú. Odhlásenie vyžaduje dokončenú synchronizáciu. EXE nemá podpis vydavateľa. Pred ostrým nasadením over obe zariadenia a obnovu zálohy.
