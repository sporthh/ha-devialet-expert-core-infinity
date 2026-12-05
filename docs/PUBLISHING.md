# Veröffentlichung im Home Assistant Marketplace

Vorbereitetes Repository: `ha-devialet-expert-core-infinity`, MIT, Integration `devialet_expert_core_infinity`, Version 1.3.0. GitHub-Owner ist `sporthh`; die Links sind für https://github.com/sporthh/ha-devialet-expert-core-infinity eingerichtet. Git-Push, GitHub-Release und Aufnahme in den zentralen Katalog sind getrennte Schritte.

## 1. Repository vervollständigen

Ein leeres öffentliches Repository anlegen, Issues und GitHub Actions aktivieren, Beschreibung und Topics ergänzen. Den Inhalt des **Repository-ZIP** in dessen Wurzel übernehmen, nicht das HA-Installations-ZIP. Keine lokalen Tool- oder Privatarchivordner hochladen.

Mit der echten Benutzerkennung lokal ausführen:

```sh
python tools/configure_repository.py --owner sporthh
python tools/validate_release.py --public
python tools/build_zip.py
```

Das Werkzeug setzt Maintainer, Projekt-/Issue-URLs und den My-Home-Assistant-Installationsbutton. Es erzeugt kein Repository, lädt nichts hoch und veröffentlicht nichts. Anschließend die neu erzeugten Dateien ins Repository übernehmen.

Die README enthält zwei offizielle My-Home-Assistant-Buttons: Repository im eigenen Marketplace öffnen und nach Installation den Config Flow starten. Der Repository-Button kann vor Katalogaufnahme zum Test genutzt werden. Er installiert nicht ungefragt: Die Bestätigung erfolgt auf der eigenen HA-Instanz. Die Repository-Adresse ist eingetragen. Das Repository muss zunächst mit den Dateien befüllt und ein Release erstellt werden.

## 2. Prüfungen und Release

Die vorbereitete GitHub-Action führt hassfest, die HACS-Validierung ohne ignorierte Prüfungen und die lokalen Python-/Browserprüfungen aus. Für die Katalogaufnahme müssen die echten entfernten Prüfläufe erfolgreich sein. Den tatsächlichen Status der Läufe unter Actions prüfen; lokale Tests ersetzen diese Läufe nicht.

Nach erfolgreichen Prüfungen einen vollständigen GitHub-Release mit Tag **1.3.0** anlegen. Ein Tag allein reicht nicht. Als manuelles Installationsartefakt kann das HA-ZIP beigefügt werden. `hacs.json` verwendet bewusst keinen ZIP-Release: Der Marketplace liest den normalen Repository-Ordner `custom_components/devialet_expert_core_infinity`, in dem alle Laufzeitdateien inklusive Karte, Icon und Lizenz liegen.

Danach den Repository-Button auf einer eigenen HA-Instanz testen, Core Infinity-Gerät passiv prüfen und Steuerbefehle erst nach Abgleich freigeben. Der private Prototyp muss vorher entfernt und HA neu gestartet werden, damit UDP 45454 frei wird. Die absichtlich neue Kennung migriert keine bisherigen Entitäten.

## 3. Zentralen Katalog beantragen

Nach erfolgreichem direktem Repository-Test und einem vollständigen Release kann der Owner beziehungsweise ein wesentlicher Mitwirkender einen PR gegen `hacs/default` öffnen. Den Repository-Eintrag alphabetisch in der JSON-Liste `integration` ergänzen und die Vorlage mit Release-Link sowie erfolgreichen HACS-/hassfest-Läufen vollständig ausfüllen. Die Katalogaufnahme und eine Core-Aufnahme sind unterschiedliche Vorgänge; neue Core-Integrationen werden seit 1. Dezember 2026 durch HA kuratiert/eingeladen.

Aktuelle Primärquellen:

- https://contributors.home-assistant.io/marketplace/guides/integrations/
- https://contributors.home-assistant.io/marketplace/guides/catalog/
- https://contributors.home-assistant.io/blog/2026/12/01/new-integrations-go-to-the-marketplace/

## Lieferumfang

Das Repository-ZIP enthält ausschließlich die öffentliche Dateiauswahl. Lokale Umgebungen, private Archive und heruntergeladene Referenzquellen sind ausgeschlossen. Zum ersten Upload das Repository-ZIP entpacken und dessen Inhalt einschließlich `.github` und `.gitignore` in die Repository-Wurzel übernehmen. Die Verzeichnisse `custom_components`, `docs`, `tests` und `tools` müssen direkt dort liegen, nicht eine Ebene tiefer. Nach dem ersten Commit zeigt GitHub rechts auf der Code-Seite den About-Bereich mit dem Zahnrad für Topics.

Empfohlene Topics: `home-assistant`, `hacs`, `devialet`, `core-infinity`, `custom-integration`. Für die vorbereiteten Prüfungen genügt ein lesendes Workflow-Token; Aktionen von GitHub, Home Assistant und HACS müssen zugelassen sein.
