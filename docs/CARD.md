# Devialet-Control-Karte

Die Integration enthält eine eigene Dashboard-Karte mit Power-Taste, einzelnen Tasten für die freigegebenen Eingänge, großem tatsächlichem dB-Wert und einem Regler über die volle Kartenbreite. Aktive Quelle und Power-Zustand werden aus den HA-Entitäten übernommen. Helles/dunkles HA-Design und schmale Mobilansichten werden unterstützt.

**Keine weitere Kartenbibliothek und keine JavaScript-Datei zum separaten Kopieren.** Beim Laden der Integration wird die mitgelieferte Datei über den eingebauten HA-HTTP-/Frontendmechanismus registriert. Sie erscheint automatisch als `custom:devialet-control-card`. Es wird kein zusätzlicher Server oder Port gestartet.

## Update und Karte anlegen

1. Bei manueller Installation den Ordner `custom_components/devialet_expert_core_infinity` aus dem neuen ZIP nach `/config/custom_components/` kopieren. Der Unterordner `frontend` und die Datei `frontend.py` gehören dazu. Optionen der neuen Kennung bleiben bei späteren Updates erhalten; der private Prototyp wird nicht migriert.
2. Home Assistant neu starten. Anschließend den Browser vollständig neu laden, unter Windows z. B. mit **Strg+F5**. In der Companion-App die Ansicht neu öffnen, bei Bedarf deren Frontendcache leeren. Neue JavaScript-Elemente werden erst nach dem Neuladen zuverlässig verfügbar.
3. Dashboard bearbeiten → **Karte hinzufügen** → nach **Devialet Control** suchen. Es gibt jetzt eine visuelle Einrichtung.
4. Drei Pflichtfelder auswählen, anhand der tatsächlichen Entitäten deines Geräts:

| Kartenfeld | HA-Entität |
|---|---|
| Betrieb (Schalter) | **Devialet Expert – Betrieb**, Domain `switch` |
| Eingang (Auswahl) | **Devialet Expert – Eingang**, Domain `select` |
| Lautstärke dB (Zahl) | **Devialet Expert – Lautstärke dB**, Domain `number` |

5. Zusätzlich empfohlen:

| Optionales Kartenfeld | HA-Entität |
|---|---|
| Gemeldeter Eingang | Der gleichnamige Sensor des Devialet |
| Gemeldete Lautstärke | Der gleichnamige Sensor des Devialet |
| Aufwecken | Der Knopf **Aufwecken**, nicht „Diagnosepaket markieren“ |

6. Titel und Untertitel bei Bedarf ändern und speichern. In einem Dashboard mit Abschnitten die Karte auf eine passende Breite setzen. Der Lautstärkeregler nutzt immer die volle **Kartenbreite**, unabhängig davon, wie breit der Dashboard-Abschnitt ist.

## Sichtbare Eingänge und Spalten

Im visuellen Editor unter **„Auf dieser Karte angezeigte Eingänge“** nur die gewünschten Eingänge auswählen. Das ist unabhängig von den **„Geprüften Eingangsnummern“** in den Integrationsoptionen: Die Karte blendet Tasten aus, sie erteilt keine Steuerfreigaben. Leere Kartenauswahl bedeutet alle in der Integration freigegebenen Eingänge.

Die Beschriftung übernimmt den aktuell vom Verstärker gemeldeten Namen. Die Anzahl ist nicht auf drei oder zwölf festgelegt: Die Implementierung unterstützt Befehlsnummern 0–14. Weitere vom Status gemeldete Datensätze werden dadurch nicht automatisch steuerbar. Wird ein Eingang nach der Freigabe umbenannt, muss seine Steuerzuordnung in der Integration erneut geprüft werden; der Kartenfilter bleibt auf seine Nummer bezogen.

**„Eingangsspalten“** bestimmt die maximale Anzahl pro Reihe (1–6, Standard 4); zusätzliche Knöpfe erscheinen darunter. Auf schmalen Karten werden höchstens drei Spalten verwendet. Die Kartenhöhe wächst mit und der Lautstärkeregler bleibt unter allen Eingängen über die volle Breite.

Optional im YAML, jeweils mit den eigenen Eingangsnummern:

```yaml
source_slots: [0, 3, 7]
columns: 3
```

Für diesen Modus `sources:` weglassen, damit Namen aus der Integration übernommen werden. `sources:` bleibt als erweiterte YAML-Vorgabe für eigene Beschriftungen/Symbole verfügbar. Ändert man die Eingangsauswahl im visuellen Editor, ersetzt dieser eine bisherige manuelle `sources:`-Liste durch die dynamische Auswahl.

## Verhalten

