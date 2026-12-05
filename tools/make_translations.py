# SPDX-License-Identifier: MIT
"""Generate the integration's English/German/French frontend strings."""
import json
from pathlib import Path

TARGET = Path(__file__).resolve().parents[1] / "custom_components/devialet_expert_core_infinity"


def build(de=False):
    fields = {
        "host": "Devialet IPv4-Adresse" if de else "Devialet IPv4 address",
        "name": "Gerätename" if de else "Device name",
        "volume_min": "Minimaler Sollpegel (dB)" if de else "Minimum target volume (dB)",
        "volume_max": "Maximaler Sollpegel (dB)" if de else "Maximum target volume (dB)",
        "stale_seconds": "Status veraltet nach (Sekunden)" if de else "Status expires after (seconds)",
        "command_timeout": "Bestätigung abwarten (Sekunden)" if de else "Confirmation timeout (seconds)",
        "allow_commands": "Steuerbefehle erlauben" if de else "Allow control commands",
        "capture_diagnostics": "Bis zu 3 Rohpakete in Diagnose aufnehmen (enthält Gerätedaten)" if de else "Include up to 3 raw packets in diagnostics (contains device data)",
        "accept_da_status": "Gemessenes Da-Statusformat zulassen (Status-CRC nicht bestätigt)" if de else "Accept observed Da status format (status CRC unverified)",
        "source_slots": "Freigegebene Quellen (Slots)" if de else "Released source slots",
    }
    invalid = ("IPv4-Adresse, Pegelgrenzen und Zeitwerte prüfen. Pegel: -96 bis 0 dB in 0,5-dB-Schritten; Minimum ≤ Maximum. Zeitwerte: 1 bis 60 Sekunden."
               if de else "Check IPv4 address, volume bounds and timeouts. Volume: -96 to 0 dB in 0.5 dB steps; minimum ≤ maximum. Timeouts: 1 to 60 seconds.")
    user_description = ("Die Einrichtung lauscht ausschließlich auf UDP 45454 und sendet nichts. -30 dB ist ein konservativer Vorschlag, kein garantierter sicherer Pegel. Steuerung bleibt zunächst gesperrt."
                        if de else "Setup only listens on UDP 45454 and sends nothing. -30 dB is a conservative suggestion, not a guaranteed safe level. Control starts disabled.")
    option_description = ("Zuerst den UDP-Empfang am Gerät prüfen. Steuerung erst nach Prüfung am Gerät freigeben. Quellen sind gemeldete Slots, keine automatisch bestätigten Befehlszuordnungen. Nur gezielt geprüfte Quellen dauerhaft freigeben. Bei Änderung der IP werden alle Steuerfreigaben zurückgesetzt."
                          if de else "Verify UDP reception first. Enable control only after checking the device. Reported slots are not automatically verified command mappings. Keep only tested sources released. Changing the IP resets all control permissions.")
    names = {
        "switch": {"power": "Betrieb" if de else "Power"},
        "number": {"volume_db": "Lautstärke dB" if de else "Volume dB"},
        "select": {"source": "Eingang" if de else "Input"},
        "button": {"wake": "Aufwecken" if de else "Wake",
                   "capture_packet": "Diagnosepaket markieren" if de else "Mark diagnostic packet"},
        "binary_sensor": {"status_fresh": "Frischer Gerätestatus" if de else "Fresh device status"},
        "sensor": {
            "observed_volume": "Gemeldete Lautstärke" if de else "Reported volume",
            "observed_source": "Gemeldeter Eingang" if de else "Reported input",
            "udp_packets": "UDP-Pakete" if de else "UDP packets",
            "last_valid_packet": "Letzter gültiger Status" if de else "Last valid status",
        },
    }
    return {
        "title": "Devialet Expert Core Infinity",
        "config": {"step": {"user": {"title": "Devialet Expert Core Infinity", "description": user_description,
            "data": {k: v for k, v in fields.items() if k not in ("allow_commands", "source_slots", "capture_diagnostics")}}},
            "error": {"invalid_settings": invalid},
            "abort": {"single_instance_allowed": "Es ist nur ein Expert-Empfänger pro HA-Instanz erlaubt." if de else "Only one Expert receiver is allowed per HA instance.",
                      "already_configured": "Bereits eingerichtet." if de else "Already configured."}},
        "options": {"step": {"init": {"title": "Devialet-Einstellungen" if de else "Devialet settings",
            "description": option_description, "data": {k: v for k, v in fields.items() if k != "name"}}},
            "error": {"invalid_settings": invalid}},
        "entity": {platform: {key: {"name": name} for key, name in entities.items()} for platform, entities in names.items()},
    }


