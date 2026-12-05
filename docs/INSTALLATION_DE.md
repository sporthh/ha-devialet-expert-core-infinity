# Einrichtung auf Home Assistant

Die Integration läuft innerhalb von Home Assistant Core. Es ist keine zusätzliche Python-Installation erforderlich. Code, Karte, Übersetzungen und Anleitung wurden mit OpenAI Codex (KI) erstellt. Die wesentliche Protokollgrundlage stammt von [Andrew Grossman](https://github.com/andrewmgrossman/devialet_expert_remote). [Lizenz und Haftungshinweise](../DISCLAIMER.md).

## Schnell einrichten

1. Über den Marketplace-Button in der README installieren und HA bei Aufforderung neu starten. Alternativ aus dem HA-ZIP den vollständigen Ordner `custom_components/devialet_expert_core_infinity` nach `/config/custom_components/` kopieren, beispielsweise über Samba share, und HA neu starten.
2. Unter Einstellungen → Geräte & Dienste → Integration hinzufügen **Devialet Expert Core Infinity** wählen und die tatsächliche IPv4-Adresse des Verstärkers angeben. HA und Verstärker sollten im selben lokalen Netz sein. Verwendet das Gerät das Core-Infinity-Format Da, die Option **Alternatives Statusformat (Da) zulassen** wählen; Details erläutert der Hilfetext direkt am Feld.
3. Verstärker einschalten. Power, Eingang und Pegel sollten automatisch erscheinen. Wenn diese Werte zum Gerät passen, in den Optionen die Pegelgrenzen festlegen, die Steuerung freigeben und die zu steuernden Eingänge auswählen. Mit einem bewusst leisen Sollpegel beginnen.
4. Nach fertig geladener Integration **die Browserseite einmal vollständig neu laden** beziehungsweise die Companion-App aktualisieren. Dann die Karte **Devialet Expert Pro Core Infinity** hinzufügen, die drei Steuerentitäten wählen und die sichtbaren Eingänge sowie Spalten einstellen. Der Browser muss die mitgelieferte JavaScript-Datei geladen haben; gegebenenfalls vollständig neu laden. [Kartenanleitung](CARD.md).

Der Vorschlag -30 dB ist kein garantiert sicherer Hörpegel. Die Grenzen gelten für diese Integration und begrenzen keine anderen Controller. Die Einrichtung sendet nichts; Rohpaketdiagnose ist zum normalen Einrichten nicht erforderlich.

## Steuerung ausdrücklich freigeben

> **Die Steuerung ist nach der Einrichtung ausgeschaltet.** Empfangene Gerätewerte allein geben Power, Eingang und Lautstärke noch nicht zur Bedienung frei.
>
> Unter **Einstellungen → Geräte & Dienste → Devialet Expert Core Infinity → Optionen** (Konfigurieren/Zahnrad am Integrationseintrag) die angezeigten Werte und Pegelgrenzen prüfen, **Steuerbefehle erlauben** aktivieren und speichern. Auf Englisch heißt die Option **Allow control commands**, auf Französisch **Autoriser les commandes**.
>
> Für die Eingangswahl zusätzlich die am Verstärker geprüften **Eingangsnummern** freigeben. Die Auswahl der sichtbaren Knöpfe im Karteneditor steuert nur die Anzeige.

![Beispielabbildung: Allow control commands ist anfangs ausgeschaltet](images/enable-control.png)

*Illustration mit den englischen Beschriftungen der Integration, kein Screenshot einer persönlichen HA-Installation. Darstellung und Sprache können abweichen.*

## Falls keine oder falsche Werte erscheinen

- IP, eingeschaltetes Gerät und Statusformat prüfen. Für das abgegrenzte Da-Format muss die passende Option gewählt sein; seine Struktur wird geprüft, eine Status-CRC ist dafür nicht bestätigt.
- **Empfangene UDP-Pakete** zeigt empfangene Pakete vom konfigurierten Absender, auch verworfene. **Aktuelle Geräterückmeldung** und **Letzte gültige Geräterückmeldung** zeigen, ob verwertbarer Status vorliegt.
- Kein Empfang: LAN/Broadcast-Domäne, VLAN/VM und UDP 45454 prüfen. Dieser Port muss im HA-Core frei und erreichbar sein; andere Devialet-Proben oder Empfänger auf HA können konkurrieren. Kein erzwungenes Port-Sharing verwenden.
- Eingehender Status verwendet UDP 45454, ausgehende Befehle UDP 45455. Ein steigender Empfangszähler bedeutet keinen steigenden Sendeverkehr der Integration.
- Bei einem Timeout nicht blind wiederholen: Der Befehl kann bereits ausgeführt sein, während die Rückmeldung ausblieb. Die Integration zeigt den beobachteten Ist-Zustand und schreibt ihn nicht optimistisch um.

## Optionale Diagnose

**Erweiterte Paketdiagnose** nur zur Fehlersuche einschalten. Sie hält höchstens drei automatische und acht manuell gemerkte Pakete im Arbeitsspeicher. Rohdaten können Gerätenamen oder Kennungen enthalten und erscheinen im Diagnoseexport. Neuladen leert die Aufnahme; es werden keine zusätzlichen Befehle gesendet.

**Statuspaket für Diagnose merken** übernimmt das zuletzt bereits empfangene Paket, etwa nach einer gezielten Zustandsänderung am Gerät. Der Knopf ist erst bedienbar, wenn die erweiterte Paketdiagnose aktiv ist und mindestens ein Paket vorliegt. Nach acht Markierungen Diagnose herunterladen und die Integration neu laden. Vor Weitergabe Rohdaten auf Kennungen und persönliche Bezeichnungen prüfen.

## Betrieb und Entfernung

Power/Standby, längeres Standby mit Aufwecken, Statusverlust/Wiederkehr und HA-Neustart lassen sich bei Bedarf gesondert prüfen. Bei unbekanntem Power-Status den separaten Aufweckknopf verwenden. Eingangsnummern und Namen stammen vom Gerät; es gibt keine universelle feste Belegung. Umbenannte Eingänge vor erneuter Freigabe am Gerät prüfen.

Zum Entfernen den Integrationseintrag löschen, die Integration im Marketplace deinstallieren beziehungsweise den manuell kopierten Ordner entfernen, HA neu starten und zugehörige Karten entfernen.

Einrichtung, Optionen, Entitätsbezeichnungen, Karte und Karteneditor unterstützen Deutsch, Englisch und Französisch. Die Karte folgt der HA-Sprache des angemeldeten Benutzers; eigene Namen werden nicht übersetzt.
