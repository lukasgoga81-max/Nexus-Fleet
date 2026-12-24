# NEXUS FLEET – aplikácie od verzie 0.3.0

Spoločné používateľské rozhranie vychádza z `release/NEXUS-FLEET-3D.html`. Súbory v tomto adresári nemenia starý demo web v koreni repozitára.

## Zostavenie

1. Spusť v tomto adresári `npm ci`. Použi Node 22+, Python 3, Go 1.24, JRE 21, Eclipse ECJ 3.37, Android Build Tools 35 a platformu 35. Skripty očakávajú zostavovacie nástroje v `deps/android-15`, platformu v `deps/android-35` a kompilátor v `deps/ecj.jar`.
2. Priprav adresáre `dist`, `android/assets`, `android/out` a `android/dex`. V súkromnom adresári `signing` musia byť pôvodné podpisové kľúče. Zmena kľúča preruší kompatibilitu so staršími inštaláciami.
3. Spusť `node_modules/.bin/esbuild nf/lib.js --bundle --platform=browser --target=chrome100 --minify --outfile=nf/lib.min.js`, potom `bash nf/assemble`, `bash makewin` a `bash makeapk`. Testy používajú Python Playwright a Chromium v `/tmp/chromium`.
4. V Supabase už boli nasadené `nf/db.sql` a `nf/update.sql` nad pôvodnou schémou. Rezervácia správcu je súkromný údaj v databáze. Nedávaj ju do repozitára. Nové firmy vytvára iba schvaľovací proces.
5. Pre ďalšie vydanie zmeň číslo verzie aplikácie aj balíka, spusti testy a over podpis. Do kanála nf_private.channel publikuj na id 1 v jedinej transakcii manifest latest.json a príslušný podpísaný NFU ako JSON. Klient prijíma iba novšie podpísané verzie kompatibilné s nainštalovaným jadrom. Natívne zmeny vyžadujú nové EXE a APK.
