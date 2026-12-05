# Einrichtung und UDP-Prüfung auf HAOS

Die Integration läuft innerhalb von Home Assistant Core. Python ist dort bereits vorhanden; es wird nichts auf dem Roon-Server installiert.

## Installation und Wechsel vom Prototyp

Den Installationsbutton in der Repository-README öffnen und das öffentliche Repository im eigenen HA-Marketplace installieren. Der Eintrag im zentralen Katalog ist für den Test eines direkt geöffneten Repositorys nicht Voraussetzung. Alternativ aus dem HA-Installations-ZIP den vollständigen Ordner `custom_components/devialet_expert_core_infinity` nach `/config/custom_components/` kopieren, beispielsweise über Samba share. Danach HA neu starten.

Falls der bisherige private Prototyp installiert ist: zuerst dessen Integrationseintrag löschen, den alten Ordner `/config/custom_components/devialet_expert_local` entfernen und HA neu starten. Nicht beide Empfänger gleichzeitig betreiben. Der neue Name und die neue Kennung sind absichtlich unabhängig; Entitäten und Karten danach neu auswählen.

Unter Einstellungen → Geräte & Dienste → Integration hinzufügen **Devialet Expert Core Infinity** wählen. Tatsächliche IPv4-Adresse des Verstärkers angeben. Die vorgeschlagene Beispieladresse 192.0.2.10 ist nicht für ein echtes Gerät bestimmt. Die Einrichtung sendet keine Steuerbefehle.

## Passiv prüfen

1. Verstärker einschalten und die Diagnoseentitäten öffnen. „Empfangene UDP-Pakete“ muss zunehmen. Der Zähler zählt auch verworfene Pakete vom konfigurierten Absender.
2. „Aktuelle Geräterückmeldung“ und „Letzte gültige Geräterückmeldung“ prüfen. Lautstärke und Eingang mit Display/Fernbedienung vergleichen. Für aktuelle 598-Byte-Pakete mit Header Da ist die Option „Alternatives Statusformat (Da) zulassen“ erforderlich. Dieses Profil hat nur Strukturprüfung, keine bestätigte Status-CRC.
3. Per Fernbedienung einen leisen Pegel und einen anderen Eingang wählen; HA muss folgen. Ein steigender Paket-Zähler allein belegt das nicht.
4. Kein Empfang: IP, Broadcast-Domäne/LAN, VLAN- und VM-Netz prüfen. UDP 45454 muss im HA-Core frei und erreichbar sein; konkurrierende Devialet-Empfänger auf HA deaktivieren. Bei Portbindungskonflikt protokolliert die Integration den Fehler und HA versucht das Setup erneut. Kein erzwungenes Port-Sharing verwenden.
5. Für Diagnose nur bei Bedarf die begrenzte Rohpaketaufzeichnung aktivieren. „Statuspaket für Diagnose merken“ übernimmt das zuletzt empfangene Paket, es sendet nichts zum Gerät. Rohdaten können Kennungen enthalten; vor einer Weitergabe prüfen.

## Steuerung abnehmen

Erst bei richtigen Rückmeldungen in den Optionen die Steuerung freigeben. Maximalpegel prüfen; -30 dB ist nur ein Vorschlag. Zuerst einen bewusst leisen Sollpegel einstellen. Eingänge werden mit ihren gemeldeten Slots und Namen freigegeben, nicht nach festen universellen TV-/Phono-/Roon-Nummern. Jeden freigegebenen Eingang gezielt mit dem Gerät abgleichen; nach einer Umbenennung erneut prüfen.

Power/Standby, Aufwecken nach längerer Standby-Zeit, Statusverlust/Wiederkehr und HA-Neustart separat testen. Zum Einschalten bei unbekanntem Status den Aufweckknopf verwenden. Bei einem Befehls-Timeout nicht blind wiederholen: Der Befehl kann bereits ausgeführt sein, während die Rückmeldung ausblieb. Die Integration beobachtet den Ist-Zustand und schreibt ihn nicht optimistisch um.

Danach die mitgelieferte Devialet-Control-Karte hinzufügen und die neuen Entitäten im visuellen Editor wählen. Der Browser muss die neue JavaScript-Datei geladen haben; gegebenenfalls vollständig neu laden.

## Rückbau

Integrationseintrag löschen, Integration im Marketplace deinstallieren beziehungsweise den manuell kopierten Ordner entfernen, HA neu starten. Zugehörige Dashboard-Karten entfernen. Konfigurationen anderer Integrationen und Roon bleiben unberührt.

## Diagnoseoptionen verständlich erklärt

- **Erweiterte Paketdiagnose:** Nur für die Fehlersuche einschalten. Speichert höchstens drei automatisch gewählte und acht manuell gemerkte Pakete im Arbeitsspeicher. Diese können Gerätenamen und Kennungen enthalten und erscheinen im Diagnoseexport. Neuladen löscht die Aufnahme; es wird nichts zusätzlich zum Verstärker gesendet.
- **Statuspaket für Diagnose merken:** Merkt das zuletzt bereits empfangene Paket, etwa nach einer gezielten Zustandsänderung am Gerät. Der Knopf ist erst bedienbar, wenn die erweiterte Paketdiagnose eingeschaltet ist und mindestens ein Paket vorliegt. Nach acht Markierungen Diagnose herunterladen und die Integration neu laden.
- **Empfangene UDP-Pakete:** Zählt den Empfang vom eingestellten Gerät, auch wenn ein Paket nicht dekodiert werden konnte. Ein steigender Zähler bedeutet keinen steigenden Sendeverkehr der Integration und beweist noch keine gültige Zustandsrückmeldung.
- **Alternatives Statusformat (Da) zulassen:** Nur für das passende gemessene Format verwenden. Die Struktur wird geprüft, eine Status-CRC ist für dieses Profil nicht bestätigt. Diese Option erlaubt keine Steuerbefehle.

Weitere Hilfetexte stehen direkt unter den Optionsfeldern. Einrichtung, Optionen und Entitätsbezeichnungen sind auf Deutsch, Englisch und Französisch vorhanden; Home Assistant übernimmt die Auswahl für den angemeldeten Benutzer.