def build_fr():
    fields = {
        "host": "Adresse IPv4 du Devialet", "name": "Nom de l’appareil",
        "volume_min": "Volume cible minimal (dB)", "volume_max": "Volume cible maximal (dB)",
        "stale_seconds": "Expiration de l’état après (secondes)",
        "command_timeout": "Délai de confirmation (secondes)",
        "allow_commands": "Autoriser les commandes",
        "capture_diagnostics": "Inclure jusqu’à 3 paquets bruts dans le diagnostic (données de l’appareil)",
        "accept_da_status": "Accepter le format d’état Da observé (CRC d’état non vérifié)",
        "source_slots": "Entrées autorisées (numéros)",
    }
    invalid = "Vérifier l’adresse IPv4, les limites de volume et les délais. Volume : de -96 à 0 dB par pas de 0,5 dB ; minimum ≤ maximum. Délais : de 1 à 60 secondes."
    names = {
        "switch": {"power": "Alimentation"}, "number": {"volume_db": "Volume dB"},
        "select": {"source": "Entrée"},
        "button": {"wake": "Réveiller", "capture_packet": "Marquer un paquet de diagnostic"},
        "binary_sensor": {"status_fresh": "État récent de l’appareil"},
        "sensor": {"observed_volume": "Volume signalé", "observed_source": "Entrée signalée",
                   "udp_packets": "Paquets UDP", "last_valid_packet": "Dernier état valide"},
    }
    return {
        "title": "Devialet Expert Core Infinity",
        "config": {"step": {"user": {
            "title": "Devialet Expert Core Infinity",
            "description": "La configuration écoute uniquement sur UDP 45454 et n’envoie rien. -30 dB est une suggestion prudente, pas un niveau garanti sans risque. Les commandes restent désactivées au départ.",
            "data": {k: v for k, v in fields.items() if k not in ("allow_commands", "source_slots", "capture_diagnostics")}}},
            "error": {"invalid_settings": invalid},
            "abort": {"single_instance_allowed": "Un seul récepteur Expert est autorisé par instance Home Assistant.",
                      "already_configured": "Déjà configuré."}},
        "options": {"step": {"init": {
            "title": "Paramètres Devialet",
            "description": "Vérifier d’abord la réception UDP et l’état réel de l’appareil. Les numéros d’entrée signalés ne confirment pas automatiquement leur correspondance avec les commandes. N’autoriser durablement que les entrées vérifiées. Modifier l’adresse IP réinitialise toutes les autorisations de commande.",
            "data": {k: v for k, v in fields.items() if k != "name"}}},
            "error": {"invalid_settings": invalid}},
        "entity": {platform: {key: {"name": name} for key, name in entities.items()} for platform, entities in names.items()},
    }