- **Power:** Bei „Ein“ wird Standby angefordert, bei „Standby“ wird eingeschaltet. Fehlt der frische Power-Status, kann der optionale Aufweckknopf einen expliziten Einschaltbefehl senden. Ohne Aufweckentität bleibt die Power-Taste in diesem Fall gesperrt.
- **Quellen:** Ohne eigene `sources`-Konfiguration entstehen die Tasten automatisch aus den freigegebenen Optionen der HA-Select-Entität. Slotnummern und Namen werden von dieser übernommen; es gibt keine allgemeine feste Belegung. Mit eigenem `sources`-YAML können Namen und Symbole angepasst werden. Nur vom Integrations-Select freigegebene Quellen sind schaltbar. Antippen der bereits aktiven Quelle sendet keinen erneuten Befehl.
- **Pegel:** Min/Max/Schrittweite stammen aus der HA-Number-Entität. Die Karte verändert die dort eingerichteten Grenzen nicht. Beim Ziehen bleibt der große dB-Wert die aktuelle Rückmeldung; der Zielwert erscheint separat als Vorschau. Erst beim Loslassen wird genau ein `number.set_value` gesendet. Es gibt keine Befehlsserie bei jedem Zwischenwert.
- **Rückmeldung:** Der Gerätezustand wird nicht optimistisch überschrieben. Während eine Aktion läuft, werden weitere Bedienaktionen auf dieser Karte gesperrt. Fehlermeldungen aus HA werden angezeigt; es erfolgt keine automatische Wiederholung.
- **Nicht verfügbar:** Bei Standby, Statusverlust oder gesperrten Integrationsentitäten bleiben Eingang und Pegel entsprechend deaktiviert. Optionale Beobachtungssensoren können tatsächliche Werte auch dann anzeigen, wenn die zugehörige Steuerentität nicht verfügbar ist.

Die Karte verwendet ausschließlich die bereits vorhandenen HA-Dienste der Integration. Sie schaltet weder Diagnoseaufzeichnung noch Steuerfreigaben selbst ein und verändert Roon nicht.

## YAML als Alternative

Für angepasste Quellen oder andere Namen ist der Codeeditor verfügbar. Die im folgenden Beispiel gezeigten Slots sind nur Beispiele und müssen zur eigenen Gerätekonfiguration passen. Die Platzhalter durch **vollständige tatsächliche IDs** ersetzen; sie lassen sich auch zuerst über den visuellen Editor auswählen.

```yaml
type: custom:devialet-control-card
name: Devialet Expert
subtitle: CORE INFINITY
power_entity: switch.DEINE_BETRIEB_ENTITAET
source_entity: select.DEINE_EINGANG_ENTITAET
volume_entity: number.DEINE_LAUTSTAERKE_ENTITAET
# Optional:
wake_entity: button.DEINE_AUFWECKEN_ENTITAET
observed_source_entity: sensor.DEIN_GEMELDETER_EINGANG
observed_volume_entity: sensor.DEINE_GEMELDETE_LAUTSTAERKE
sources:
  - slot: 0
    name: TV
    icon: mdi:television
  - slot: 2
    name: Phono
    icon: mdi:record-player
  - slot: 8
    name: Roon Ready
    icon: mdi:music-note
```

Falls die Karte zunächst nicht im Kartenkatalog erscheint: Browser neu laden und warten, bis die Integration geladen ist. Optional unter „Manuell“ obiges YAML verwenden. Bei „Custom element doesn't exist“ die native Integration und deren neues Paket/Frontend-Datei prüfen; nicht dieselbe Karte zusätzlich als separate `/local`-Ressource registrieren.

## Prüfstand

Die Karte wurde lokal in einem isolierten Edge-Browser mit simulierten HA-Zuständen geprüft und in hellem/dunklem Design sowie bei 360 Pixeln Bildschirmbreite betrachtet. Geprüft sind Servicezuordnung, aktive Quellen, echter/draft dB-Wert, nur ein Reglerbefehl bei Freigabe, Standby, Wake bei unbekanntem Status, Sperren konkurrierender Aktionen und Fehleranzeige ohne optimistische Werte. Die visuellen Editorfelder und Konfigurationsereignisse sind lokal geprüft; die tatsächliche HA-Entitätsauswahl und das automatische Laden müssen noch nach dem Update auf deinem HA-System bestätigt werden.

## Sprache

Karte und Karteneditor verwenden automatisch die Sprache des angemeldeten HA-Benutzers: Deutsch, Englisch oder Französisch, einschließlich Varianten wie de-CH, en-GB und fr-CA. Eine andere Sprache fällt auf Englisch zurück. Ein HA-Sprachwechsel aktualisiert die Texte auch auf einer bereits geöffneten Karte. Das Zahlenformat wird unabhängig davon aus den HA-Formateinstellungen übernommen.

Eigene Titel, Untertitel und Eingangsnamen werden nicht übersetzt. Der Standard-Untertitel ist CORE INFINITY, keine automatische Modellabfrage. Hinweise, Beschriftungen, eigene Fehlermeldungen, Tooltips und Screenreader-Texte sind übersetzt; vom Server gelieferte Fehlertexte bleiben als solche erhalten. Integrationsfehler verwenden die HA-Übersetzungsschlüssel.