ERRORS = {
    "en": {
        "control_disabled": "Control is disabled. Enable it in the integration options after checking the device.",
        "receiver_unavailable": "The UDP receiver is not ready.",
        "command_busy": "Another command is already running.",
        "invalid_command": "Invalid command or value. Check the volume limits and enabled input slots.",
        "fresh_status_required": "A fresh status showing the amplifier on is required.",
        "source_not_enabled": "This input is not enabled or has been renamed.",
        "confirmation_timeout": "Command sent, but the target state was not observed in time. Do not retry blindly.",
        "send_failed": "UDP send failed. Part of the command may already have been delivered.",
        "command_failed": "The command could not be completed. Check the integration diagnostics.",
        "capture_unavailable": "Enable raw packet diagnostics and wait for a packet before marking it.",
        "capture_full": "Eight packets are already marked. Download diagnostics, then reload the integration to clear the capture.",
        "port_unavailable": "Unable to bind UDP 45454. Check for another Devialet integration or probe on this HA system. Do not force socket sharing.",
    },
    "de": {
        "control_disabled": "Steuerung gesperrt. Nach Prüfung am Gerät in den Integrationsoptionen freigeben.",
        "receiver_unavailable": "Der UDP-Empfänger ist nicht bereit.",
        "command_busy": "Ein anderer Befehl läuft bereits.",
        "invalid_command": "Ungültiger Befehl oder Wert. Pegelgrenzen und freigegebene Eingänge prüfen.",
        "fresh_status_required": "Ein frischer Status bei eingeschaltetem Verstärker ist erforderlich.",
        "source_not_enabled": "Die Quelle ist nicht freigegeben oder wurde umbenannt.",
        "confirmation_timeout": "Befehl gesendet, Zielwert nicht rechtzeitig beobachtet. Nicht blind wiederholen.",
        "send_failed": "UDP-Sendefehler. Teile des Befehls wurden möglicherweise bereits zugestellt.",
        "command_failed": "Der Befehl konnte nicht abgeschlossen werden. Integrationsdiagnose prüfen.",
        "capture_unavailable": "Rohpaket-Diagnose aktivieren und vor dem Markieren auf ein Paket warten.",
        "capture_full": "Acht Pakete sind bereits markiert. Diagnose herunterladen; Neuladen der Integration leert die Aufnahme.",
        "port_unavailable": "UDP 45454 kann nicht gebunden werden. Andere Devialet-Integration oder Probe auf diesem HA-System prüfen. Kein Socket-Sharing erzwingen.",
    },
    "fr": {
        "control_disabled": "Les commandes sont désactivées. Les autoriser dans les options après vérification sur l’appareil.",
        "receiver_unavailable": "Le récepteur UDP n’est pas prêt.",
        "command_busy": "Une autre commande est déjà en cours.",
        "invalid_command": "Commande ou valeur non valide. Vérifier les limites de volume et les entrées autorisées.",
        "fresh_status_required": "Un état récent indiquant que l’amplificateur est allumé est nécessaire.",
        "source_not_enabled": "Cette entrée n’est pas autorisée ou a été renommée.",
        "confirmation_timeout": "Commande envoyée, mais l’état cible n’a pas été observé à temps. Ne pas répéter la commande à l’aveugle.",
        "send_failed": "Échec de l’envoi UDP. Une partie de la commande a peut-être déjà été transmise.",
        "command_failed": "La commande n’a pas pu aboutir. Consulter le diagnostic de l’intégration.",
        "capture_unavailable": "Activer le diagnostic des paquets bruts et attendre un paquet avant de le marquer.",
        "capture_full": "Huit paquets sont déjà marqués. Télécharger le diagnostic, puis recharger l’intégration pour vider la capture.",
        "port_unavailable": "Impossible d’utiliser le port UDP 45454. Vérifier qu’aucune autre intégration ou sonde Devialet ne l’occupe sur ce système HA. Ne pas forcer le partage du port.",
    },
}


# Help text explains diagnostics separately from the short option labels.
HELP = {
    "en": {
        "host": "The amplifier’s actual IPv4 address. The example address is a placeholder.",
        "volume_min": "Lowest volume target this integration may send. Does not limit other controllers.",
        "volume_max": "Highest volume target this integration may send. -30 dB is a suggestion, not a guaranteed safe listening level.",
        "stale_seconds": "After this many seconds without a valid device reply, its state becomes unavailable instead of being shown as standby.",
        "command_timeout": "How long to wait for the requested state after sending a command. Power-on and wake always wait at least 20 seconds for startup. A timeout does not prove that the command failed to execute.",
        "accept_da_status": "Required for devices that send the observed Core Infinity Da format; leave off for Dr packets. Enable only for 598-byte Da status packets, for example when diagnostics report da_profile_not_enabled. This alternative format has structural checks but no verified application CRC.",
        "allow_commands": "Allow power, input and volume commands. Keep disabled until the reported device values have been checked.",
        "capture_diagnostics": "For troubleshooting only. Keeps up to 3 automatic packets and 8 manually saved packets in memory. Raw data may contain device names or identifiers and is included in downloaded diagnostics. Reloading clears the capture. No extra commands are sent.",
        "source_slots": "Select only input numbers whose command mapping you have checked on the amplifier. Names come from the device and are not translated.",
    },
    "de": {
        "host": "Tatsächliche IPv4-Adresse des Verstärkers. Die Beispieladresse ist ein Platzhalter.",
        "volume_min": "Niedrigster Sollpegel, den diese Integration senden darf. Andere Steuerungen werden dadurch nicht begrenzt.",
        "volume_max": "Höchster Sollpegel, den diese Integration senden darf. -30 dB ist ein Vorschlag, kein garantiert sicherer Hörpegel.",
        "stale_seconds": "Nach dieser Zeit ohne gültige Geräterückmeldung wird der Zustand als nicht verfügbar angezeigt, statt als Standby.",
        "command_timeout": "So lange wird nach einem Befehl auf den Zielzustand gewartet. Beim Einschalten und Aufwecken werden mindestens 20 Sekunden für den Start abgewartet. Ein Timeout bedeutet nicht sicher, dass der Befehl nicht ausgeführt wurde.",
        "accept_da_status": "Erforderlich bei Geräten mit dem beobachteten Core-Infinity-Da-Format; bei Dr-Paketen ausgeschaltet lassen. Nur für 598-Byte-Statuspakete mit Da-Kennung aktivieren, etwa bei der Diagnosemeldung da_profile_not_enabled. Dieses alternative Format wird auf seine Struktur geprüft; eine Anwendungs-CRC ist nicht bestätigt.",
        "allow_commands": "Power, Eingangswahl und Pegeländerungen erlauben. Bis zum Abgleich der gemeldeten Werte am Gerät ausgeschaltet lassen.",
        "capture_diagnostics": "Nur zur Fehlersuche. Hält bis zu 3 automatische und 8 manuell gemerkte Pakete im Arbeitsspeicher. Rohdaten können Gerätenamen oder Kennungen enthalten und werden mit der Diagnose heruntergeladen. Neuladen leert die Aufnahme. Es werden keine zusätzlichen Befehle gesendet.",
        "source_slots": "Nur Eingangsnummern auswählen, deren Steuerung am Verstärker geprüft wurde. Die Namen stammen vom Gerät und werden nicht übersetzt.",
    },
    "fr": {
        "host": "Adresse IPv4 réelle de l’amplificateur. L’adresse d’exemple est fictive.",
        "volume_min": "Volume cible le plus bas que cette intégration peut envoyer. Cette limite ne s’applique pas aux autres commandes.",
        "volume_max": "Volume cible le plus élevé que cette intégration peut envoyer. -30 dB est une suggestion, pas un niveau d’écoute garanti sans risque.",
        "stale_seconds": "Sans retour d’état valide pendant ce délai, l’état devient indisponible au lieu d’être indiqué en veille.",
        "command_timeout": "Délai d’attente de l’état demandé après une commande. L’allumage et le réveil attendent au moins 20 secondes pour le démarrage. Son expiration ne prouve pas que la commande n’a pas été exécutée.",
        "accept_da_status": "Nécessaire pour les appareils utilisant le format Core Infinity Da observé ; laisser désactivé pour Dr. Activer uniquement pour les paquets d’état Da de 598 octets, par exemple si le diagnostic indique da_profile_not_enabled. Ce format est vérifié structurellement, sans CRC applicatif confirmé.",
        "allow_commands": "Autoriser l’alimentation, le choix d’entrée et le volume. Laisser désactivé jusqu’à la vérification des valeurs signalées sur l’appareil.",
        "capture_diagnostics": "Pour le dépannage uniquement. Conserve en mémoire jusqu’à 3 paquets automatiques et 8 paquets mémorisés manuellement. Les données brutes peuvent contenir des noms ou identifiants d’appareil et sont incluses dans le diagnostic téléchargé. Le rechargement efface la capture. Aucune commande supplémentaire n’est envoyée.",
        "source_slots": "Ne sélectionner que les numéros d’entrée dont la commande a été vérifiée sur l’amplificateur. Les noms proviennent de l’appareil et ne sont pas traduits.",
    },
}
LABELS = {
    "en": {"capture_diagnostics": "Advanced packet diagnostics", "accept_da_status": "Allow alternative status format (Da)", "source_slots": "Verified input numbers"},
    "de": {"capture_diagnostics": "Erweiterte Paketdiagnose", "accept_da_status": "Alternatives Statusformat (Da) zulassen", "source_slots": "Geprüfte Eingangsnummern"},
    "fr": {"capture_diagnostics": "Diagnostic avancé des paquets", "accept_da_status": "Autoriser le format d’état alternatif (Da)", "source_slots": "Numéros d’entrée vérifiés"},
}
NAMES = {
    "en": ("Save status packet for diagnostics", "Recent device feedback", "Received UDP packets", "Last valid device feedback"),
    "de": ("Statuspaket für Diagnose merken", "Aktuelle Geräterückmeldung", "Empfangene UDP-Pakete", "Letzte gültige Geräterückmeldung"),
    "fr": ("Mémoriser un paquet d’état pour le diagnostic", "Retour d’état récent", "Paquets UDP reçus", "Dernier retour d’état valide"),
}


SETUP_COMPLETE = {
    "en": "Setup saved. Once the integration has finished loading, **reload this browser page once** so it can load the new dashboard card. Then choose **Add card → Devialet Expert Pro Core Infinity** in the dashboard editor. In the Companion app, reopen the dashboard or refresh its frontend. If your dashboard resources are managed in YAML, add the module as described in the card guide.",
    "de": "Einrichtung gespeichert. Sobald die Integration fertig geladen ist, **diese Browserseite einmal neu laden**, damit die neue Dashboard-Karte geladen wird. Danach im Dashboard-Editor **Karte hinzufügen → Devialet Expert Pro Core Infinity** wählen. In der Companion-App das Dashboard neu öffnen oder das Frontend aktualisieren. Bei Ressourcenverwaltung über YAML das Modul wie in der Kartenanleitung eintragen.",
    "fr": "Configuration enregistrée. Une fois l’intégration chargée, **actualisez cette page une fois** pour charger la nouvelle carte du tableau de bord. Dans l’éditeur, choisissez ensuite **Ajouter une carte → Devialet Expert Pro Core Infinity**. Dans l’application Companion, rouvrez le tableau de bord ou actualisez l’interface. Si les ressources sont gérées en YAML, ajoutez le module comme indiqué dans le guide de la carte.",
}


def translations():
    for language, data in {"en": build(), "de": build(True), "fr": build_fr()}.items():
        data["config"]["create_entry"] = {"default": SETUP_COMPLETE[language]}
        data["exceptions"] = {key: {"message": message} for key, message in ERRORS[language].items()}
        for form in (data["config"]["step"]["user"], data["options"]["step"]["init"]):
            form["data"].update({k: v for k, v in LABELS[language].items() if k in form["data"]})
            form["data_description"] = {key: HELP[language][key] for key in form["data"] if key in HELP[language]}
        capture, fresh, packets, last = NAMES[language]
        data["entity"]["button"]["capture_packet"]["name"] = capture
        data["entity"]["binary_sensor"]["status_fresh"]["name"] = fresh
        data["entity"]["sensor"]["udp_packets"]["name"] = packets
        data["entity"]["sensor"]["last_valid_packet"]["name"] = last
        yield language, data


if __name__ == "__main__":
    (TARGET / "translations").mkdir(exist_ok=True)
    for language, data in translations():
        text = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
        (TARGET / "translations" / f"{language}.json").write_text(text, encoding="utf-8", newline="\n")
        if language == "en":
            (TARGET / "strings.json").write_text(text, encoding="utf-8", newline="\n")
